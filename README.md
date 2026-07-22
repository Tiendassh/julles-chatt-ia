# Chatterbox TTS

Este proyecto proporciona un módulo y herramienta de línea de comandos en Python para interactuar con los modelos de síntesis de voz (Text-to-Speech) Chatterbox de Resemble AI alojados en la plataforma de Hugging Face.

## Características

Admite dos métodos de síntesis:
- **Método A (Chatterbox estándar):** Utiliza `InferenceClient` de la biblioteca `huggingface_hub` con el proveedor `fal-ai` y el modelo `ResembleAI/chatterbox`.
- **Método B (Chatterbox Turbo):** Utiliza la biblioteca `requests` para realizar una consulta directa HTTP al router de Replicate en Hugging Face (`resemble-ai/chatterbox-turbo`).

## Requisitos Previos

- Python 3.8 o superior.
- Una cuenta en Hugging Face y un token de API válido (`HF_TOKEN`).

## Instalación

Instale las dependencias necesarias ejecutando:

```bash
pip install -r requirements.txt
```

## Configuración de Variables de Entorno

Debe configurar su token de Hugging Face como variable de entorno antes de ejecutar el script:

En Linux/macOS:
```bash
export HF_TOKEN="su_token_de_huggingface_aquí"
```

En Windows (Símbolo del sistema):
```cmd
set HF_TOKEN="su_token_de_huggingface_aquí"
```

En Windows (PowerShell):
```powershell
$env:HF_TOKEN="su_token_de_huggingface_aquí"
```

## Uso

### Como herramienta de línea de comandos (CLI)

Puede ejecutar el script directamente desde la terminal:

#### 1. Uso básico (Método A - Estándar)
```bash
python chatterbox_tts.py "El resultado de la vida, el universo y todo lo demás es 42" -o audio_salida.wav
```

#### 2. Usando el Método B (Chatterbox Turbo)
```bash
python chatterbox_tts.py "El resultado de la vida, el universo y todo lo demás es 42" -m B -o audio_turbo.wav
```

### Opciones disponibles

```text
Uso: chatterbox_tts.py [-h] [-o OUTPUT] [-m {A,B}] texto

Herramienta de línea de comandos para Chatterbox TTS de Resemble AI usando Hugging Face.

Argumentos posicionales:
  texto                 El texto que desea sintetizar a voz.

Argumentos opcionales:
  -h, --help            Muestra este mensaje de ayuda y sale.
  -o OUTPUT, --output OUTPUT
                        Ruta del archivo de salida (por defecto: salida.wav).
  -m {A,B}, --metodo {A,B}
                        Método de síntesis: 'A' para ResembleAI/chatterbox vía fal-ai, 
                        'B' para resemble-ai/chatterbox-turbo vía Replicate Router (por defecto: A).
```

### Importar como módulo de Python

También puede integrar este módulo en sus propios scripts de Python:

```python
from chatterbox_tts import sintetizar_chatterbox, sintetizar_chatterbox_turbo

# Sintetizar usando el método A
sintetizar_chatterbox("Hola, esto es una prueba con el método estándar.", "salida_a.wav")

# Sintetizar usando el método B
sintetizar_chatterbox_turbo("Hola, esto es una prueba rápida con turbo.", "salida_b.wav")
```

## Pruebas Unitarias

Para ejecutar las pruebas unitarias y verificar el correcto funcionamiento del módulo, ejecute:

```bash
python -m unittest tests/test_chatterbox_tts.py
```
