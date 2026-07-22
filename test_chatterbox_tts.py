#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Pruebas unitarias para el módulo Chatterbox TTS.
Verifica el análisis de argumentos en CLI, validaciones de variables de entorno,
y el correcto funcionamiento de los dos métodos de síntesis de voz (simulando peticiones).
"""

import os
import unittest
from unittest.mock import patch, MagicMock, mock_open
import sys
import requests

# Asegurar que el directorio actual esté en la ruta para poder importar chatterbox_tts
sys.path.insert(0, os.path.abspath(os.path.dirname(os.path.dirname(__file__))))
import chatterbox_tts

class TestChatterboxTTS(unittest.TestCase):

    def setUp(self):
        # Limpiar/restaurar variable de entorno HF_TOKEN en las pruebas
        self.original_token = os.environ.get("HF_TOKEN")
        if "HF_TOKEN" in os.environ:
            del os.environ["HF_TOKEN"]

    def tearDown(self):
        if self.original_token is not None:
            os.environ["HF_TOKEN"] = self.original_token
        elif "HF_TOKEN" in os.environ:
            del os.environ["HF_TOKEN"]

    @patch("sys.exit")
    def test_obtener_token_sin_token(self, mock_exit):
        """Verifica que lanzar error si la variable HF_TOKEN no está configurada."""
        chatterbox_tts.obtener_token()
        mock_exit.assert_called_with(1)

    def test_obtener_token_con_token(self):
        """Verifica que se retorne el token correctamente si está configurado."""
        os.environ["HF_TOKEN"] = "token_de_prueba"
        token = chatterbox_tts.obtener_token()
        self.assertEqual(token, "token_de_prueba")

    @patch("chatterbox_tts.InferenceClient")
    @patch("builtins.open", new_callable=mock_open)
    def test_sintetizar_chatterbox_metodo_a_exito(self, mock_file, mock_client_class):
        """Prueba exitosa del Método A (InferenceClient)."""
        os.environ["HF_TOKEN"] = "token_prueba"
        
        # Simular el cliente y el método text_to_speech
        mock_client_instance = MagicMock()
        mock_client_instance.text_to_speech.return_value = b"bytes_de_audio_recibidos"
        mock_client_class.return_value = mock_client_instance

        exito = chatterbox_tts.sintetizar_chatterbox("Hola mundo", "test_salida.wav")
        
        self.assertTrue(exito)
        mock_client_class.assert_called_with(provider="fal-ai", api_key="token_prueba")
        mock_client_instance.text_to_speech.assert_called_with("Hola mundo", model="ResembleAI/chatterbox")
        mock_file.assert_called_with("test_salida.wav", "wb")
        mock_file().write.assert_called_with(b"bytes_de_audio_recibidos")

    @patch("chatterbox_tts.InferenceClient")
    def test_sintetizar_chatterbox_metodo_a_error(self, mock_client_class):
        """Prueba de fallo del Método A si ocurre una excepción."""
        os.environ["HF_TOKEN"] = "token_prueba"
        mock_client_instance = MagicMock()
        mock_client_instance.text_to_speech.side_effect = Exception("Error de conexión con Hugging Face")
        mock_client_class.return_value = mock_client_instance

        exito = chatterbox_tts.sintetizar_chatterbox("Hola mundo", "test_salida.wav")
        self.assertFalse(exito)

    @patch("requests.post")
    @patch("builtins.open", new_callable=mock_open)
    def test_sintetizar_chatterbox_turbo_metodo_b_data_uri(self, mock_file, mock_post):
        """Prueba exitosa del Método B decodificando un URI de datos base64."""
        os.environ["HF_TOKEN"] = "token_prueba"
        
        # Simular respuesta de requests.post que devuelve una cadena data URI
        mock_response = MagicMock()
        mock_response.status_code = 200
        # "test" codificado en base64 es "dGVzdA=="
        mock_response.json.return_value = "data:audio/wav;base64,dGVzdA=="
        mock_post.return_value = mock_response

        exito = chatterbox_tts.sintetizar_chatterbox_turbo("El universo es 42", "test_turbo.wav")
        
        self.assertTrue(exito)
        mock_post.assert_called_once()
        mock_file.assert_called_with("test_turbo.wav", "wb")
        mock_file().write.assert_called_with(b"test")

    @patch("requests.get")
    @patch("requests.post")
    @patch("builtins.open", new_callable=mock_open)
    def test_sintetizar_chatterbox_turbo_metodo_b_url(self, mock_file, mock_post, mock_get):
        """Prueba exitosa del Método B descargando desde una URL."""
        os.environ["HF_TOKEN"] = "token_prueba"
        
        # Simular respuesta de post con URL
        mock_post_resp = MagicMock()
        mock_post_resp.status_code = 200
        mock_post_resp.json.return_value = {"output": "https://replicate.delivery/audio.wav"}
        mock_post.return_value = mock_post_resp

        # Simular descarga
        mock_get_resp = MagicMock()
        mock_get_resp.status_code = 200
        mock_get_resp.content = b"audio_descargado_bytes"
        mock_get.return_value = mock_get_resp

        exito = chatterbox_tts.sintetizar_chatterbox_turbo("Descargar audio", "test_url.wav")
        
        self.assertTrue(exito)
        mock_post.assert_called_once()
        mock_get.assert_called_with("https://replicate.delivery/audio.wav")
        mock_file.assert_called_with("test_url.wav", "wb")
        mock_file().write.assert_called_with(b"audio_descargado_bytes")

    @patch("requests.post")
    def test_sintetizar_chatterbox_turbo_metodo_b_error_http(self, mock_post):
        """Prueba de error del Método B ante fallos en la solicitud HTTP."""
        os.environ["HF_TOKEN"] = "token_prueba"
        
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("401 Unauthorized")
        mock_post.return_value = mock_response

        exito = chatterbox_tts.sintetizar_chatterbox_turbo("Fallo seguro", "test_fallo.wav")
        self.assertFalse(exito)

if __name__ == "__main__":
    unittest.main()
