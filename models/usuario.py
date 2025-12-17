"""Módulo: models/usuario.py - Clase Usuario con hash de contraseñas"""
import bcrypt

class Usuario:
    def __init__(self, id_usuario: int, username: str, password_hash: str, 
                 nombre: str, rol: str = 'USUARIO', activo: int = 1):
        self._id_usuario = id_usuario
        self._username = username
        self._password_hash = password_hash
        self._nombre = nombre
        self._rol = rol
        self._activo = activo
    
    @property
    def id_usuario(self) -> int:
        return self._id_usuario
    
    @property
    def username(self) -> str:
        return self._username
    
    @property
    def password_hash(self) -> str:
        return self._password_hash
    
    @property
    def nombre(self) -> str:
        return self._nombre
    
    @property
    def rol(self) -> str:
        return self._rol
    
    @property
    def activo(self) -> int:
        return self._activo
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Genera hash bcrypt de una contraseña"""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    @staticmethod
    def verificar_password(password: str, hash_almacenado: str) -> bool:
        """Verifica si una contraseña coincide con el hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hash_almacenado.encode('utf-8'))
    
    def es_admin(self) -> bool:
        return self._rol == 'ADMIN'
    
    def __str__(self) -> str:
        return f"Usuario(ID: {self._id_usuario}, Username: {self._username}, Rol: {self._rol})"
