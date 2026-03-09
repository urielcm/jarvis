import json
import os
import tinytuya
from openai import OpenAI

# ================================
# API KEY DESDE VARIABLES DE ENTORNO
# ================================

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("No se encontró OPENAI_API_KEY en las variables de entorno")

client = OpenAI(api_key=api_key)

# ================================
# CARGAR DISPOSITIVOS
# ================================

with open("devices.json") as f:
    devices = json.load(f)

device_names = [d["name"] for d in devices]

# ================================
# PROMPT DEL SISTEMA
# ================================

system_prompt = f"""
Eres Jarvis, un asistente que controla dispositivos inteligentes del hogar.

Dispositivos disponibles:

{device_names}

Debes interpretar el comando del usuario y devolver SOLO JSON.

Formato:

{{
 "device": "nombre exacto del dispositivo",
 "action": "on" | "off"
}}

Ejemplo:

Usuario: Jarvis apaga cubo

Respuesta:

{{
 "device": "Cubo",
 "action": "off"
}}

Si el usuario menciona algo parecido a un dispositivo,
elige el dispositivo más cercano de la lista.

No expliques nada.
Solo devuelve JSON.
"""

# ================================
# INPUT USUARIO
# ================================

command = input("Comando: ")

# ================================
# LLAMADA AL LLM
# ================================

response = client.responses.create(
    model="gpt-4.1-mini",
    input=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": command}
    ]
)

result = response.output_text
print("Interpretación LLM:", result)

data = json.loads(result)

device_name = data["device"]
action = data["action"]

# ================================
# BUSCAR DISPOSITIVO
# ================================

device_info = next(d for d in devices if d["name"] == device_name)

# ================================
# CONECTAR AL FOCO
# ================================

device = tinytuya.OutletDevice(
    device_info["id"],
    device_info["ip"],
    device_info["key"]
)

device.set_version(float(device_info.get("version", "3.3")))

# ================================
# EJECUTAR ACCION
# ================================

if action == "on":
    print("Encendiendo", device_name)
    device.set_status(True, 20)

elif action == "off":
    print("Apagando", device_name)
    device.set_status(False, 20)

else:
    print("Acción no válida")