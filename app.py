import os
import secrets
from functools import wraps
from flask import Flask, request, jsonify, session, send_from_directory
import bcrypt
from dotenv import load_dotenv
from src.db import get_connection
from src.metodos_sad import ejecutar_montecarlo, calcular_pearson, evaluar_matriz_riesgos
from src.chatbot_ia import consultar_asistente_ia

load_dotenv()

app = Flask(__name__, static_folder="public", static_url_path="")
# Sin clave fija predecible; si no existe en .env genera una criptográfica en memoria
app.secret_key = os.getenv("SESSION_SECRET") or secrets.token_hex(32)


def registrar_bitacora(cursor, usuario_id, modulo, accion):
    try:
        cursor.execute(
            "INSERT INTO bitacora_auditoria (usuario_id, modulo, accion) VALUES (%s, %s, %s)",
            (usuario_id, modulo[:60], accion[:255])
        )
    except Exception:
        pass


def auth(*roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            user = session.get("user")
            if not user:
                return jsonify({"error": "Inicia sesión"}), 401
            if roles and user.get("rol") not in roles:
                return jsonify({"error": "Sin permisos"}), 403
            return f(*args, **kwargs)
        return wrapper
    return decorator


@app.route("/")
def index():
    return send_from_directory("public", "index.html")


@app.route("/panel")
def panel():
    return send_from_directory("public", "panel.html")


# --- Autenticación ---
@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    usuario = str(data.get("usuario", "")).strip()
    password = str(data.get("password", ""))

    if not usuario or not password:
        return jsonify({"error": "Datos inválidos"}), 400

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM usuarios WHERE usuario=%s AND activo=1", (usuario,))
    user = cursor.fetchone()

    if not user or not bcrypt.checkpw(password.encode("utf-8"), user["password_hash"].encode("utf-8")):
        cursor.close()
        conn.close()
        return jsonify({"error": "Credenciales incorrectas"}), 401

    registrar_bitacora(cursor, user["id"], "AUTH", f"Inicio de sesión ({user['rol']})")
    conn.commit()
    cursor.close()
    conn.close()

    session.clear()
    session["user"] = {"id": user["id"], "nombre": user["nombre"], "rol": user["rol"]}
    return jsonify(session["user"])


@app.route("/api/logout", methods=["POST"])
@auth()
def logout():
    session.clear()
    return jsonify({"ok": True})


@app.route("/api/me", methods=["GET"])
@auth()
def me():
    return jsonify(session["user"])


# --- Productos ---
@app.route("/api/productos", methods=["GET"])
@auth()
def get_productos():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM productos ORDER BY id DESC")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(rows)


@app.route("/api/productos", methods=["POST"])
@auth("ADMIN")
def create_producto():
    data = request.get_json(silent=True) or {}
    nombre = str(data.get("nombre", "")).strip()
    categoria = str(data.get("categoria", "General")).strip()
    precio = float(data.get("precio", -1))
    costo = float(data.get("costo_estimado", 0))
    stock = int(data.get("stock", -1))

    if not nombre or precio < 0 or stock < 0:
        return jsonify({"error": "Producto inválido"}), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO productos (nombre, categoria, precio, costo_estimado, stock) VALUES (%s, %s, %s, %s, %s)",
        (nombre, categoria, precio, costo, stock)
    )
    registrar_bitacora(cursor, session["user"]["id"], "PRODUCTOS", f"Creó producto '{nombre}' (${precio:.2f})")
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"ok": True}), 201


@app.route("/api/productos/<int:pid>", methods=["PUT"])
@auth("ADMIN")
def update_producto(pid):
    data = request.get_json(silent=True) or {}
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE productos SET nombre=%s, categoria=%s, precio=%s, stock=%s, activo=%s WHERE id=%s",
        (data["nombre"].strip(), data["categoria"].strip(), float(data["precio"]), int(data["stock"]), int(data["activo"]), pid)
    )
    affected = cursor.rowcount
    if affected:
        registrar_bitacora(cursor, session["user"]["id"], "PRODUCTOS", f"Editó producto ID #{pid} ({data['nombre'].strip()})")
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"ok": affected > 0})


