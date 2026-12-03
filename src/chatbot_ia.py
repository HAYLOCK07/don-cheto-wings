import os
import json
import ssl
import time
import certifi
import urllib.request
import urllib.error
from dotenv import load_dotenv
from src.db import get_connection
from src.metodos_sad import registrar_historial

_MODELO_ACTIVO = None

# Modelos que no sirven para generar texto de chat (imagen, audio, etc.)
EXCLUIR = ("image", "tts", "live", "audio", "embedding", "robotics", "computer-use")
# Tiempo máximo total (segundos) para toda la llamada a Gemini, sumando todos los modelos
PRESUPUESTO_TOTAL = 40
# Tiempo máximo (segundos) por cada modelo
TIMEOUT_POR_MODELO = 25


def obtener_contexto_negocio():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT COUNT(*) AS pedidos_totales,
                   COALESCE(SUM(total), 0) AS ingresos_totales,
                   COALESCE(AVG(total), 0) AS ticket_promedio
            FROM pedidos WHERE pagado = 1
        """)
        ventas = cursor.fetchone()

        cursor.execute("""
            SELECT pr.nombre, SUM(d.cantidad) AS unidades
            FROM pedido_detalles d
            JOIN productos pr ON pr.id = d.producto_id
            GROUP BY pr.id, pr.nombre
            ORDER BY unidades DESC LIMIT 3
        """)
        top_productos = cursor.fetchall()

        cursor.execute("""
            SELECT nombre, existencia_actual, stock_minimo, unidad_medida
            FROM insumos WHERE activo = 1 AND existencia_actual <= stock_minimo * 1.2
        """)
        insumos_alerta = cursor.fetchall()

        cursor.execute("""
            SELECT metodo, resultado_resumen, creado_en
            FROM historial_sad
            WHERE metodo != 'CHATBOT_IA'
            ORDER BY id DESC LIMIT 5
        """)
        ultimos_sad = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    return {
        "ventas": ventas,
        "top_productos": top_productos,
        "insumos_alerta": insumos_alerta,
        "ultimos_sad": ultimos_sad
    }


def _llamar_gemini(api_key, prompt):
    global _MODELO_ACTIVO
    inicio = time.monotonic()
    ssl_context = ssl.create_default_context(cafile=certifi.where())
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        # 1024 para que el "thinking" no se coma toda la respuesta
        "generationConfig": {"maxOutputTokens": 1024, "temperature": 0.4}
    }).encode("utf-8")

    modelos = [_MODELO_ACTIVO] if _MODELO_ACTIVO else []
    for m in ["gemini-3-flash-preview", "gemini-flash-lite-latest", "gemini-flash-latest"]:
        if m not in modelos:
            modelos.append(m)

    # Solo listamos modelos disponibles si aún no hay uno que haya funcionado
    if not _MODELO_ACTIVO:
        try:
            req_list = urllib.request.Request(
                "https://generativelanguage.googleapis.com/v1beta/models",
                headers={"x-goog-api-key": api_key},
                method="GET"
            )
            with urllib.request.urlopen(req_list, context=ssl_context, timeout=6) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                for m in data.get("models", []):
                    nombre = m["name"].replace("models/", "")
                    nombre_l = nombre.lower()
                    if (
                        "generateContent" in m.get("supportedGenerationMethods", [])
                        and "flash" in nombre_l
                        and not any(x in nombre_l for x in EXCLUIR)
                        and nombre not in modelos
                    ):
                        modelos.append(nombre)
        except Exception as e:
            print(f"[Gemini] No se pudo listar modelos: {type(e).__name__}: {e}")

    ultimo_error = None
    for modelo in modelos:
        restante = PRESUPUESTO_TOTAL - (time.monotonic() - inicio)
        if restante < 3:
            print("[Gemini] Se agotó el presupuesto de tiempo total.")
            break

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
        try:
            req = urllib.request.Request(
                url,
                data=payload,
                headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
                method="POST"
            )
            with urllib.request.urlopen(
                req, context=ssl_context, timeout=min(TIMEOUT_POR_MODELO, restante)
            ) as resp:
                body = json.loads(resp.read().decode("utf-8"))

            candidatos = body.get("candidates") or []
            if not candidatos:
                ultimo_error = f"Sin candidatos ({modelo}): {body.get('promptFeedback')}"
                print(f"[Gemini] {ultimo_error}")
                continue

            cand = candidatos[0]
            partes = (cand.get("content") or {}).get("parts") or []
            texto = "".join(p.get("text", "") for p in partes).strip()
            if not texto:
                ultimo_error = f"Sin texto ({modelo}, finishReason={cand.get('finishReason')})"
                print(f"[Gemini] {ultimo_error}")
                continue

            _MODELO_ACTIVO = modelo
            print(f"[Gemini] OK con {modelo} en {time.monotonic() - inicio:.1f}s")
            return texto

        except urllib.error.HTTPError as e:
            ultimo_error = f"HTTP {e.code} ({modelo})"
            print(f"[Gemini] {ultimo_error}")
            # Si el modelo activo falla, lo descartamos para que se vuelva a elegir
            if modelo == _MODELO_ACTIVO:
                _MODELO_ACTIVO = None
            continue
        except Exception as e:
            ultimo_error = f"{type(e).__name__}: {e} ({modelo})"
            print(f"[Gemini] {ultimo_error}")
            continue

    raise RuntimeError(ultimo_error or "No se pudo obtener respuesta de Gemini")


def consultar_asistente_ia(usuario_id, pregunta):
    load_dotenv(override=True)
    ctx = obtener_contexto_negocio()
    api_key = os.getenv("GEMINI_API_KEY", "").strip().strip('"').strip("'")

    contexto_texto = (
        f"Negocio: Restaurante Don Cheto Wings.\n"
        f"Ventas acumuladas: {ctx['ventas']['pedidos_totales']} pedidos pagados, "
        f"ingresos totales ${float(ctx['ventas']['ingresos_totales']):,.2f} MXN, "
        f"ticket promedio ${float(ctx['ventas']['ticket_promedio']):,.2f} MXN.\n"
        f"Productos más vendidos: {ctx['top_productos'] or 'Sin ventas registradas aún'}.\n"
        f"Insumos en alerta o cerca del mínimo: {ctx['insumos_alerta'] or 'Todos los insumos en nivel óptimo'}.\n"
        f"Últimos análisis SAD ejecutados: {ctx['ultimos_sad'] or 'Aún no se ejecutan modelos SAD'}.\n"
    )

    if api_key and not api_key.startswith("TU_"):
        try:
            prompt = (
                "Eres el Asistente Estratégico de Inteligencia Artificial del Sistema de Apoyo a Decisiones (SAD) "
                "de 'Don Cheto Wings'. Responde de forma ejecutiva, clara y accionable en español usando EXCLUSIVAMENTE "
                "los datos reales del restaurante proporcionados abajo.\n\n"
                f"{contexto_texto}\nPregunta del administrador: {pregunta}"
            )
            respuesta = _llamar_gemini(api_key, prompt)
        except Exception as e:
            print(f"[Gemini] Falló, usando análisis local: {type(e).__name__}: {e}")
            ventas = ctx["ventas"]
            top = ctx["top_productos"]
            alertas = ctx["insumos_alerta"]
            sad = ctx["ultimos_sad"]

            prod_txt = (
                ", ".join(f"{p['nombre']} ({int(p['unidades'])} uds)" for p in top)
                if top else "sin ventas registradas aún"
            )
            alerta_txt = (
                ", ".join(f"{a['nombre']} ({a['existencia_actual']}/{a['stock_minimo']} {a['unidad_medida']})" for a in alertas)
                if alertas else "todos los insumos se mantienen por encima del stock mínimo"
            )
            sad_txt = sad[0]["resultado_resumen"] if sad else "Aún no se ejecutan modelos SAD."

            respuesta = (
                f"Análisis Ejecutivo · Don Cheto Wings (Motor Analítico SAD):\n\n"
                f"1. Desempeño Comercial: Se registran {ventas['pedidos_totales']} pedidos cobrados con ingresos acumulados de "
                f"${float(ventas['ingresos_totales']):,.2f} MXN y un ticket promedio de ${float(ventas['ticket_promedio']):,.2f} MXN. "
                f"Productos líderes: {prod_txt}.\n"
                f"2. Control de Inventario: {alerta_txt}.\n"
                f"3. Proyección y Modelos SAD: {sad_txt}\n\n"
                f"Recomendación operativa: Priorizar el abastecimiento de insumos cercanos al mínimo antes del turno pico y "
                f"monitorear la evolución del ticket promedio frente a la proyección de Monte Carlo."
            )
    else:
        respuesta = (
            f"[Modo Local - Configura GEMINI_API_KEY en .env para IA generativa]\n"
            f"Con base en los registros actuales de Don Cheto Wings: tienes {ctx['ventas']['pedidos_totales']} pedidos "
            f"pagados con un ingreso total de ${float(ctx['ventas']['ingresos_totales']):,.2f} MXN "
            f"(ticket promedio ${float(ctx['ventas']['ticket_promedio']):,.2f}). "
            f"Insumos críticos a vigilar: {len(ctx['insumos_alerta'])}."
        )

    registrar_historial(usuario_id, "CHATBOT_IA", {"pregunta": pregunta}, respuesta[:450])
    return {"respuesta": respuesta, "contexto_usado": ctx}