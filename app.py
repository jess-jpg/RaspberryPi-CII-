import os
import json
from flask import Flask, request, jsonify
from datetime import datetime
from google import genai
from google.genai.errors import APIError

# ----------------------------------------------------
# 1. Configuración de Flask y la API de Gemini
# ----------------------------------------------------

# Inicializa Flask
app = Flask(__name__)

# Intenta inicializar el cliente de Gemini.
# La biblioteca 'google-genai' buscará automáticamente la clave
# en la variable de entorno del sistema (o del contenedor Docker)
# llamada GEMINI_API_KEY.
try:
    client = genai.Client()
    print("Cliente de Gemini inicializado correctamente.")
except Exception as e:
    client = None
    print(f"ADVERTENCIA: No se pudo inicializar el cliente de Gemini. La funcionalidad de IA estará deshabilitada. Error: {e}")

# ----------------------------------------------------
# 2. Funciones del Chatbot
# ----------------------------------------------------

def invocar_gemini(prompt_usuario):
    """Llama a la API de Gemini para obtener una respuesta."""
    
    if not client:
        return "Lo siento, la función de IA no está activa. Por favor, configura la variable de entorno 'GEMINI_API_KEY' en el contenedor Docker."

    try:
        # Llama al modelo (usando gemini-2.5-flash por su velocidad)
        response = client.models.generate_content(
            model='gemini-2.5-flash', 
            contents=prompt_usuario
        )
        return response.text
    
    except APIError as e:
        # Manejo de errores específicos de la API (ej. clave inválida, límite de peticiones)
        print(f"Error de la API de Gemini: {e}")
        return "Error al comunicarme con Gemini. Revisa si tu clave API es válida o si alcanzaste el límite de peticiones."
    except Exception as e:
        # Manejo de otros errores (ej. conexión)
        print(f"Error desconocido al llamar a Gemini: {e}")
        return "Hubo un error inesperado al procesar la consulta de IA."

def procesar_comando(texto):
    """Procesa el texto de entrada del usuario y determina la respuesta."""
    
    texto_lower = texto.strip().lower()

    # Comando: /gemini [pregunta]
    if texto_lower.startswith("/gemini"):
        # Extrae el prompt después de "/gemini"
        prompt = texto.strip()[len("/gemini"):].strip()
        
        if not prompt:
            return "Por favor, escribe tu consulta después de /gemini (ej: /gemini ¿Qué es la fusión nuclear?)."

        return invocar_gemini(prompt)

    # Comando: /hola
    elif texto_lower == "/hola":
        return "¡Hola! Soy el chatbot local. Puedes usar /gemini seguido de una pregunta para consultar a la IA."
    
    # Comando: /hora
    elif texto_lower == "/hora":
        # Obtener la hora del sistema de la RPi
        hora_actual = datetime.now().strftime("%H:%M:%S")
        return f"La hora actual en la Raspberry Pi es: {hora_actual}"
        
    # Comando: /ayuda
    elif texto_lower == "/ayuda":
        return "Comandos disponibles: /hola, /hora, /ayuda, y ** /gemini [tu pregunta]** para consultar a la IA."
        
    # Comando por defecto
    else:
        return f"Comando '{texto}' no reconocido. Prueba con /ayuda o usa /gemini para consultar a la IA."

# ----------------------------------------------------
# 3. Ruta de la API de Flask
# ----------------------------------------------------

@app.route('/api/chat', methods=['POST'])
def chat():
    """Endpoint que recibe el mensaje POST del frontend y devuelve la respuesta JSON."""
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({"error": "Falta el campo 'message' en el cuerpo JSON."}), 400
            
        mensaje_usuario = data.get('message', '')
        
        # Llama a la lógica principal del chatbot
        respuesta_bot = procesar_comando(mensaje_usuario)
        
        # Devuelve la respuesta en formato JSON
        return jsonify({"response": respuesta_bot})

    except Exception as e:
        # Manejo de errores generales del servidor
        print(f"Error en el endpoint /api/chat: {e}")
        return jsonify({"error": f"Error interno del servidor: {str(e)}"}), 500

# ----------------------------------------------------
# 4. Ejecución
# ----------------------------------------------------

if __name__ == '__main__':
    # Ejecuta el servidor Flask. '0.0.0.0' hace que sea accesible dentro del contenedor Docker.
    app.run(host='0.0.0.0', port=5000)