# --- Insumos, Recetas y Kardex (movimientos_inventario) ---
@app.route("/api/insumos", methods=["GET"])
@auth()
def get_insumos():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM insumos WHERE activo = 1 ORDER BY id DESC")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(rows)


@app.route("/api/insumos", methods=["POST"])
@auth("ADMIN")
def create_insumo():
    data = request.get_json(silent=True) or {}
    nombre = str(data.get("nombre", "")).strip()
    unidad = str(data.get("unidad_medida", "KG")).strip().upper()
    if unidad not in ("KG", "LITROS", "PIEZAS", "GRAMOS", "ML"):
        unidad = "KG"
    existencia = float(data.get("existencia_actual", -1))
    minimo = float(data.get("stock_minimo", -1))
    costo = float(data.get("costo_unitario", 0))
    proveedor = str(data.get("proveedor", "Proveedor General")).strip()

    if not nombre or existencia < 0 or minimo < 0:
        return jsonify({"error": "Datos de insumo inválidos"}), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO insumos (nombre, unidad_medida, existencia_actual, stock_minimo, costo_unitario, proveedor) VALUES (%s, %s, %s, %s, %s, %s)",
        (nombre, unidad, existencia, minimo, costo, proveedor)
    )
    iid = cursor.lastrowid
    if existencia > 0:
        cursor.execute(
            "INSERT INTO movimientos_inventario (insumo_id, usuario_id, tipo, cantidad, observacion) VALUES (%s, %s, 'ENTRADA_COMPRA', %s, %s)",
            (iid, session["user"]["id"], existencia, f"Inventario inicial ({proveedor})")
        )
    registrar_bitacora(cursor, session["user"]["id"], "INSUMOS", f"Registró insumo '{nombre}' ({existencia} {unidad})")
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"ok": True}), 201


@app.route("/api/insumos/<int:iid>/abastecer", methods=["POST"])
@auth("ADMIN")
def abastecer_insumo(iid):
    data = request.get_json(silent=True) or {}
    cantidad = float(data.get("cantidad", 0))
    if cantidad <= 0:
        return jsonify({"error": "La cantidad a surtir debe ser mayor a 0"}), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE insumos SET existencia_actual = existencia_actual + %s WHERE id = %s", (cantidad, iid))
    affected = cursor.rowcount
    if affected:
        cursor.execute(
            "INSERT INTO movimientos_inventario (insumo_id, usuario_id, tipo, cantidad, observacion) VALUES (%s, %s, 'ENTRADA_COMPRA', %s, %s)",
            (iid, session["user"]["id"], cantidad, "Abastecimiento de proveedor")
        )
        registrar_bitacora(cursor, session["user"]["id"], "INSUMOS", f"Abasteció +{cantidad} al insumo ID #{iid}")
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"ok": affected > 0})


@app.route("/api/recetas", methods=["GET"])
@auth("ADMIN")
def get_recetas():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT r.id, r.producto_id, p.nombre AS producto, r.insumo_id, i.nombre AS insumo,
               r.cantidad_requerida, i.unidad_medida
        FROM recetas r
        JOIN productos p ON p.id = r.producto_id
        JOIN insumos i ON i.id = r.insumo_id
        ORDER BY p.nombre ASC
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(rows)


@app.route("/api/recetas", methods=["POST"])
@auth("ADMIN")
def create_receta():
    data = request.get_json(silent=True) or {}
    producto_id = int(data.get("producto_id", 0))
    insumo_id = int(data.get("insumo_id", 0))
    cant = float(data.get("cantidad_requerida", 0))
    if not producto_id or not insumo_id or cant <= 0:
        return jsonify({"error": "Datos de receta inválidos"}), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO recetas (producto_id, insumo_id, cantidad_requerida) VALUES (%s, %s, %s)",
        (producto_id, insumo_id, cant)
    )
    registrar_bitacora(cursor, session["user"]["id"], "RECETAS", f"Vinculó insumo #{insumo_id} ({cant}) a producto #{producto_id}")
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"ok": True}), 201


