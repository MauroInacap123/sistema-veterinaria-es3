"""Servicio de Autenticación SIMPLIFICADO (sin bcrypt)"""
from dao.usuario_dao import UsuarioDAO
from models.usuario import Usuario
from typing import Optional

class AuthService:
    @staticmethod
    def login(username: str, password: str) -> Optional[Usuario]:
        """Autentica un usuario (versión simple)"""
        usuario = UsuarioDAO.read_by_username(username)
        
        if not usuario:
            return None
        
        # Comparación directa (sin bcrypt)
        if password == usuario.password_hash:
            return usuario
        
        return None
    
    @staticmethod
    def registrar_usuario(username: str, password: str, nombre: str, rol: str = 'USUARIO') -> bool:
        """Registra un nuevo usuario"""
        nuevo_id = UsuarioDAO.create_with_sequence()
        if nuevo_id <= 0:
            return False
        
        # Contraseña sin hash (versión simple)
        usuario = Usuario(nuevo_id, username, password, nombre, rol, 1)
        
        return UsuarioDAO.create(usuario)