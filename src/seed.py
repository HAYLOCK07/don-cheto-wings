import os
import bcrypt
from dotenv import load_dotenv
from src.db import get_connection

load_dotenv()

def seed():
    admin_pass = os.getenv("SEED_ADMIN_PASSWORD", "AdminDonCheto2026!")
    emp_pass = os.getenv("SEED_EMPLEADO_PASSWORD", "EmpleadoCheto2026!")

    admin_hash = bcrypt.hashpw(admin_pass.encode("utf-8"), bcrypt.gensalt(12)).decode("utf-8")
    emp_hash = bcrypt.hashpw(emp_pass.encode("utf-8"), bcrypt.gensalt(12)).decode("utf-8")

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # 1. Usuario ADMIN
        cursor.execute("""
            INSERT INTO usuarios (nombre, usuario, password_hash, rol)
            VALUES ('Administrador', 'admin', %s, 'ADMIN')
            ON DUPLICATE KEY UPDATE password_hash = VALUES(password_hash), rol = 'ADMIN'
        """, (admin_hash,))

        # 2. Usuario EMPLEADO
        cursor.execute("""
            INSERT INTO usuarios (nombre, usuario, password_hash, rol)
            VALUES ('Empleado Caja y Cocina', 'empleado', %s, 'EMPLEADO')
            ON DUPLICATE KEY UPDATE password_hash = VALUES(password_hash), rol = 'EMPLEADO'
        """, (emp_hash,))

        # 3. Productos base si está vacía la tabla
        cursor.execute("SELECT COUNT(*) FROM productos")
        if cursor.fetchone()[0] == 0:
            productos = [
                ("Alitas 6 piezas", "Alitas", 95.00, 42.00, 50),
                ("Alitas 10 piezas BBQ", "Alitas", 135.00, 58.00, 50),
                ("Boneless 250g", "Boneless", 85.00, 38.00, 50),
                ("Papas francesas", "Complementos", 45.00, 15.00, 80),
                ("Refresco 600ml", "Bebidas", 30.00, 14.00, 100),
            ]
            cursor.executemany(
                "INSERT INTO productos (nombre, categoria, precio, costo_estimado, stock) VALUES (%s, %s, %s, %s, %s)",
                productos
            )

        conn.commit()
        print(f"Datos iniciales listos -> admin / {admin_pass} | empleado / {emp_pass}")
    except Exception as e:
        conn.rollback()
        print("Error en seed:", e)
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    seed()