@app.route("/api/movimientos-inventario", methods=["GET"])
@auth("ADMIN")
def get_movimientos_inventario():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT m.id, i.nombre AS insumo, i.unidad_medida, u.nombre AS usuario,
               m.tipo, m.cantidad, m.observacion, m.creado_en
        FROM movimientos_inventario m
        JOIN insumos i ON i.id = m.insumo_id
        JOIN usuarios u ON u.id = m.usuario_id
        ORDER BY m.id DESC LIMIT 40
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(rows)


@app.route("/api/bitacora", methods=["GET"])
@auth("ADMIN")
def get_bitacora():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT b.id, u.nombre AS usuario, b.modulo, b.accion, b.creado_en
        FROM bitacora_auditoria b
        JOIN usuarios u ON u.id = b.usuario_id
        ORDER BY b.id DESC LIMIT 40
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(rows)


# --- Promociones ---
@app.route("/api/promociones", methods=["GET"])
@auth()
def get_promociones():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT id, nombre, codigo, porcentaje_descuento
        FROM promociones
        WHERE activa = 1
          AND (fecha_inicio IS NULL OR fecha_inicio <= CURDATE())
          AND (fecha_fin IS NULL OR fecha_fin >= CURDATE())
        ORDER BY id DESC
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(rows)

# --- Clientes ---
@app.route("/api/clientes", methods=["GET"])
@auth("ADMIN", "EMPLEADO", "CAJERO")
def get_clientes():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM clientes ORDER BY id DESC")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(rows)


@app.route("/api/clientes", methods=["POST"])
@auth("ADMIN", "EMPLEADO", "CAJERO")
def create_cliente():
    data = request.get_json(silent=True) or {}
    nombre = str(data.get("nombre", "")).strip()
    if not nombre:
        return jsonify({"error": "Cliente inválido"}), 400
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO clientes (nombre, telefono, correo) VALUES (%s, %s, %s)",
        (nombre, str(data.get("telefono", "")).strip(), str(data.get("correo", "")).strip())
    )
    registrar_bitacora(cursor, session["user"]["id"], "CLIENTES", f"Registró cliente '{nombre}'")
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"ok": True}), 201


@app.route("/api/clientes/<int:cid>", methods=["PUT"])
@auth("ADMIN", "EMPLEADO", "CAJERO")
def update_cliente(cid):
    data = request.get_json(silent=True) or {}
    nombre = str(data.get("nombre", "")).strip()
    telefono = str(data.get("telefono", "")).strip()
    correo = str(data.get("correo", "")).strip()

    if not nombre:
        return jsonify({"error": "Cliente inválido"}), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE clientes SET nombre=%s, telefono=%s, correo=%s WHERE id=%s",
        (nombre, telefono, correo, cid)
    )
    affected = cursor.rowcount
    if affected:
        registrar_bitacora(cursor, session["user"]["id"], "CLIENTES", f"Editó datos de cliente #{cid} ('{nombre}')")
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"ok": affected > 0})


# --- Usuarios ---
@app.route("/api/usuarios", methods=["GET"])
@auth("ADMIN")
def get_usuarios():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, nombre, usuario, rol, activo FROM usuarios ORDER BY id DESC")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(rows)


@app.route("/api/usuarios", methods=["POST"])
@auth("ADMIN")
def create_usuario():
    data = request.get_json(silent=True) or {}
    nombre = str(data.get("nombre", "")).strip()
    usuario = str(data.get("usuario", "")).strip()
    password = str(data.get("password", ""))
    rol = str(data.get("rol", "CAJERO")).strip().upper()

    if not nombre or not usuario or len(password) < 6 or rol not in ("ADMIN", "EMPLEADO", "CAJERO", "COCINERO"):
        return jsonify({"error": "Datos inválidos (contraseña mín. 6 caracteres)"}), 400

    pw_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(12)).decode("utf-8")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO usuarios (nombre, usuario, password_hash, rol) VALUES (%s, %s, %s, %s)",
        (nombre, usuario, pw_hash, rol)
    )
    registrar_bitacora(cursor, session["user"]["id"], "USUARIOS", f"Creó empleado '{usuario}' con rol {rol}")
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"ok": True}), 201


