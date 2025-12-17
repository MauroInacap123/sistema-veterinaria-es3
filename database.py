import oracledb
import os
from dotenv import load_dotenv

load_dotenv()

ORACLE_USER = os.getenv("ORACLE_USER")
ORACLE_PASSWORD = os.getenv("ORACLE_PASSWORD")
ORACLE_DSN = os.getenv("ORACLE_DSN")

def get_connection():
    try:
        connection = oracledb.connect(
            user=ORACLE_USER,
            password=ORACLE_PASSWORD,
            dsn=ORACLE_DSN
        )
        return connection
    except oracledb.DatabaseError as e:
        error, = e.args
        print(f"Error de conexión a Oracle: {error.message}")
        raise

def test_connection() -> bool:
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT SYSDATE FROM DUAL")
                result = cursor.fetchone()
                print(f"✓ Conexión exitosa a Oracle. Fecha del servidor: {result[0]}")
                return True
    except Exception as e:
        print(f"✗ Error al conectar con Oracle: {e}")
        return False

if __name__ == "__main__":
    print("Probando conexión a Oracle Database...")
    test_connection()
