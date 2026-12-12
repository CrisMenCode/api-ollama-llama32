# API local con Ollama y Llama 3.2

FastAPI recibe una pregunta en JSON, la envía a Ollama con el modelo `llama3.2` y devuelve el texto generado cuando la respuesta está completa. Cada solicitud se procesa de forma independiente.

## Iniciar el asistente

Se requieren Python 3.10 o posterior y Ollama. Comprueba el servicio y el modelo con `ollama list`.

- Si aparece `llama3.2:latest`, Ollama está activo y el modelo está listo. Pasa directamente a FastAPI.
- Si la lista se muestra pero falta el modelo, ejecuta `ollama pull llama3.2`.
- Si `ollama list` indica que no puede conectarse, ejecuta `ollama serve` y déjalo abierto. Luego vuelve a consultar la lista desde otra terminal.

Si `ollama serve` muestra `bind: address already in use` y `ollama list` funciona, puedes usar la instancia que ya está activa en el puerto `11434`.

Abre [Swagger UI](http://127.0.0.1:8000/docs). Si carga la documentación del asistente, pasa a Postman. Si aún falta iniciar FastAPI, prepara el entorno desde la carpeta del proyecto y ejecuta Uvicorn.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Si ya tienes `.venv`, puedes activarlo directamente. La API consulta Ollama en `http://127.0.0.1:11434` por defecto. Si tu servicio usa otra dirección, define `OLLAMA_BASE_URL` antes de iniciar FastAPI.

## Probar en Postman

1. En Postman de escritorio, abre **Import**. Selecciona `Asistente-Llama-3.2.postman_collection.json` con el selector de archivos o arrastra el archivo desde el gestor de archivos hasta la ventana de importación. Si usas el cuadro de texto, pega el contenido completo del archivo JSON. El nombre del archivo por sí solo genera el mensaje `Nothing to import yet`.
2. En **Collections**, abre **Asistente local con Llama 3.2 → Preguntar a Llama 3.2** y pulsa **Send**. La solicitud usa `POST http://127.0.0.1:8000/promptOllama` y el encabezado `Content-Type: application/json`.
3. Comprueba que Postman muestre **200 OK** y que el JSON incluya el campo `respuesta`. Cambia el valor de `pregunta` en **Body** para hacer tu propia consulta.
4. Para ejecutar todas las verificaciones, selecciona la colección, abre **Run** y ejecútala.

Ejemplo del cuerpo de la solicitud.

```json
{"pregunta": "¿Cuál es la capital de Colombia? Responde solo con el nombre de la ciudad."}
```

Ejemplo de respuesta.

```json
{"respuesta": "Bogotá"}
```

También puedes ejecutar la colección localmente con Postman CLI.

```bash
postman collection run ./Asistente-Llama-3.2.postman_collection.json
```

| Estado HTTP | Significado |
| --- | --- |
| `200` | La API devolvió el texto del modelo. |
| `422` | Falta `pregunta`, está en blanco o su valor no es texto. |
| `502` | Ollama devolvió un error o una respuesta inválida. |
| `503` | FastAPI no pudo conectarse con Ollama. |
| `504` | Se agotó el tiempo de espera de Ollama. |

## Documentación

[Informe técnico](docs/informe-tecnico.docx)
