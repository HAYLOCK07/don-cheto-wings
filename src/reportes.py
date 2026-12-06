"""Reportes administrativos exportables en PDF (RF-12).

- Reporte de ventas: resumen, métodos de pago, ventas por día, productos más vendidos y detalle de pedidos.
- Reporte de inventario: insumos (con alertas de reabastecimiento), productos y últimos movimientos del kardex.

La consulta de datos (datos_*) está separada del dibujo del PDF (pdf_*) para poder probar cada parte.
Las fechas se guardan en UTC en la base; aquí se muestran en hora de la Ciudad de México.
"""
import io
from datetime import datetime, time, timedelta, timezone
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

# México no usa horario de verano desde 2022: UTC-6 fijo (no depende de tzdata del servidor)
TZ_MX = timezone(timedelta(hours=-6))
MAX_FILAS_DETALLE = 1500

ROJO = colors.HexColor("#BF2B3D")
AZUL = colors.HexColor("#172236")
GRIS = colors.HexColor("#F4F6FA")
LINEA = colors.HexColor("#DCE2EB")
TEXTO_SUAVE = colors.HexColor("#7B8798")
ROJO_SUAVE = colors.HexColor("#FDE7EA")

_base = getSampleStyleSheet()
ESTILO_TITULO = ParagraphStyle("t", parent=_base["Title"], fontName="Helvetica-Bold", fontSize=20,
                               textColor=AZUL, alignment=0, spaceAfter=2, leading=24)
ESTILO_SUB = ParagraphStyle("s", parent=_base["Normal"], fontSize=9.5, textColor=TEXTO_SUAVE, leading=13)
ESTILO_H2 = ParagraphStyle("h2", parent=_base["Heading2"], fontName="Helvetica-Bold", fontSize=12.5,
                           textColor=AZUL, spaceBefore=14, spaceAfter=6)
ESTILO_CELDA = ParagraphStyle("c", parent=_base["Normal"], fontSize=8.5, leading=10.5)
ESTILO_NOTA = ParagraphStyle("n", parent=_base["Normal"], fontSize=8.5, textColor=TEXTO_SUAVE,
                             fontName="Helvetica-Oblique", leading=11)


# ---------------------------------------------------------------- utilidades
def _num(v):
    return float(v or 0)


def _dinero(v):
    return f"${_num(v):,.2f}"


def _cantidad(v, dec=2):
    return f"{_num(v):,.{dec}f}"


def _a_local(valor):
    """Convierte lo que devuelva la base (datetime o texto, siempre UTC) a hora de México."""
    if valor is None:
        return None
    if isinstance(valor, str):
        valor = datetime.fromisoformat(valor.strip().replace(" ", "T"))
    if valor.tzinfo is None:
        valor = valor.replace(tzinfo=timezone.utc)
    return valor.astimezone(TZ_MX)


def _fecha_hora(valor):
    d = _a_local(valor)
    return d.strftime("%d/%m/%Y %H:%M") if d else "-"


def _p(texto, estilo=ESTILO_CELDA):
    return Paragraph(escape(str(texto if texto is not None else "-")), estilo)


def _limites_utc(desde, hasta):
    """Rango [inicio, fin) en UTC para fechas locales de México, ambas inclusivas."""
    ini = datetime.combine(desde, time.min, TZ_MX).astimezone(timezone.utc).replace(tzinfo=None)
    fin = datetime.combine(hasta + timedelta(days=1), time.min, TZ_MX).astimezone(timezone.utc).replace(tzinfo=None)
    return ini, fin


def _tabla(encabezados, filas, anchos_cm, derecha=(), filas_alerta=(), col_alerta=None):
    data = [[_p(h, ParagraphStyle("th", parent=ESTILO_CELDA, fontName="Helvetica-Bold",
                                  textColor=colors.white, alignment=2 if i in derecha else 0))
             for i, h in enumerate(encabezados)]]
    for fila in filas:
        data.append([
            c if not isinstance(c, str) else
            _p(c, ParagraphStyle("td", parent=ESTILO_CELDA, alignment=2 if i in derecha else 0))
            for i, c in enumerate(fila)
        ])
    t = Table(data, colWidths=[a * cm for a in anchos_cm], repeatRows=1)
    estilo = [
        ("BACKGROUND", (0, 0), (-1, 0), AZUL),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, GRIS]),
        ("GRID", (0, 0), (-1, -1), 0.25, LINEA),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]
    for r in filas_alerta:  # índice de fila de datos (empieza en 0)
        estilo.append(("BACKGROUND", (0, r + 1), (-1, r + 1), ROJO_SUAVE))
    t.setStyle(TableStyle(estilo))
    return t


