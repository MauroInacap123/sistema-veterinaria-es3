"""Servicio para consumo de API de Indicadores Económicos"""
import requests
from datetime import datetime, date
from typing import Optional, List, Dict

class APIService:
    BASE_URL = "https://mindicador.cl/api"
    
    INDICADORES = {
        'uf': 'Unidad de Fomento (UF)',
        'ivp': 'Índice de Valor Promedio (IVP)',
        'dolar': 'Dólar Observado',
        'euro': 'Euro',
        'ipc': 'Índice de Precio al Consumidor (IPC)',
        'utm': 'Unidad Tributaria Mensual (UTM)'
    }
    
    @staticmethod
    def obtener_indicador_actual(codigo: str) -> Optional[Dict]:
        """Obtiene el valor actual de un indicador"""
        try:
            url = f"{APIService.BASE_URL}/{codigo}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if 'serie' in data and len(data['serie']) > 0:
                ultimo = data['serie'][0]
                return {
                    'nombre': data.get('nombre', codigo.upper()),
                    'codigo': data.get('codigo', codigo),
                    'unidad_medida': data.get('unidad_medida', 'Pesos'),
                    'fecha': ultimo['fecha'][:10],
                    'valor': ultimo['valor']
                }
            
            return None
            
        except requests.RequestException as e:
            print(f"✗ Error al consultar API: {e}")
            return None
        except Exception as e:
            print(f"✗ Error inesperado: {e}")
            return None
    
    @staticmethod
    def obtener_indicador_fecha(codigo: str, fecha: str) -> Optional[Dict]:
        """
        Obtiene el valor de un indicador en una fecha específica
        fecha: formato 'dd-mm-yyyy'
        """
        try:
            url = f"{APIService.BASE_URL}/{codigo}/{fecha}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if 'serie' in data and len(data['serie']) > 0:
                item = data['serie'][0]
                return {
                    'nombre': data.get('nombre', codigo.upper()),
                    'codigo': data.get('codigo', codigo),
                    'fecha': item['fecha'][:10],
                    'valor': item['valor']
                }
            
            return None
            
        except requests.RequestException as e:
            print(f"✗ Error al consultar API: {e}")
            return None
    
    @staticmethod
    def obtener_periodo(codigo: str, fecha_inicio: str, fecha_fin: str) -> List[Dict]:
        """
        Obtiene valores de un indicador en un periodo
        fechas: formato 'dd-mm-yyyy'
        """
        try:
            url = f"{APIService.BASE_URL}/{codigo}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if 'serie' not in data:
                return []
            
            inicio = datetime.strptime(fecha_inicio, '%d-%m-%Y')
            fin = datetime.strptime(fecha_fin, '%d-%m-%Y')
            
            resultados = []
            for item in data['serie']:
                fecha_valor = datetime.strptime(item['fecha'][:10], '%Y-%m-%d')
                if inicio <= fecha_valor <= fin:
                    resultados.append({
                        'nombre': data.get('nombre', codigo.upper()),
                        'codigo': data.get('codigo', codigo),
                        'fecha': item['fecha'][:10],
                        'valor': item['valor']
                    })
            
            return sorted(resultados, key=lambda x: x['fecha'])
            
        except requests.RequestException as e:
            print(f"✗ Error al consultar API: {e}")
            return []
        except Exception as e:
            print(f"✗ Error: {e}")
            return []
