"""
WeatherAI Assistant - Base Service Module
Implementa Abstracción mediante clases abstractas para los servicios API.
"""

from abc import ABC, abstractmethod
import requests
import json
from typing import Any, Dict, Optional


class APIService(ABC):
    """
    Clase abstracta base para todos los servicios API.
    Implementa: Abstracción, Encapsulamiento
    """

    def __init__(self, api_key: str, base_url: str):
        # Encapsulamiento: atributos privados protegidos con name mangling
        self.__api_key = api_key
        self.__base_url = base_url
        self._session = requests.Session()
        self._timeout = 10

    @property
    def api_key(self) -> str:
        """Getter encapsulado para la API key."""
        return self.__api_key

    @property
    def base_url(self) -> str:
        """Getter encapsulado para la URL base."""
        return self.__base_url

    @abstractmethod
    def fetch_data(self, **kwargs) -> Dict[str, Any]:
        """Método abstracto que todas las subclases deben implementar."""
        pass

    @abstractmethod
    def process_response(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Método abstracto para procesar la respuesta de la API."""
        pass

    def _make_request(self, endpoint: str, params: Dict = None, method: str = "GET",
                      json_body: Dict = None, headers: Dict = None) -> Optional[Dict]:
        """
        Método protegido para realizar peticiones HTTP.
        Encapsula la lógica de comunicación con APIs.
        """
        try:
            url = f"{self.__base_url}{endpoint}"
            default_headers = {"Content-Type": "application/json"}
            if headers:
                default_headers.update(headers)

            if method.upper() == "GET":
                response = self._session.get(
                    url, params=params, headers=default_headers, timeout=self._timeout
                )
            elif method.upper() == "POST":
                response = self._session.post(
                    url, params=params, json=json_body,
                    headers=default_headers, timeout=self._timeout
                )
            else:
                raise ValueError(f"Método HTTP no soportado: {method}")

            response.raise_for_status()
            return response.json()

        except requests.exceptions.ConnectionError:
            raise ConnectionError("No se pudo conectar al servidor. Verifica tu conexión a internet.")
        except requests.exceptions.Timeout:
            raise TimeoutError("La solicitud tardó demasiado. Intenta de nuevo.")
        except requests.exceptions.HTTPError as e:
            raise ValueError(f"Error de API ({e.response.status_code}): {e.response.text}")
        except json.JSONDecodeError:
            raise ValueError("La respuesta de la API no es un JSON válido.")

    def validate_response(self, data: Dict[str, Any], required_keys: list) -> bool:
        """Valida que la respuesta contenga las claves necesarias."""
        return all(key in data for key in required_keys)
