# WeatherAI Assistant

## Descripción

WeatherAI Assistant es una aplicación web desarrollada en Python utilizando Flask que permite consultar información meteorológica en tiempo real y generar recomendaciones inteligentes mediante inteligencia artificial.

El sistema obtiene datos climáticos de una ciudad mediante una API meteorológica y utiliza un chatbot de IA para proporcionar sugerencias personalizadas relacionadas con las condiciones del clima, tales como recomendaciones de vestimenta, actividades al aire libre y medidas preventivas.

Este proyecto fue desarrollado como parte de la materia de Programación Orientada a Objetos, aplicando los principios fundamentales de la programación orientada a objetos y el consumo de APIs REST.

## Integrantes

* Emiliano Coronel
* Leonardo Robles

## Tecnologías Utilizadas

* Python
* Flask
* HTML5
* CSS3
* JavaScript
* OpenWeather API
* Inteligencia Artificial mediante API externa
* JSON

## Características

* Consulta de clima en tiempo real.
* Búsqueda por ciudad.
* Visualización de temperatura, humedad, velocidad del viento y descripción climática.
* Chatbot inteligente con recomendaciones basadas en las condiciones meteorológicas.
* Interfaz web interactiva.
* Gestión de sesiones de conversación.

## Programación Orientada a Objetos

El proyecto implementa los cuatro pilares de la Programación Orientada a Objetos:

### Encapsulamiento

Uso de atributos privados dentro de las clases para proteger la información y controlar el acceso a los datos.

### Abstracción

Implementación de clases y métodos que ocultan la complejidad interna de los servicios utilizados.

### Herencia

Reutilización de funcionalidades mediante la extensión de clases base para los distintos servicios del sistema.

### Polimorfismo

Uso de métodos con comportamientos diferentes según el tipo de objeto que los implementa.

## Estructura del Proyecto

```text
WeatherAI_Assistant/
│
├── app.py
├── models/
├── services/
├── static/
│   ├── css/
│   ├── js/
│   └── images/
├── templates/
├── requirements.txt
├── .env.example
└── README.md
```

## Instalación

1. Clonar el repositorio:

```bash
git clone URL_DEL_REPOSITORIO
```

2. Crear y activar un entorno virtual:

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

3. Instalar dependencias:

```bash
pip install -r requirements.txt
```

4. Crear un archivo `.env` con las credenciales necesarias.

5. Ejecutar la aplicación:

```bash
python app.py
```

## Objetivo

Desarrollar una aplicación web inteligente que integre APIs externas, inteligencia artificial y Programación Orientada a Objetos para ofrecer información meteorológica y recomendaciones personalizadas de manera eficiente y amigable para el usuario.
