"""Paquete de modelos del Sistema de Gestión Veterinaria - ES3"""
from .cliente import Cliente
from .mascota import Mascota
from .veterinario import Veterinario
from .cita import Cita
from .usuario import Usuario
from .consulta_indicador import ConsultaIndicador

__all__ = ["Cliente", "Mascota", "Veterinario", "Cita", "Usuario", "ConsultaIndicador"]