@app.route("/api/usuarios/<int:uid>", methods=["PUT"])
@auth("ADMIN")
def update_usuario(uid):
    data = request.get_json(silent=True) or {}
    nombre = str(data.get("nombre", "")).strip()
    usuario = str(data.get("usuario", "")).strip()
    rol = str(data.get("rol", "CAJERO")).strip().upper()
    password = str(data.get("password", ""))

    if not nombre or not usuario or rol not in ("ADMIN", "EMPLEADO", "CAJERO", "COCINERO"):
        return jsonify({"error": "Nombre, usuario y rol válidos son obligatorios"}), 400
    if uid == session["user"]["id"] and rol != session["user"].get("rol"):
        return jsonify({"error": "No puedes cambiar tu propio rol"}), 400
    if password and len(password) < 6:
        return jsonify({"error": "La nueva contraseña debe tener al menos 6 caracteres"}), 400

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id FROM usuarios WHERE usuario = %s AND id != %s", (usuario, uid))
    if cursor.fetchone():
        cursor.close()
        conn.close()
        return jsonify({"error": "Ese nombre de usuario ya está en uso"}), 409

    if password:
        pw_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(12)).decode("utf-8")
        cursor.execute(
            "UPDATE usuarios SET nombre=%s, usuario=%s, rol=%s, password_hash=%s WHERE id=%s",
            (nombre, usuario, rol, pw_hash, uid)
        )
    else:
        cursor.execute(
            "UPDATE usuarios SET nombre=%s, usuario=%s, rol=%s WHERE id=%s",
            (nombre, usuario, rol, uid)
        )

    affected = cursor.rowcount
    if affected:
        registrar_bitacora(cursor, session["user"]["id"], "USUARIOS", f"Editó datos de usuario #{uid} ('{usuario}', rol {rol})")
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"ok": affected > 0})


@app.route("/api/usuarios/<int:uid>/rol", methods=["PATCH"])
@auth("ADMIN")
def update_usuario_rol(uid):
    data = request.get_json(silent=True) or {}
    if uid == session["user"]["id"]:
        return jsonify({"error": "No puedes cambiar tu propio rol"}), 400
    rol = str(data.get("rol", "")).strip().upper()
    if rol not in ("ADMIN", "EMPLEADO", "CAJERO", "COCINERO"):
        return jsonify({"error": "Rol no válido"}), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE usuarios SET rol=%s WHERE id=%s", (rol, uid))
    affected = cursor.rowcount
    if affected:
        registrar_bitacora(cursor, session["user"]["id"], "USUARIOS", f"Cambió rol de usuario #{uid} a {rol}")
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"ok": affected > 0})


@app.route("/api/usuarios/<int:uid>/activo", methods=["PATCH"])
@auth("ADMIN")
def toggle_usuario(uid):
    data = request.get_json(silent=True) or {}
    if uid == session["user"]["id"]:
        return jsonify({"error": "No puedes desactivar tu propio usuario"}), 400
    activo = int(data.get("activo", 1))
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE usuarios SET activo=%s WHERE id=%s", (activo, uid))
    affected = cursor.rowcount
    if affected:
        registrar_bitacora(cursor, session["user"]["id"], "USUARIOS", f"Cambió estado de usuario #{uid} a activo={activo}")
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"ok": affected > 0})


