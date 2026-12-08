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


def _dinero(x):
    return round(float(x or 0), 2)


def obtener_contexto_negocio():
    """Reúne datos reales del negocio (hora de México) para que el asistente responda con precisión."""
    from collections import defaultdict
    from datetime import datetime, timedelta, timezone

    mx = timezone(timedelta(hours=-6))
    ahora = datetime.now(mx)
    hoy = ahora.date()
    desde_utc = (datetime.combine(hoy - timedelta(days=29), datetime.min.time()) + timedelta(hours=6)).strftime("%Y-%m-%d %H:%M:%S")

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
            SELECT p.id, p.pagado_en, p.total, p.descuento, p.metodo_pago, p.tipo_pedido, u.nombre AS cajero
            FROM pedidos p LEFT JOIN usuarios u ON u.id = p.cajero_id
            WHERE p.pagado = 1 AND p.pagado_en >= %s
        """, (desde_utc,))
        pedidos = cursor.fetchall()

        cursor.execute("""
            SELECT d.pedido_id, pr.nombre, pr.categoria, d.cantidad, d.subtotal
            FROM pedido_detalles d
            JOIN pedidos p ON p.id = d.pedido_id
            JOIN productos pr ON pr.id = d.producto_id
            WHERE p.pagado = 1 AND p.pagado_en >= %s
        """, (desde_utc,))
        detalles = cursor.fetchall()

        cursor.execute("""
            SELECT pr.nombre, SUM(d.cantidad) AS unidades
            FROM pedido_detalles d
            JOIN pedidos p ON p.id = d.pedido_id
            JOIN productos pr ON pr.id = d.producto_id
            WHERE p.pagado = 1
            GROUP BY pr.id, pr.nombre
            ORDER BY unidades DESC LIMIT 3
        """)
        top_productos = cursor.fetchall()

        cursor.execute("""
            SELECT nombre, categoria, precio, costo_estimado, stock, activo FROM productos ORDER BY id
        """)
        catalogo = cursor.fetchall()

        cursor.execute("""
            SELECT nombre, existencia_actual, stock_minimo, unidad_medida, proveedor
            FROM insumos WHERE activo = 1 ORDER BY nombre
        """)
        insumos = cursor.fetchall()

        cursor.execute("SELECT COUNT(*) AS n FROM pedidos WHERE pagado = 0 AND estado IN ('PENDIENTE','PREPARANDO','LISTO')")
        en_curso = cursor.fetchone()["n"]

        cursor.execute("SELECT COUNT(*) AS n FROM clientes")
        n_clientes = cursor.fetchone()["n"]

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

    # ---- agregaciones en hora local de México
    def local(dt):
        if isinstance(dt, str):
            dt = datetime.strptime(dt[:19], "%Y-%m-%d %H:%M:%S")
        return dt - timedelta(hours=6)

    por_dia = defaultdict(lambda: [0, 0.0])
    por_hora = defaultdict(lambda: [0, 0.0])
    por_metodo = defaultdict(lambda: [0, 0.0])
    por_tipo = defaultdict(lambda: [0, 0.0])
    por_cajero = defaultdict(lambda: [0, 0.0])
    fecha_pedido = {}
    descuentos = 0.0
    for p in pedidos:
        t = local(p["pagado_en"])
        fecha_pedido[p["id"]] = t.date()
        tot = float(p["total"] or 0)
        descuentos += float(p["descuento"] or 0)
        for tabla, clave in ((por_dia, t.date().isoformat()), (por_hora, f"{t.hour:02d}:00"),
                             (por_metodo, p["metodo_pago"]), (por_tipo, p["tipo_pedido"]),
                             (por_cajero, p["cajero"] or "Sin cajero")):
            tabla[clave][0] += 1
            tabla[clave][1] += tot

    por_producto = defaultdict(lambda: [0, 0.0])
    por_categoria = defaultdict(lambda: [0, 0.0])
    producto_hoy = defaultdict(int)
    for d in detalles:
        por_producto[d["nombre"]][0] += int(d["cantidad"])
        por_producto[d["nombre"]][1] += float(d["subtotal"])
        por_categoria[d["categoria"]][0] += int(d["cantidad"])
        por_categoria[d["categoria"]][1] += float(d["subtotal"])
        if fecha_pedido.get(d["pedido_id"]) == hoy:
            producto_hoy[d["nombre"]] += int(d["cantidad"])

    def fmt(tabla, orden="clave"):
        filas = sorted(tabla.items(), key=(lambda kv: kv[0]) if orden == "clave" else (lambda kv: -kv[1][1]))
        return [{"clave": k, "pedidos_o_unidades": v[0], "ventas": _dinero(v[1])} for k, v in filas]

    dias = []
    for i in range(30):
        f = (hoy - timedelta(days=i)).isoformat()
        n, v = por_dia.get(f, [0, 0.0])
        dias.append({"fecha": f, "dia": ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"][(hoy - timedelta(days=i)).weekday()],
                     "pedidos": n, "ventas": _dinero(v)})

    def periodo(n_dias):
        sel = [d for d in dias[:n_dias]]
        return {"pedidos": sum(d["pedidos"] for d in sel), "ventas": _dinero(sum(d["ventas"] for d in sel))}

    insumos_alerta = [i for i in insumos if float(i["existencia_actual"]) <= float(i["stock_minimo"]) * 1.2]

    return {
        "fecha_actual": f"{hoy.isoformat()} {ahora.strftime('%H:%M')} (hora de México)",
        "ventas": ventas,
        "hoy": periodo(1),
        "ayer": {"pedidos": dias[1]["pedidos"], "ventas": dias[1]["ventas"]},
        "ultimos_7_dias": periodo(7),
        "ultimos_30_dias": periodo(30),
        "ventas_por_dia": dias,
        "ventas_por_hora_30d": fmt(por_hora),
        "por_metodo_pago_30d": fmt(por_metodo, "ventas"),
        "por_tipo_pedido_30d": fmt(por_tipo, "ventas"),
        "por_cajero_30d": fmt(por_cajero, "ventas"),
        "por_producto_30d": fmt(por_producto, "ventas"),
        "por_categoria_30d": fmt(por_categoria, "ventas"),
        "unidades_vendidas_hoy": dict(producto_hoy),
        "descuentos_30d": _dinero(descuentos),
        "pedidos_en_curso": en_curso,
        "clientes_registrados": n_clientes,
        "top_productos": top_productos,
        "catalogo": [{"nombre": c["nombre"], "categoria": c["categoria"], "precio": _dinero(c["precio"]),
                      "costo_estimado": _dinero(c["costo_estimado"]), "stock": c["stock"],
                      "activo": bool(c["activo"])} for c in catalogo],
        "insumos": [{"nombre": i["nombre"], "existencia": _dinero(i["existencia_actual"]), "minimo": _dinero(i["stock_minimo"]),
                     "unidad": i["unidad_medida"], "proveedor": i["proveedor"]} for i in insumos],
        "insumos_alerta": insumos_alerta,
        "ultimos_sad": ultimos_sad,
    }


def _llamar_gemini(api_key, prompt):
    global _MODELO_ACTIVO
    inicio = time.monotonic()
    ssl_context = ssl.create_default_context(cafile=certifi.where())
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        # 1024 para que el "thinking" no se coma toda la respuesta
        "generationConfig": {"maxOutputTokens": 2048, "temperature": 0.4}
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

    datos = {k: v for k, v in ctx.items() if k not in ("insumos_alerta",)}
    contexto_texto = (
        "Negocio: Restaurante Don Cheto Wings. Moneda: pesos mexicanos (MXN). Todas las fechas y horas están en hora de México.\n"
        "DATOS REALES DEL SISTEMA (JSON):\n"
        + json.dumps(datos, ensure_ascii=False, default=str, indent=None) + "\n"
    )

    if api_key and not api_key.startswith("TU_"):
        try:
            prompt = (
                "Eres el Asistente Estratégico del Sistema de Apoyo a Decisiones (SAD) de 'Don Cheto Wings'. "
                "Responde en español, directo y accionable, usando los datos reales del restaurante de abajo.\n"
                "Reglas: 1) Contesta primero exactamente lo que se preguntó, con cifras concretas (pesos, pedidos, unidades, fechas). "
                "2) Usa solo cifras que estén en los datos; no inventes ni estimes lo que no aparece. Si el dato no existe, dilo en una frase y ofrece lo más cercano que sí tengas. "
                "3) Para comparaciones, tendencias o porcentajes, calcula con los datos (ventas_por_dia, por_producto_30d, etc.). "
                "4) 'Hoy' y 'ayer' se toman de fecha_actual. 5) Sé breve: máximo 150 palabras, con viñetas solo si ayudan. "
                "Termina con una recomendación solo si la pregunta pide consejo o decisión.\n\n"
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
    return {"respuesta": respuesta}