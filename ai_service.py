"""
WeatherAI Assistant - AI Service Module (Groq)
Usa la API de Groq (LLaMA) para generar recomendaciones inteligentes.
Implementa: Herencia desde APIService, Polimorfismo
"""

from typing import Any, Dict, List
from services.base_service import APIService


class AIService(APIService):

    def __init__(self, api_key: str):
        super().__init__(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1"
        )
        self.__model = "llama-3.1-8b-instant"
        self.__conversation_history: List[Dict] = []
        self.__system_prompt = ""

    @property
    def model(self) -> str:
        return self.__model

    @property
    def conversation_history(self) -> List[Dict]:
        return list(self.__conversation_history)

    def fetch_data(self, **kwargs) -> Dict[str, Any]:
        """Polimorfismo: implementa el método abstracto de APIService."""
        prompt = kwargs.get("prompt")
        weather_data = kwargs.get("weather_data", {})
        user_message = kwargs.get("user_message", "")

        if not prompt and not user_message:
            raise ValueError("Se requiere un prompt o mensaje de usuario.")

        self.__system_prompt = self._build_system_prompt(weather_data)
        message_to_send = prompt or user_message

        self.__conversation_history.append({
            "role": "user",
            "content": message_to_send
        })

        headers = {
            "Authorization": f"Bearer {self.api_key}"
        }

        payload = {
            "model": self.__model,
            "messages": [
                {"role": "system", "content": self.__system_prompt}
            ] + self.__conversation_history,
            "temperature": 0.8,
            "max_tokens": 1024
        }

        raw_data = self._make_request(
            "/chat/completions",
            method="POST",
            json_body=payload,
            headers=headers
        )

        return self.process_response(raw_data)

    def process_response(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Polimorfismo: implementa el método abstracto de APIService."""
        if not raw_data or "choices" not in raw_data:
            raise ValueError("Respuesta inválida del servicio de IA.")

        choices = raw_data.get("choices", [])
        if not choices:
            raise ValueError("No se recibieron respuestas.")

        text_response = choices[0].get("message", {}).get("content", "")

        self.__conversation_history.append({
            "role": "assistant",
            "content": text_response
        })

        return {
            "response": text_response,
            "model": self.__model,
            "usage": raw_data.get("usage", {}),
            "stop_reason": choices[0].get("finish_reason", "stop")
        }

    def generate_weather_recommendations(self, weather_data: Dict[str, Any]) -> Dict[str, Any]:
        """Genera recomendaciones inteligentes basadas en el clima actual."""
        prompt = self._build_recommendation_prompt(weather_data)
        return self.fetch_data(prompt=prompt, weather_data=weather_data)

    def chat(self, user_message: str, weather_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """Procesa un mensaje de chat del usuario."""
        return self.fetch_data(user_message=user_message, weather_data=weather_data or {})

    def clear_history(self):
        """Limpia el historial de conversación."""
        self.__conversation_history = []

    def _build_system_prompt(self, weather_data: Dict[str, Any]) -> str:
        base_prompt = """Eres WeatherAI Assistant, un asistente meteorológico inteligente y amigable.
Habla SIEMPRE en español, usa emojis y da consejos prácticos, específicos y personalizados.
Categorías: 🧥 Vestimenta, 💧 Hidratación, 🏃 Ejercicio, ✈️ Viajes, ⚠️ Alertas, 🌿 Aire libre."""

        if weather_data:
            city = weather_data.get('city', '')
            temp = weather_data.get('temperature', 'N/A')
            feels = weather_data.get('feels_like', 'N/A')
            humidity = weather_data.get('humidity', 'N/A')
            wind = weather_data.get('wind_speed', 'N/A')
            description = weather_data.get('description', 'N/A')
            unit = weather_data.get('unit_symbol', '°C')
            base_prompt += f"""
CLIMA ACTUAL EN {city.upper()}:
- Temperatura: {temp}{unit}, Sensación térmica: {feels}{unit}
- Humedad: {humidity}%, Viento: {wind} m/s
- Condición: {description}
Usa este contexto para personalizar TODAS tus respuestas."""

        return base_prompt

    def _build_recommendation_prompt(self, weather_data: Dict[str, Any]) -> str:
        city = weather_data.get('city', 'esta ciudad')
        temp = weather_data.get('temperature', 'N/A')
        feels = weather_data.get('feels_like', 'N/A')
        humidity = weather_data.get('humidity', 'N/A')
        wind_speed = weather_data.get('wind_speed', 'N/A')
        description = weather_data.get('description', 'N/A')
        unit = weather_data.get('unit_symbol', '°C')

        return f"""Analiza el clima en {city}: {temp}{unit}, sensación {feels}{unit}, humedad {humidity}%, viento {wind_speed} m/s, condición: {description}.

Da recomendaciones completas en español con emojis:
1. 🧥 Vestimenta recomendada
2. 💧 Hidratación
3. 🏃 Actividades físicas
4. 🌿 Actividades al aire libre
5. ✈️ Para viajar
6. ⚠️ Precauciones especiales

Sé amigable, específico y útil."""