# --- POS, Descuento de Recetas, Promociones y Cocina ---
@app.route("/api/pedidos", methods=["POST"])
@auth("ADMIN", "EMPLEADO", "CAJERO")
def create_pedido():
    data = request.get_json(silent=True) or {}
    items = data.get("items", [])
    cliente_id = data.get("cliente_id")
    promo_id = data.get("promocion_id")
    tipo_pedido = data.get("tipo_pedido", "MOSTRADOR")

    if not items:
        return jsonify({"error": "Pedido vacío"}), 400

    agrupados = {}
    for x in items:
        pid = int(x["producto_id"])
        agrupados[pid] = agrupados.get(pid, 0) + int(x["cantidad"])

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        conn.start_transaction()
        subtotal_bruto = 0.0
        detalles = []

        for pid in sorted(agrupados.keys()):
            cant = agrupados[pid]
            cursor.execute("SELECT id, nombre, precio, stock, activo FROM productos WHERE id=%s FOR UPDATE", (pid,))
            prod = cursor.fetchone()
            if not prod or not prod["activo"] or prod["stock"] < cant:
                raise ValueError(f"Sin existencias suficientes para producto ID {pid}")
            sub = round(float(prod["precio"]) * cant, 2)
            subtotal_bruto += sub
            detalles.append((pid, prod["nombre"], cant, float(prod["precio"]), sub))
            cursor.execute("UPDATE productos SET stock = stock - %s WHERE id=%s", (cant, pid))

        descuento = 0.0
        if promo_id:
            cursor.execute("SELECT porcentaje_descuento FROM promociones WHERE id=%s AND activa=1", (int(promo_id),))
            promo = cursor.fetchone()
            if promo:
                descuento = round(subtotal_bruto * (float(promo["porcentaje_descuento"]) / 100.0), 2)

        total = max(0.0, round(subtotal_bruto - descuento, 2))

        cursor.execute(
            "INSERT INTO pedidos (cliente_id, tipo_pedido, cajero_id, total, descuento) VALUES (%s, %s, %s, %s, %s)",
            (cliente_id, tipo_pedido, session["user"]["id"], total, descuento)
        )
        pedido_id = cursor.lastrowid

        for pid, prod_nombre, cant, pu, sub in detalles:
            cursor.execute(
                "INSERT INTO pedido_detalles (pedido_id, producto_id, cantidad, precio_unitario, subtotal) VALUES (%s, %s, %s, %s, %s)",
                (pedido_id, pid, cant, pu, sub)
            )
            # Descuento automático de insumos según receta y registro en Kardex
            cursor.execute("SELECT insumo_id, cantidad_requerida FROM recetas WHERE producto_id=%s", (pid,))
            recetas = cursor.fetchall()
            for rec in recetas:
                consumo = round(float(rec["cantidad_requerida"]) * cant, 3)
                cursor.execute(
                    "UPDATE insumos SET existencia_actual = GREATEST(0, existencia_actual - %s) WHERE id=%s",
                    (consumo, rec["insumo_id"])
                )
                cursor.execute(
                    "INSERT INTO movimientos_inventario (insumo_id, usuario_id, tipo, cantidad, observacion) VALUES (%s, %s, 'SALIDA_VENTA', %s, %s)",
                    (rec["insumo_id"], session["user"]["id"], consumo, f"Pedido #{pedido_id} ({cant}x {prod_nombre})")
                )

        registrar_bitacora(cursor, session["user"]["id"], "POS", f"Creó pedido #{pedido_id} por ${total:.2f} (desc. ${descuento:.2f})")
        conn.commit()
        return jsonify({"id": pedido_id, "total": total, "descuento": descuento}), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        cursor.close()
        conn.close()


@app.route("/api/pedidos", methods=["GET"])
@auth()
def get_pedidos():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    sql = """
        SELECT p.*, c.nombre AS cliente, u.nombre AS cajero
        FROM pedidos p
        LEFT JOIN clientes c ON c.id = p.cliente_id
        JOIN usuarios u ON u.id = p.cajero_id
        ORDER BY p.id DESC LIMIT 200
    """
    cursor.execute(sql)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(rows)


@app.route("/api/pedidos/<int:pid>", methods=["GET"])
@auth()
def get_pedido_detalle(pid):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM pedidos WHERE id=%s", (pid,))
    pedido = cursor.fetchone()
    if not pedido:
        cursor.close()
        conn.close()
        return jsonify({"error": "No encontrado"}), 404
    cursor.execute(
        "SELECT d.*, pr.nombre FROM pedido_detalles d JOIN productos pr ON pr.id=d.producto_id WHERE d.pedido_id=%s",
        (pid,)
    )
    items = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify({"pedido": pedido, "items": items})


