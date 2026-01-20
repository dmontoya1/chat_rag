import os
import google.generativeai as genai
from getpass import getpass

# Pide la key (o pégala directo aquí si es solo para probar rápido)
api_key = getpass("Pega tu Google API Key: ")
genai.configure(api_key=api_key)

print("\n--- Buscando modelos disponibles para tu Key ---")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"✅ Disponible: {m.name}")
except Exception as e:
    print(f"❌ Error al conectar: {e}")