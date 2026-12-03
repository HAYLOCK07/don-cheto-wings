import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    host = os.getenv("DB_HOST", "127.0.0.1")
    port = int(os.getenv("DB_PORT", 3306))
    user = os.getenv("DB_USER", "root")
    password = os.getenv("DB_PASSWORD", "")
    database = os.getenv("DB_NAME", "don_cheto_wings")

    use_ssl = os.getenv("DB_SSL", "").strip().lower() in ("1", "true", "yes", "on") or (
        host not in ("127.0.0.1", "localhost")
    )

    kwargs = {
        "host": host,
        "port": port,
        "user": user,
        "password": password,
        "database": database,
        "connection_timeout": 15,
    }

    if use_ssl:
        ca_path = os.getenv("DB_SSL_CA", "").strip()
        if ca_path:
            kwargs["ssl_ca"] = ca_path
            kwargs["ssl_verify_cert"] = True
        else:
            kwargs["ssl_disabled"] = False

    conn = mysql.connector.connect(**kwargs)
    cursor = conn.cursor()
    cursor.execute("SET time_zone = '+00:00'")
    cursor.close()
    return conn