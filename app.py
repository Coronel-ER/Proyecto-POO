"""
WeatherAI Assistant - Main Flask Application
Punto de entrada de la aplicación web.
Implementa el controlador principal usando POO.
"""

import os
import uuid
from flask import Flask, render_template, request, jsonify, session
from dotenv import load_dotenv
load_dotenv()
from services.weather_service import WeatherService
from services.ai_service import AIService
from models.weather_model import WeatherData, ConversationSession


class WeatherAIApp:

    def __init__(self):
        self.__app = Flask(__name__)
        self.__app.secret_key = os.environ.get("SECRET_KEY", "weatherai-secret-2024")

        weather_api_key = os.environ.get("OPENWEATHER_API_KEY", "")
        ai_api_key = os.environ.get("ANTHROPIC_API_KEY", "")

        self.__weather_service = WeatherService(api_key=weather_api_key)
        self.__ai_service = AIService(api_key=ai_api_key)

        self.__sessions: dict = {}
        self.__register_routes()

    @property
    def flask_app(self) -> Flask:
        return self.__app

    def __register_routes(self):
        @self.__app.route("/")
        def index():
            return render_template("index.html")

        @self.__app.route("/api/weather", methods=["POST"])
        def get_weather():
            return self.__handle_weather_request()

        @self.__app.route("/api/chat", methods=["POST"])
        def chat():
            return self.__handle_chat_request()

        @self.__app.route("/api/chat/clear", methods=["POST"])
        def clear_chat():
            return self.__handle_clear_chat()

        @self.__app.route("/api/health", methods=["GET"])
        def health():
            return jsonify({"status": "ok", "service": "WeatherAI Assistant"})

    def __handle_weather_request(self):
        try:
            data = request.get_json()
            if not data or "city" not in data:
                return jsonify({"error": "Se requiere el nombre de la ciudad."}), 400

            city = data["city"].strip()
            if not city:
                return jsonify({"error": "El nombre de la ciudad no puede estar vacío."}), 400

            weather_dict = self.__weather_service.fetch_data(city=city)
            weather_model = WeatherData(**weather_dict)

            session_id = session.get("session_id")
            if not session_id:
                session_id = str(uuid.uuid4())
                session["session_id"] = session_id

            if session_id not in self.__sessions:
                self.__sessions[session_id] = ConversationSession(session_id=session_id)

            conv_session = self.__sessions[session_id]
            conv_session.weather_context = weather_model
            self.__ai_service.clear_history()

            weather_dict_for_ai = weather_model.to_dict()
            ai_response = self.__ai_service.generate_weather_recommendations(weather_dict_for_ai)
            conv_session.add_message("assistant", ai_response["response"])

            return jsonify({
                "success": True,
                "weather": weather_model.to_dict(),
                "recommendations": ai_response["response"],
                "session_id": session_id
            })

        except ValueError as e:
            return jsonify({"error": str(e)}), 400
        except ConnectionError as e:
            return jsonify({"error": str(e)}), 503
        except TimeoutError as e:
            return jsonify({"error": str(e)}), 504
        except Exception as e:
            return jsonify({"error": f"Error inesperado: {str(e)}"}), 500

    def __handle_chat_request(self):
        try:
            data = request.get_json()
            if not data or "message" not in data:
                return jsonify({"error": "Se requiere un mensaje."}), 400

            user_message = data["message"].strip()
            if not user_message:
                return jsonify({"error": "El mensaje no puede estar vacío."}), 400

            session_id = session.get("session_id")
            weather_data = None

            if session_id and session_id in self.__sessions:
                conv_session = self.__sessions[session_id]
                conv_session.add_message("user", user_message)
                if conv_session.weather_context:
                    weather_data = conv_session.weather_context.to_dict()

            ai_response = self.__ai_service.chat(
                user_message=user_message,
                weather_data=weather_data
            )

            if session_id and session_id in self.__sessions:
                self.__sessions[session_id].add_message("assistant", ai_response["response"])

            return jsonify({
                "success": True,
                "response": ai_response["response"]
            })

        except ValueError as e:
            return jsonify({"error": str(e)}), 400
        except Exception as e:
            return jsonify({"error": f"Error en el chat: {str(e)}"}), 500

    def __handle_clear_chat(self):
        session_id = session.get("session_id")
        if session_id and session_id in self.__sessions:
            self.__sessions[session_id].messages.clear()
            self.__ai_service.clear_history()
        return jsonify({"success": True, "message": "Historial limpiado."})

    def run(self, debug: bool = False, host: str = "0.0.0.0", port: int = 5000):
        self.__app.run(debug=debug, host=host, port=port)


weather_ai_app = WeatherAIApp()
app = weather_ai_app.flask_app

if __name__ == "__main__":
    weather_ai_app.run(debug=True)