@app.route("/api/pedidos/<int:pid>/estado", methods=["PATCH"])
@auth("COCINERO")
def update_estado_pedido(pid):
    data = request.get_json(silent=True) or {}
    nuevo = data.get("estado")
    if nuevo not in ("PREPARANDO", "LISTO", "ENTREGADO"):
        return jsonify({"error": "Estado inválido"}), 400

    conn = get_connection()
    cursor = conn.cursor()
    extra_time = ""
    if nuevo == "PREPARANDO":
        extra_time = ", inicio_preparacion = NOW()"
    elif nuevo == "LISTO":
        extra_time = ", fin_preparacion = NOW()"

    sql = f"""
        UPDATE pedidos SET estado=%s {extra_time}
        WHERE id=%s AND (
            (estado='PENDIENTE' AND %s='PREPARANDO') OR
            (estado='PREPARANDO' AND %s='LISTO') OR
            (estado='LISTO' AND %s='ENTREGADO')
        )
    """
    cursor.execute(sql, (nuevo, pid, nuevo, nuevo, nuevo))
    affected = cursor.rowcount
    if affected:
        registrar_bitacora(cursor, session["user"]["id"], "COCINA", f"Pedido #{pid} cambió a {nuevo}")
    conn.commit()
    cursor.close()
    conn.close()
    if not affected:
        return jsonify({"error": "Transición no permitida"}), 409
    return jsonify({"ok": True})


@app.route("/api/pedidos/<int:pid>/pagar", methods=["POST"])
@auth("ADMIN", "EMPLEADO", "CAJERO")
def pagar_pedido(pid):
    data = request.get_json(silent=True) or {}
    metodo = data.get("metodo")
    recibido = float(data.get("recibido", -1))

    if metodo not in ("EFECTIVO", "TARJETA", "TRANSFERENCIA") or recibido < 0:
        return jsonify({"error": "Pago inválido"}), 400

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        conn.start_transaction()
        cursor.execute("SELECT * FROM pedidos WHERE id=%s FOR UPDATE", (pid,))
        p = cursor.fetchone()
        if not p:
            raise ValueError("Pedido inexistente")
        if p["pagado"]:
            raise ValueError("Pedido ya pagado")
        total = float(p["total"])
        if metodo == "EFECTIVO" and recibido < total:
            raise ValueError("Efectivo insuficiente")

        cobrado = recibido if metodo == "EFECTIVO" else total
        cambio = round(cobrado - total, 2) if metodo == "EFECTIVO" else 0.0

        cursor.execute(
            "UPDATE pedidos SET pagado=1, metodo_pago=%s, recibido=%s, cambio=%s, pagado_en=NOW() WHERE id=%s",
            (metodo, cobrado, cambio, pid)
        )
        registrar_bitacora(cursor, session["user"]["id"], "CAJA", f"Cobró pedido #{pid} por ${total:.2f} ({metodo})")
        conn.commit()
        return jsonify({"ok": True, "cambio": cambio, "total": total})
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        cursor.close()
        conn.close()


