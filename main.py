import os
from typing import Annotated

import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, StringConstraints

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
MODELO = "llama3.2"

app = FastAPI(title="Asistente local con Llama 3.2")


class Pregunta(BaseModel):
    pregunta: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Respuesta(BaseModel):
    respuesta: str


@app.get("/prueba")
def prueba() -> dict[str, str]:
    return {"mensaje": "esto es una prueba"}


@app.post("/promptOllama")
def preguntar(datos: Pregunta) -> Respuesta:
    try:
        respuesta = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json={
                "model": MODELO,
                "messages": [{"role": "user", "content": datos.pregunta}],
                "stream": False,
            },
            timeout=(5, 150),
        )
        respuesta.raise_for_status()
    except requests.exceptions.Timeout as error:
        raise HTTPException(504, "Ollama tardó demasiado en responder.") from error
    except requests.exceptions.ConnectionError as error:
        raise HTTPException(503, "No se pudo conectar con Ollama.") from error
    except requests.exceptions.RequestException as error:
        raise HTTPException(502, "Ollama no pudo procesar la pregunta.") from error

    try:
        contenido = respuesta.json()["message"]["content"]
    except (ValueError, KeyError, TypeError) as error:
        raise HTTPException(502, "Ollama devolvió una respuesta inválida.") from error

    if not isinstance(contenido, str) or not contenido.strip():
        raise HTTPException(502, "Ollama devolvió una respuesta sin texto.")

    return Respuesta(respuesta=contenido)
