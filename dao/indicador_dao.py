"""DAO para ConsultaIndicador"""
import oracledb
from typing import List, Optional
from datetime import date
from models.consulta_indicador import ConsultaIndicador
from database import get_connection

class IndicadorDAO:
    @staticmethod
    def create(consulta: ConsultaIndicador) -> bool:
        sql = """INSERT INTO consulta_indicador 
                 (id_consulta, nombre_indicador, codigo_indicador, fecha_valor, valor, 
                  fecha_consulta, id_usuario, sitio_proveedor) 
                 VALUES (:id, :nombre, :codigo, :fecha_valor, :valor, :fecha_consulta, :id_usuario, :sitio)"""
        try:
            with get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql, {
                        "id": consulta.id_consulta,
                        "nombre": consulta.nombre_indicador,
                        "codigo": consulta.codigo_indicador,
                        "fecha_valor": consulta.fecha_valor,
                        "valor": consulta.valor,
                        "fecha_consulta": consulta.fecha_consulta,
                        "id_usuario": consulta.id_usuario,
                        "sitio": consulta.sitio_proveedor
                    })
                    conn.commit()
                    print(f"✓ Consulta de {consulta.nombre_indicador} registrada exitosamente.")
                    return True
        except oracledb.DatabaseError as e:
            print(f"✗ Error: {e}")
            raise
    
    @staticmethod
    def read_by_usuario(id_usuario: int) -> List[ConsultaIndicador]:
        sql = """SELECT id_consulta, nombre_indicador, codigo_indicador, fecha_valor, valor, 
                        fecha_consulta, id_usuario, sitio_proveedor 
                 FROM consulta_indicador WHERE id_usuario = :id ORDER BY fecha_consulta DESC"""
        consultas = []
        try:
            with get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql, {"id": id_usuario})
                    for row in cursor:
                        consultas.append(ConsultaIndicador(*row))
                    return consultas
        except oracledb.DatabaseError as e:
            print(f"✗ Error: {e}")
            raise
    
    @staticmethod
    def read_all(limit: int = 50) -> List[ConsultaIndicador]:
        sql = f"""SELECT id_consulta, nombre_indicador, codigo_indicador, fecha_valor, valor, 
                         fecha_consulta, id_usuario, sitio_proveedor 
                  FROM consulta_indicador ORDER BY fecha_consulta DESC FETCH FIRST {limit} ROWS ONLY"""
        consultas = []
        try:
            with get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql)
                    for row in cursor:
                        consultas.append(ConsultaIndicador(*row))
                    return consultas
        except oracledb.DatabaseError as e:
            print(f"✗ Error: {e}")
            raise
    
    @staticmethod
    def create_with_sequence() -> int:
        sql = "SELECT seq_consulta.NEXTVAL FROM DUAL"
        try:
            with get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql)
                    return cursor.fetchone()[0]
        except oracledb.DatabaseError as e:
            print(f"✗ Error: {e}")
            return -1