def _tarjetas(items):
    """Fila de indicadores: [(etiqueta, valor), ...]"""
    etiquetas = [_p(e, ParagraphStyle("k1", parent=ESTILO_CELDA, textColor=TEXTO_SUAVE, fontSize=8)) for e, _ in items]
    valores = [_p(v, ParagraphStyle("k2", parent=ESTILO_CELDA, fontName="Helvetica-Bold", fontSize=14,
                                    textColor=AZUL, leading=17)) for _, v in items]
    ancho = 18.0 / len(items)
    t = Table([etiquetas, valores], colWidths=[ancho * cm] * len(items))
    t.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.5, LINEA),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, LINEA),
        ("BACKGROUND", (0, 0), (-1, -1), GRIS),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, 0), 7),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 8),
        ("LINEABOVE", (0, 0), (-1, 0), 2.2, ROJO),
    ]))
    return t


def _documento(titulo, subtitulo, usuario, cuerpo):
    buffer = io.BytesIO()
    generado = datetime.now(timezone.utc).astimezone(TZ_MX).strftime("%d/%m/%Y %H:%M")

    def pie(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(LINEA)
        canvas.line(1.8 * cm, 1.5 * cm, letter[0] - 1.8 * cm, 1.5 * cm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(TEXTO_SUAVE)
        canvas.drawString(1.8 * cm, 1.0 * cm, f"Don Cheto Wings  |  {titulo}  |  Generado {generado} por {usuario}")
        canvas.drawRightString(letter[0] - 1.8 * cm, 1.0 * cm, f"Página {doc.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(buffer, pagesize=letter, leftMargin=1.8 * cm, rightMargin=1.8 * cm,
                            topMargin=1.6 * cm, bottomMargin=2.0 * cm,
                            title=f"Don Cheto Wings - {titulo}", author="Don Cheto Wings")
    historia = [
        Paragraph("DON CHETO WINGS", ParagraphStyle("marca", parent=ESTILO_SUB, textColor=ROJO,
                                                    fontName="Helvetica-Bold", fontSize=9, spaceAfter=3)),
        Paragraph(escape(titulo), ESTILO_TITULO),
        Paragraph(escape(subtitulo), ESTILO_SUB),
        Spacer(1, 10),
    ] + cuerpo
    doc.build(historia, onFirstPage=pie, onLaterPages=pie)
    return buffer.getvalue()


# ---------------------------------------------------------------- VENTAS
def datos_ventas(conn, desde, hasta):
    """Pedidos cobrados entre dos fechas locales (inclusive). `desde` y `hasta` son datetime.date."""
    ini, fin = _limites_utc(desde, hasta)
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT p.id, p.pagado_en, p.metodo_pago, p.total, p.descuento, p.tipo_pedido,
               u.nombre AS cajero, c.nombre AS cliente
        FROM pedidos p
        JOIN usuarios u ON u.id = p.cajero_id
        LEFT JOIN clientes c ON c.id = p.cliente_id
        WHERE p.pagado = 1 AND p.pagado_en >= %s AND p.pagado_en < %s
        ORDER BY p.pagado_en ASC, p.id ASC
    """, (ini, fin))
    pedidos = cur.fetchall()
    cur.execute("""
        SELECT pr.nombre AS producto, pr.categoria AS categoria,
               SUM(d.cantidad) AS unidades, SUM(d.subtotal) AS ingresos
        FROM pedido_detalles d
        JOIN pedidos p ON p.id = d.pedido_id
        JOIN productos pr ON pr.id = d.producto_id
        WHERE p.pagado = 1 AND p.pagado_en >= %s AND p.pagado_en < %s
        GROUP BY pr.id, pr.nombre, pr.categoria
        ORDER BY ingresos DESC, unidades DESC
    """, (ini, fin))
    productos = cur.fetchall()
    cur.close()
    return {"pedidos": pedidos, "productos": productos}


def pdf_ventas(datos, desde, hasta, usuario):
    pedidos, productos = datos["pedidos"], datos["productos"]
    n = len(pedidos)
    total = sum(_num(p["total"]) for p in pedidos)
    descuentos = sum(_num(p["descuento"]) for p in pedidos)
    unidades = sum(_num(x["unidades"]) for x in productos)
    ticket = total / n if n else 0

    subtitulo = f"Periodo: {desde.strftime('%d/%m/%Y')} al {hasta.strftime('%d/%m/%Y')} (hora de la Ciudad de México). " \
                f"Solo pedidos cobrados."
    cuerpo = [_tarjetas([
        ("Pedidos cobrados", f"{n:,}"),
        ("Ventas netas", _dinero(total)),
        ("Ticket promedio", _dinero(ticket)),
        ("Descuentos aplicados", _dinero(descuentos)),
        ("Artículos vendidos", f"{unidades:,.0f}"),
    ])]

    if not n:
        cuerpo += [Spacer(1, 14), Paragraph("No hay ventas cobradas en este periodo.", ESTILO_NOTA)]
        return _documento("Reporte de ventas", subtitulo, usuario, cuerpo)

    # Por método de pago
    por_metodo = {}
    for p in pedidos:
        m = p["metodo_pago"] or "SIN DEFINIR"
        acc = por_metodo.setdefault(m, [0, 0.0])
        acc[0] += 1
        acc[1] += _num(p["total"])
    filas = [[m, f"{c:,}", _dinero(t), f"{(t / total * 100) if total else 0:.1f}%"]
             for m, (c, t) in sorted(por_metodo.items(), key=lambda kv: -kv[1][1])]
    cuerpo += [Paragraph("Ventas por método de pago", ESTILO_H2),
               _tabla(["Método", "Pedidos", "Total", "% de ventas"], filas, [6, 3.6, 4.8, 3.6], derecha=(1, 2, 3))]

    # Por día (hora local)
    por_dia = {}
    for p in pedidos:
        d = _a_local(p["pagado_en"]).date()
        acc = por_dia.setdefault(d, [0, 0.0])
        acc[0] += 1
        acc[1] += _num(p["total"])
    filas = [[d.strftime("%d/%m/%Y"), f"{c:,}", _dinero(t), _dinero(t / c)]
             for d, (c, t) in sorted(por_dia.items())]
    cuerpo += [Paragraph("Ventas por día", ESTILO_H2),
               _tabla(["Fecha", "Pedidos", "Total", "Ticket promedio"], filas, [6, 3.6, 4.8, 3.6], derecha=(1, 2, 3))]

    # Productos
    filas = [[x["producto"], x["categoria"], f"{_num(x['unidades']):,.0f}", _dinero(x["ingresos"])] for x in productos]
    cuerpo += [Paragraph("Productos vendidos", ESTILO_H2),
               _tabla(["Producto", "Categoría", "Unidades", "Ingresos"], filas, [7.4, 4.2, 2.8, 3.6], derecha=(2, 3))]

    # Detalle
    detalle = pedidos[-MAX_FILAS_DETALLE:]
    filas = [[f"#{p['id']}", _fecha_hora(p["pagado_en"]), p["cajero"], p["cliente"] or "Mostrador",
              p["metodo_pago"] or "-", _dinero(p["descuento"]), _dinero(p["total"])] for p in detalle]
    cuerpo += [Paragraph("Detalle de pedidos", ESTILO_H2),
               _tabla(["Pedido", "Cobrado", "Cajero", "Cliente", "Pago", "Desc.", "Total"], filas,
                      [1.5, 3.2, 3.2, 3.4, 2.7, 1.9, 2.1], derecha=(5, 6))]
    if len(pedidos) > MAX_FILAS_DETALLE:
        cuerpo.append(Paragraph(f"Se muestran los últimos {MAX_FILAS_DETALLE} de {len(pedidos)} pedidos del periodo.",
                                ESTILO_NOTA))
    return _documento("Reporte de ventas", subtitulo, usuario, cuerpo)


# ---------------------------------------------------------------- INVENTARIO
def datos_inventario(conn):
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT nombre, proveedor, unidad_medida, existencia_actual, stock_minimo, costo_unitario
        FROM insumos WHERE activo = 1
        ORDER BY (existencia_actual <= stock_minimo) DESC, nombre ASC
    """)
    insumos = cur.fetchall()
    cur.execute("""
        SELECT nombre, categoria, precio, costo_estimado, stock, activo
        FROM productos ORDER BY activo DESC, categoria ASC, nombre ASC
    """)
    productos = cur.fetchall()
    cur.execute("""
        SELECT m.creado_en, i.nombre AS insumo, i.unidad_medida, m.tipo, m.cantidad, u.nombre AS usuario
        FROM movimientos_inventario m
        JOIN insumos i ON i.id = m.insumo_id
        JOIN usuarios u ON u.id = m.usuario_id
        ORDER BY m.id DESC LIMIT 25
    """)
    movimientos = cur.fetchall()
    cur.close()
    return {"insumos": insumos, "productos": productos, "movimientos": movimientos}


def pdf_inventario(datos, usuario):
    insumos, productos, movimientos = datos["insumos"], datos["productos"], datos["movimientos"]
    bajos = [i for i in insumos if _num(i["existencia_actual"]) <= _num(i["stock_minimo"])]
    valor_insumos = sum(_num(i["existencia_actual"]) * _num(i["costo_unitario"]) for i in insumos)
    activos = [p for p in productos if p["activo"]]
    agotados = [p for p in activos if int(p["stock"] or 0) <= 0]

    cuerpo = [_tarjetas([
        ("Insumos activos", f"{len(insumos):,}"),
        ("Por reabastecer", f"{len(bajos):,}"),
        ("Valor de insumos", _dinero(valor_insumos)),
        ("Productos activos", f"{len(activos):,}"),
        ("Productos agotados", f"{len(agotados):,}"),
    ])]

    cuerpo.append(Paragraph("Insumos (materia prima)", ESTILO_H2))
    if insumos:
        filas, alerta = [], []
        for idx, i in enumerate(insumos):
            bajo = _num(i["existencia_actual"]) <= _num(i["stock_minimo"])
            if bajo:
                alerta.append(idx)
            filas.append([i["nombre"], i["proveedor"] or "-", i["unidad_medida"],
                          _cantidad(i["existencia_actual"]), _cantidad(i["stock_minimo"]),
                          _dinero(i["costo_unitario"]),
                          _dinero(_num(i["existencia_actual"]) * _num(i["costo_unitario"])),
                          "REABASTECER" if bajo else "Óptimo"])
        cuerpo.append(_tabla(["Insumo", "Proveedor", "Unidad", "Existencia", "Mínimo", "Costo unit.", "Valor", "Estado"],
                             filas, [3.5, 2.8, 1.5, 1.9, 1.5, 1.8, 2.1, 2.8],
                             derecha=(3, 4, 5, 6), filas_alerta=alerta))
        cuerpo.append(Spacer(1, 4))
        cuerpo.append(Paragraph("Las filas en rojo tienen existencia igual o menor al stock mínimo.", ESTILO_NOTA))
    else:
        cuerpo.append(Paragraph("No hay insumos activos registrados.", ESTILO_NOTA))

    cuerpo.append(Paragraph("Productos del menú", ESTILO_H2))
    if productos:
        filas, alerta = [], []
        for idx, p in enumerate(productos):
            sin_stock = p["activo"] and int(p["stock"] or 0) <= 0
            if sin_stock:
                alerta.append(idx)
            filas.append([p["nombre"], p["categoria"], _dinero(p["precio"]), f"{int(p['stock'] or 0):,}",
                          "AGOTADO" if sin_stock else ("Activo" if p["activo"] else "Inactivo")])
        cuerpo.append(_tabla(["Producto", "Categoría", "Precio", "Stock", "Estado"], filas,
                             [7.0, 3.8, 2.6, 2.1, 2.5], derecha=(2, 3), filas_alerta=alerta))
    else:
        cuerpo.append(Paragraph("No hay productos registrados.", ESTILO_NOTA))

    cuerpo.append(Paragraph("Últimos movimientos de inventario (kardex)", ESTILO_H2))
    if movimientos:
        filas = [[_fecha_hora(m["creado_en"]), m["insumo"], m["tipo"],
                  f"{_cantidad(m['cantidad'])} {m['unidad_medida']}", m["usuario"]] for m in movimientos]
        cuerpo.append(_tabla(["Fecha", "Insumo", "Tipo", "Cantidad", "Usuario"], filas,
                             [3.2, 4.4, 3.6, 3.4, 3.4], derecha=(3,)))
    else:
        cuerpo.append(Paragraph("Sin movimientos registrados.", ESTILO_NOTA))

    subtitulo = "Existencias al momento de generar el reporte."
    return _documento("Reporte de inventario", subtitulo, usuario, cuerpo)
