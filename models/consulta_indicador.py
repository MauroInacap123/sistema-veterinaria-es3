"""Módulo: models/consulta_indicador.py - Clase ConsultaIndicador"""
from datetime import date

class ConsultaIndicador:
    def __init__(self, id_consulta: int, nombre_indicador: str, codigo_indicador: str,
                 fecha_valor: date, valor: float, fecha_consulta: date, 
                 id_usuario: int, sitio_proveedor: str = 'https://mindicador.cl'):
        self._id_consulta = id_consulta
        self._nombre_indicador = nombre_indicador
        self._codigo_indicador = codigo_indicador
        self._fecha_valor = fecha_valor
        self._valor = valor
        self._fecha_consulta = fecha_consulta
        self._id_usuario = id_usuario
        self._sitio_proveedor = sitio_proveedor
    
    @property
    def id_consulta(self) -> int:
        return self._id_consulta
    
    @property
    def nombre_indicador(self) -> str:
        return self._nombre_indicador
    
    @property
    def codigo_indicador(self) -> str:
        return self._codigo_indicador
    
    @property
    def fecha_valor(self) -> date:
        return self._fecha_valor
    
    @property
    def valor(self) -> float:
        return self._valor
    
    @property
    def fecha_consulta(self) -> date:
        return self._fecha_consulta
    
    @property
    def id_usuario(self) -> int:
        return self._id_usuario
    
    @property
    def sitio_proveedor(self) -> str:
        return self._sitio_proveedor
    
    def __str__(self) -> str:
        return f"{self._nombre_indicador}: ${self._valor:,.2f} ({self._fecha_valor})"