@app.route("/api/resumen", methods=["GET"])
@auth("ADMIN", "EMPLEADO", "CAJERO")
def resumen_hoy():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT COUNT(*) AS ventas,
               COALESCE(SUM(total),0) AS total,
               COALESCE(SUM(CASE WHEN metodo_pago='EFECTIVO' THEN total ELSE 0 END),0) AS efectivo,
               COALESCE(SUM(CASE WHEN metodo_pago='TARJETA' THEN total ELSE 0 END),0) AS tarjeta,
               COALESCE(SUM(CASE WHEN metodo_pago='TRANSFERENCIA' THEN total ELSE 0 END),0) AS transferencia
        FROM pedidos
        WHERE pagado=1 AND DATE(pagado_en)=CURDATE()
    """)
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return jsonify(row)


# --- Dashboard Ejecutivo (6 series + soporte para filtrado interactivo por categoría) ---
@app.route("/api/dashboard", methods=["GET"])
@auth("ADMIN")
def get_dashboard():
    categoria = request.args.get("categoria", "").strip()
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # 1. KPIs (filtrables por categoría)
        if categoria:
            cursor.execute("""
                SELECT COUNT(DISTINCT p.id) AS total_pedidos,
                       COALESCE(SUM(d.subtotal), 0) AS ingresos_totales,
                       COALESCE(SUM(d.subtotal) / NULLIF(COUNT(DISTINCT p.id), 0), 0) AS ticket_promedio
                FROM pedidos p
                JOIN pedido_detalles d ON d.pedido_id = p.id
                JOIN productos pr ON pr.id = d.producto_id
                WHERE p.pagado = 1 AND pr.categoria = %s
            """, (categoria,))
        else:
            cursor.execute("""
                SELECT COUNT(*) AS total_pedidos,
                       COALESCE(SUM(total), 0) AS ingresos_totales,
                       COALESCE(AVG(total), 0) AS ticket_promedio
                FROM pedidos WHERE pagado = 1
            """)
        kpis = cursor.fetchone()

        # 2. Últimos 14 días reales (DESC LIMIT 14 y luego reordenado ASC cronológico)
        if categoria:
            cursor.execute("""
                SELECT * FROM (
                    SELECT DATE(p.pagado_en) AS fecha, SUM(d.subtotal) AS total
                    FROM pedidos p
                    JOIN pedido_detalles d ON d.pedido_id = p.id
                    JOIN productos pr ON pr.id = d.producto_id
                    WHERE p.pagado = 1 AND p.pagado_en IS NOT NULL AND pr.categoria = %s
                    GROUP BY DATE(p.pagado_en)
                    ORDER BY fecha DESC LIMIT 14
                ) sub ORDER BY fecha ASC
            """, (categoria,))
        else:
            cursor.execute("""
                SELECT * FROM (
                    SELECT DATE(pagado_en) AS fecha, SUM(total) AS total
                    FROM pedidos
                    WHERE pagado = 1 AND pagado_en IS NOT NULL
                    GROUP BY DATE(pagado_en)
                    ORDER BY fecha DESC LIMIT 14
                ) sub ORDER BY fecha ASC
            """)
        ventas_dia = cursor.fetchall()

        # 3. Top productos (filtrable por categoría)
        if categoria:
            cursor.execute("""
                SELECT pr.nombre, pr.categoria, SUM(d.cantidad) AS cantidad, SUM(d.subtotal) AS ingresos
                FROM pedido_detalles d
                JOIN pedidos p ON p.id = d.pedido_id
                JOIN productos pr ON pr.id = d.producto_id
                WHERE p.pagado = 1 AND pr.categoria = %s
                GROUP BY pr.id, pr.nombre, pr.categoria
                ORDER BY cantidad DESC LIMIT 6
            """, (categoria,))
        else:
            cursor.execute("""
                SELECT pr.nombre, pr.categoria, SUM(d.cantidad) AS cantidad, SUM(d.subtotal) AS ingresos
                FROM pedido_detalles d
                JOIN pedidos p ON p.id = d.pedido_id
                JOIN productos pr ON pr.id = d.producto_id
                WHERE p.pagado = 1
                GROUP BY pr.id, pr.nombre, pr.categoria
                ORDER BY cantidad DESC LIMIT 6
            """)
        top_productos = cursor.fetchall()

        # 4. Ventas por categoría (Gráfica interactiva maestra - siempre muestra todas las categorías)
        cursor.execute("""
            SELECT pr.categoria, SUM(d.subtotal) AS ingresos, SUM(d.cantidad) AS unidades
            FROM pedido_detalles d
            JOIN pedidos p ON p.id = d.pedido_id
            JOIN productos pr ON pr.id = d.producto_id
            WHERE p.pagado = 1
            GROUP BY pr.categoria
            ORDER BY ingresos DESC
        """)
        ventas_categoria = cursor.fetchall()

        # 5. Distribución por método de pago
        if categoria:
            cursor.execute("""
                SELECT p.metodo_pago, COUNT(DISTINCT p.id) AS conteo, SUM(d.subtotal) AS total
                FROM pedidos p
                JOIN pedido_detalles d ON d.pedido_id = p.id
                JOIN productos pr ON pr.id = d.producto_id
                WHERE p.pagado = 1 AND p.metodo_pago IS NOT NULL AND pr.categoria = %s
                GROUP BY p.metodo_pago
            """, (categoria,))
        else:
            cursor.execute("""
                SELECT metodo_pago, COUNT(*) AS conteo, SUM(total) AS total
                FROM pedidos WHERE pagado = 1 AND metodo_pago IS NOT NULL
                GROUP BY metodo_pago
            """)
        metodos_pago = cursor.fetchall()

        # 6. Ventas por hora del día (detecta horas pico)
        if categoria:
            cursor.execute("""
                SELECT HOUR(p.creado_en) AS hora, COUNT(DISTINCT p.id) AS pedidos, SUM(d.subtotal) AS ingresos
                FROM pedidos p
                JOIN pedido_detalles d ON d.pedido_id = p.id
                JOIN productos pr ON pr.id = d.producto_id
                WHERE p.pagado = 1 AND pr.categoria = %s
                GROUP BY HOUR(p.creado_en)
                ORDER BY hora ASC
            """, (categoria,))
        else:
            cursor.execute("""
                SELECT HOUR(creado_en) AS hora, COUNT(*) AS pedidos, SUM(total) AS ingresos
                FROM pedidos
                WHERE pagado = 1
                GROUP BY HOUR(creado_en)
                ORDER BY hora ASC
            """)
        ventas_hora = cursor.fetchall()

        # 7. Nivel de insumos vs stock mínimo
        cursor.execute("""
            SELECT nombre, existencia_actual, stock_minimo, unidad_medida
            FROM insumos WHERE activo = 1 ORDER BY existencia_actual ASC
        """)
        insumos = cursor.fetchall()

        return jsonify({
            "filtro_categoria": categoria or None,
            "kpis": kpis,
            "ventas_dia": ventas_dia,
            "top_productos": top_productos,
            "ventas_categoria": ventas_categoria,
            "metodos_pago": metodos_pago,
            "ventas_hora": ventas_hora,
            "insumos": insumos
        })
    finally:
        cursor.close()
        conn.close()


# --- Endpoints de los 3 Métodos SAD ---
@app.route("/api/sad/montecarlo", methods=["POST"])
@auth("ADMIN")
def api_montecarlo():
    data = request.get_json(silent=True) or {}
    iteraciones = min(50000, max(100, int(data.get("iteraciones", 10000))))
    dias = min(365, max(1, int(data.get("dias", 30))))
    return jsonify(ejecutar_montecarlo(session["user"]["id"], iteraciones=iteraciones, dias_proyeccion=dias))


@app.route("/api/sad/pearson", methods=["GET"])
@auth("ADMIN")
def api_pearson():
    return jsonify(calcular_pearson(session["user"]["id"]))


@app.route("/api/sad/riesgos", methods=["GET"])
@auth("ADMIN")
def api_riesgos():
    return jsonify(evaluar_matriz_riesgos(session["user"]["id"]))


# --- Endpoint del Chatbot Asistente de IA ---
@app.route("/api/chatbot", methods=["POST"])
@auth("ADMIN")
def api_chatbot():
    data = request.get_json(silent=True) or {}
    pregunta = str(data.get("pregunta", "")).strip()
    if not pregunta:
        return jsonify({"error": "Escribe una pregunta para el asistente"}), 400
    return jsonify(consultar_asistente_ia(session["user"]["id"], pregunta))


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5050))
    debug_mode = os.getenv("FLASK_DEBUG", "0") == "1"
    host = os.getenv("FLASK_HOST", "127.0.0.1")
    app.run(debug=debug_mode, host=host, port=port)