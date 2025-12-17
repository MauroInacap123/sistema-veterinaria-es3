"""DAO para Usuario con autenticación"""
import oracledb
from typing import List, Optional
from models.usuario import Usuario
from database import get_connection

class UsuarioDAO:
    @staticmethod
    def create(usuario: Usuario) -> bool:
        sql = "INSERT INTO usuario (id_usuario, username, password_hash, nombre, rol, activo, fecha_creacion) VALUES (:id, :username, :hash, :nombre, :rol, :activo, SYSDATE)"
        try:
            with get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql, {
                        "id": usuario.id_usuario,
                        "username": usuario.username,
                        "hash": usuario.password_hash,
                        "nombre": usuario.nombre,
                        "rol": usuario.rol,
                        "activo": usuario.activo
                    })
                    conn.commit()
                    print(f"✓ Usuario '{usuario.username}' creado exitosamente.")
                    return True
        except oracledb.IntegrityError:
            print(f"✗ Error: El usuario ya existe.")
            return False
        except oracledb.DatabaseError as e:
            print(f"✗ Error: {e}")
            raise
    
    @staticmethod
    def read_by_username(username: str) -> Optional[Usuario]:
        sql = "SELECT id_usuario, username, password_hash, nombre, rol, activo FROM usuario WHERE username = :username AND activo = 1"
        try:
            with get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql, {"username": username})
                    row = cursor.fetchone()
                    if not row:
                        return None
                    return Usuario(*row)
        except oracledb.DatabaseError as e:
            print(f"✗ Error: {e}")
            raise
    
    @staticmethod
    def read_by_id(id_usuario: int) -> Optional[Usuario]:
        sql = "SELECT id_usuario, username, password_hash, nombre, rol, activo FROM usuario WHERE id_usuario = :id"
        try:
            with get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql, {"id": id_usuario})
                    row = cursor.fetchone()
                    if not row:
                        return None
                    return Usuario(*row)
        except oracledb.DatabaseError as e:
            print(f"✗ Error: {e}")
            raise
    
    @staticmethod
    def read_all() -> List[Usuario]:
        sql = "SELECT id_usuario, username, password_hash, nombre, rol, activo FROM usuario ORDER BY username"
        usuarios = []
        try:
            with get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql)
                    for row in cursor:
                        usuarios.append(Usuario(*row))
                    return usuarios
        except oracledb.DatabaseError as e:
            print(f"✗ Error: {e}")
            raise
    
    @staticmethod
    def create_with_sequence() -> int:
        sql = "SELECT seq_usuario.NEXTVAL FROM DUAL"
        try:
            with get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql)
                    return cursor.fetchone()[0]
        except oracledb.DatabaseError as e:
            print(f"✗ Error: {e}")
            return -1
