"""
WeatherAI Assistant - Weather Service Module
Implementa Herencia desde APIService y Polimorfismo en fetch_data/process_response.
"""

from typing import Any, Dict
from services.base_service import APIService


class WeatherService(APIService):
    """
    Servicio de clima que hereda de APIService.
    Implementa: Herencia, Polimorfismo, Encapsulamiento
    """

    def __init__(self, api_key: str):
        # Herencia: llamada al constructor padre
        super().__init__(
            api_key=api_key,
            base_url="https://api.openweathermap.org/data/2.5"
        )
        self.__units = "metric"
        self.__language = "es"

    @property
    def units(self) -> str:
        return self.__units

    @units.setter
    def units(self, value: str):
        if value not in ["metric", "imperial", "standard"]:
            raise ValueError("Unidades inválidas. Use 'metric', 'imperial' o 'standard'.")
        self.__units = value

    def fetch_data(self, **kwargs) -> Dict[str, Any]:
        """
        Polimorfismo: implementa el método abstracto de APIService.
        Obtiene datos del clima actual para una ciudad.
        """
        city = kwargs.get("city")
        if not city:
            raise ValueError("Se requiere el nombre de la ciudad.")

        params = {
            "q": city,
            "appid": self.api_key,
            "units": self.__units,
            "lang": self.__language
        }

        raw_data = self._make_request("/weather", params=params)

        if not self.validate_response(raw_data, ["main", "weather", "wind", "name"]):
            raise ValueError("La respuesta del clima no tiene el formato esperado.")

        return self.process_response(raw_data)

    def process_response(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Polimorfismo: implementa el método abstracto de APIService.
        Transforma la respuesta cruda de OpenWeatherMap en datos limpios.
        """
        weather_info = raw_data["weather"][0]
        main_data = raw_data["main"]
        wind_data = raw_data["wind"]
        sys_data = raw_data.get("sys", {})

        return {
            "city": raw_data.get("name", "Desconocida"),
            "country": sys_data.get("country", ""),
            "temperature": round(main_data.get("temp", 0), 1),
            "feels_like": round(main_data.get("feels_like", 0), 1),
            "temp_min": round(main_data.get("temp_min", 0), 1),
            "temp_max": round(main_data.get("temp_max", 0), 1),
            "humidity": main_data.get("humidity", 0),
            "pressure": main_data.get("pressure", 0),
            "description": weather_info.get("description", "").capitalize(),
            "weather_id": weather_info.get("id", 800),
            "icon": weather_info.get("icon", "01d"),
            "wind_speed": round(wind_data.get("speed", 0), 1),
            "wind_direction": wind_data.get("deg", 0),
            "visibility": round(raw_data.get("visibility", 0) / 1000, 1),
            "cloudiness": raw_data.get("clouds", {}).get("all", 0),
            "units": self.__units,
            "unit_symbol": "°C" if self.__units == "metric" else "°F",
        }

    def get_forecast(self, city: str) -> Dict[str, Any]:
        """Obtiene el pronóstico de 5 días."""
        params = {
            "q": city,
            "appid": self.api_key,
            "units": self.__units,
            "lang": self.__language,
            "cnt": 8
        }

        raw_data = self._make_request("/forecast", params=params)
        return self._process_forecast(raw_data)

    def _process_forecast(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Procesa el pronóstico horario."""
        forecasts = []
        for item in raw_data.get("list", [])[:8]:
            forecasts.append({
                "datetime": item.get("dt_txt", ""),
                "temperature": round(item["main"]["temp"], 1),
                "description": item["weather"][0]["description"].capitalize(),
                "icon": item["weather"][0]["icon"],
                "humidity": item["main"]["humidity"],
                "wind_speed": round(item["wind"]["speed"], 1),
            })
        return {"city": raw_data.get("city", {}).get("name", ""), "forecast": forecasts}
