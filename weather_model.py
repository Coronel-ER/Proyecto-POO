"""
WeatherAI Assistant - Models Module
Clases de modelo que encapsulan los datos de la aplicación.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class WeatherData:
    """
    Modelo de datos del clima.
    Encapsula toda la información meteorológica.
    """
    city: str
    country: str
    temperature: float
    feels_like: float
    temp_min: float
    temp_max: float
    humidity: int
    pressure: int
    description: str
    weather_id: int
    icon: str
    wind_speed: float
    wind_direction: int
    visibility: float
    cloudiness: int
    units: str
    unit_symbol: str
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        """Serializa el modelo a diccionario."""
        return {
            "city": self.city,
            "country": self.country,
            "temperature": self.temperature,
            "feels_like": self.feels_like,
            "temp_min": self.temp_min,
            "temp_max": self.temp_max,
            "humidity": self.humidity,
            "pressure": self.pressure,
            "description": self.description,
            "weather_id": self.weather_id,
            "icon": self.icon,
            "wind_speed": self.wind_speed,
            "wind_direction": self.wind_direction,
            "visibility": self.visibility,
            "cloudiness": self.cloudiness,
            "units": self.units,
            "unit_symbol": self.unit_symbol,
            "timestamp": self.timestamp.isoformat()
        }

    @property
    def is_extreme_heat(self) -> bool:
        """Determina si hay calor extremo."""
        return (self.units == "metric" and self.temperature >= 38) or \
               (self.units == "imperial" and self.temperature >= 100)

    @property
    def is_extreme_cold(self) -> bool:
        """Determina si hay frío extremo."""
        return (self.units == "metric" and self.temperature <= -10) or \
               (self.units == "imperial" and self.temperature <= 14)

    @property
    def is_stormy(self) -> bool:
        """Determina si hay tormenta basado en el ID del clima."""
        return 200 <= self.weather_id <= 232  # Thunderstorm range


@dataclass
class ChatMessage:
    """Modelo de un mensaje de chat."""
    role: str  # 'user' o 'assistant'
    content: str
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass
class ConversationSession:
    """
    Modelo de sesión de conversación.
    Encapsula el historial de mensajes y el contexto climático.
    """
    session_id: str
    weather_context: Optional[WeatherData] = None
    messages: List[ChatMessage] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)

    def add_message(self, role: str, content: str):
        """Agrega un mensaje a la sesión."""
        self.messages.append(ChatMessage(role=role, content=content))

    def get_message_count(self) -> int:
        return len(self.messages)

    def to_dict(self) -> dict:
        return {
            "session_id": self.session_id,
            "weather_context": self.weather_context.to_dict() if self.weather_context else None,
            "messages": [m.to_dict() for m in self.messages],
            "created_at": self.created_at.isoformat(),
            "message_count": self.get_message_count()
        }
