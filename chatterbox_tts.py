#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Módulo Chatterbox TTS.
Este script permite realizar la síntesis de voz (Text-to-Speech) utilizando
los modelos Chatterbox de Resemble AI a través de la API de Hugging Face.

Admite dos métodos:
- Método A: InferenceClient de huggingface_hub (con el modelo ResembleAI/chatterbox y el proveedor fal-ai).
- Método B: Solicitudes directas HTTP con requests al router de Replicate en Hugging Face
  para el modelo resemble-ai/chatterbox-turbo.
"""

import os
import sys
import argparse
import base64
import requests
from huggingface_hub import InferenceClient

def obtener_token():
    """
    Obtiene y valida el token de Hugging Face desde las variables de entorno.
    """
    token = os.environ.get("HF_TOKEN")
    if not token:
        print("Error: La variable de entorno 'HF_TOKEN' no está configurada.", file=sys.stderr)
        print("Por favor, configúrela ejecutando: export HF_TOKEN='su_token_de_huggingface'", file=sys.stderr)
        sys.exit(1)
    return token

def sintetizar_chatterbox(texto, archivo_salida):
    """
    Sintetiza texto a voz utilizando el Método A:
    Hugging Face InferenceClient con el proveedor fal-ai y el modelo ResembleAI/chatterbox.

    Parámetros:
        texto (str): El texto a convertir en voz.
        archivo_salida (str): La ruta donde se guardará el archivo de audio.
    """
    token = obtener_token()
    print(f"Iniciando síntesis con Método A (ResembleAI/chatterbox vía fal-ai)...")
    
    try:
        client = InferenceClient(
            provider="fal-ai",
            api_key=token,
        )
        
        # El audio se devuelve como bytes
        audio_bytes = client.text_to_speech(
            texto,
            model="ResembleAI/chatterbox",
        )
        
        if not audio_bytes:
            raise ValueError("La API de Hugging Face devolvió datos de audio vacíos.")
            
        with open(archivo_salida, "wb") as f:
            f.write(audio_bytes)
            
        print(f"¡Éxito! El audio se ha guardado correctamente en: {archivo_salida}")
        return True
        
    except Exception as e:
        print(f"Error durante la síntesis (Método A): {e}", file=sys.stderr)
        return False

def sintetizar_chatterbox_turbo(texto, archivo_salida):
    """
    Sintetiza texto a voz utilizando el Método B:
    Solicitud directa al router de Replicate en Hugging Face para el modelo resemble-ai/chatterbox-turbo.

    Parámetros:
        texto (str): El texto a convertir en voz.
        archivo_salida (str): La ruta donde se guardará el archivo de audio.
    """
    token = obtener_token()
    print(f"Iniciando síntesis con Método B (resemble-ai/chatterbox-turbo vía Replicate Router)...")
    
    api_url = "https://router.huggingface.co/replicate/v1/models/resemble-ai/chatterbox-turbo/predictions"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {
        "text": texto,
    }
    
    try:
        response = requests.post(api_url, headers=headers, json=payload)
        response.raise_for_status()
        resultado = response.json()
        
        # El resultado suele ser un URI de audio de tipo data o una URL/cadena con la codificación de audio en base64 o similar.
        # De acuerdo con la especificación típica de predicciones de Replicate en la API de Hugging Face,
        # el audio puede venir como una URL de salida o bytes codificados en un formato de URI de datos.
        # Procesamos la respuesta según su estructura.
        
        # Verificamos si es una lista de salidas o un diccionario directo
        # De acuerdo con la documentación de predicciones de Replicate, a veces el audio es una cadena de URI de datos "data:audio/wav;base64,..."
        # o una URL directa al archivo de audio.
        # En el ejemplo del usuario:
        # audio, sampling_rate = query({"text": "..."})
        # Audio(audio, rate=sampling_rate)
        # Esto indica que "audio" puede ser un URI de datos, o una URL de audio que el componente IPython Audio puede cargar directamente,
        # o directamente el contenido de audio.
        
        if isinstance(resultado, list) and len(resultado) > 0:
            audio_data = resultado[0]
        elif isinstance(resultado, dict):
            # En algunas respuestas de Replicate / router, el campo 'output' contiene la URL o URI de datos del audio, 
            # o directamente el par de claves devuelto por el router.
            if "output" in resultado:
                audio_data = resultado["output"]
            elif "audio" in resultado:
                audio_data = resultado["audio"]
            else:
                audio_data = resultado
        else:
            audio_data = resultado

        # Si el audio es una cadena que representa un URI de datos base64 ("data:audio/...")
        if isinstance(audio_data, str) and audio_data.startswith("data:"):
            try:
                header, encoded = audio_data.split(",", 1)
                audio_bytes = base64.b64decode(encoded)
            except Exception as b64_err:
                raise ValueError(f"No se pudo decodificar el URI de datos base64: {b64_err}")
        # Si es una URL externa (http/https), la descargamos
        elif isinstance(audio_data, str) and (audio_data.startswith("http://") or audio_data.startswith("https://")):
            print(f"Descargando audio desde la URL de salida: {audio_data}")
            descarga_resp = requests.get(audio_data)
            descarga_resp.raise_for_status()
            audio_bytes = descarga_resp.content
        # Si ya son bytes u otro tipo de cadena
        elif isinstance(audio_data, str):
            # Intentar decodificar como base64 si no tiene cabecera, o tratar como texto codificado
            try:
                audio_bytes = base64.b64decode(audio_data)
            except Exception:
                audio_bytes = audio_data.encode('utf-8')
        elif isinstance(audio_data, bytes):
            audio_bytes = audio_data
        else:
            raise ValueError(f"Estructura de respuesta de audio desconocida o no soportada: {type(audio_data)}")
            
        with open(archivo_salida, "wb") as f:
            f.write(audio_bytes)
            
        print(f"¡Éxito! El audio se ha guardado correctamente en: {archivo_salida}")
        return True
        
    except Exception as e:
        print(f"Error durante la síntesis (Método B): {e}", file=sys.stderr)
        return False

def main():
    parser = argparse.ArgumentParser(
        description="Herramienta de línea de comandos para Chatterbox TTS (Text-to-Speech) de Resemble AI usando Hugging Face."
    )
    parser.add_argument(
        "texto",
        type=str,
        help="El texto que desea sintetizar a voz."
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default="salida.wav",
        help="Ruta del archivo de salida (por defecto: salida.wav)."
    )
    parser.add_argument(
        "-m", "--metodo",
        type=str,
        choices=["A", "B"],
        default="A",
        help="Método de síntesis: 'A' para ResembleAI/chatterbox vía fal-ai, 'B' para resemble-ai/chatterbox-turbo vía Replicate Router (por defecto: A)."
    )

    args = parser.parse_args()

    if args.metodo == "A":
        exito = sintetizar_chatterbox(args.texto, args.output)
    else:
        exito = sintetizar_chatterbox_turbo(args.texto, args.output)

    if not exito:
        sys.exit(1)

if __name__ == "__main__":
    main()
