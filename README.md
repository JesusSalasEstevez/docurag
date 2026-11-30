<div align="center">

# 📚 DocuRAG

**Asistente documental con RAG 100 % local: pregunta en lenguaje natural sobre manuales técnicos en PDF y facturas escaneadas, y obtén respuestas fundamentadas con sus fuentes.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-16-000000?logo=nextdotjs&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-4-06B6D4?logo=tailwindcss&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-vector_store-FF6446)
![Ollama](https://img.shields.io/badge/Ollama-qwen2.5:3b-000000?logo=ollama&logoColor=white)
![Docker](https://img.shields.io/badge/Docker_Compose-2496ED?logo=docker&logoColor=white)

<img src="docs/images/01-interfaz-inicial.png" alt="Interfaz inicial de DocuRAG" width="32%">
<img src="docs/images/02-pregunta-incendio-fotovoltaica.png" alt="Respuesta a «¿Qué hacer en caso de incendio de fotovoltaicas?» con la fuente PV-SEC-PM.pdf" width="32%">
<img src="docs/images/03-pregunta-factura.png" alt="Respuesta a «¿Cuál es el importe total de la factura de Climatización Rías Baixas?» con la fuente factura_4.png" width="32%">

<sub>Interfaz inicial · <i>¿Qué hacer en caso de incendio de fotovoltaicas?</i> · <i>¿Cuál es el importe total de la factura de Climatización Rías Baixas?</i></sub>

</div>

---

## ✨ Qué hace

- **Todo en local**: OCR, embeddings, búsqueda vectorial y generación se ejecutan en Docker, sin servicios externos.
- **Ingesta de PDF técnicos** con detección de encabezados y *chunking* semántico: los párrafos se agrupan por sección y se cortan donde cambia el tema.
- **Cada fragmento sabe de qué documento viene**: se le antepone el título del documento (p. ej. *Batería LFP B-10 — Hoja de Datos y Mantenimiento*), así una pregunta como *«¿cuál es la vida útil de la batería?»* encuentra el manual correcto.
- **Facturas en imagen**: OCR con Tesseract y extracción estructurada de los datos con el LLM.
- **Respuestas con fuentes**: cada respuesta cita el documento, la sección y la página de donde sale.
- **Rechazo de lo que no está en la documentación**: si no hay contexto suficiente, el asistente lo dice en lugar de inventar.
- **Evaluación automática** del endpoint `/query` con un conjunto de casos editable.

### Datos de ejemplo

El repositorio incluye un conjunto de datos **ficticio** para probar el sistema:

- `documents/`: cuatro PDF sobre una instalación fotovoltaica doméstica (inversor híbrido HX-5000, batería B-10, cargador de vehículo eléctrico W-22 y procedimiento de seguridad y mantenimiento).
- `invoices/`: cinco facturas en PNG de proveedores ficticios.

Algunas preguntas para empezar:

- *¿Qué distancia libre hay que dejar alrededor del inversor HX-5000?*
- *¿Cuántos ciclos de vida tiene la batería B-10?*
- *¿Qué significa el código de error E-205?*
- *¿Qué hacer en caso de incendio de fotovoltaicas?*
- *¿Cuál es el importe total de la factura de Climatización Rías Baixas?*

## 🛠️ Stack

| | |
| --- | --- |
| **Frontend** | Next.js 16 + React 19 + TypeScript, Tailwind CSS 4, pnpm |
| **Backend** | Python 3.12, FastAPI + Uvicorn, Pydantic, HTTPX |
| **PDF** | PyMuPDF para extraer texto, tamaños de fuente y título del documento |
| **OCR** | Tesseract (`pytesseract`, idioma `spa`) y Pillow |
| **Embeddings** | Sentence Transformers con `intfloat/multilingual-e5-small` |
| **Base vectorial** | ChromaDB persistente con similitud coseno |
| **LLM** | Ollama con `qwen2.5:3b` (configurable con `OLLAMA_MODEL`), acelerado por GPU NVIDIA |
| **Infraestructura** | Docker y Docker Compose, con volúmenes para datos y modelos |

## 🚀 Puesta en marcha

Requiere Docker con el plugin `docker compose`, una GPU NVIDIA con el [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html) y los puertos `3000`, `8000` y `11434` libres.

```bash
cp .env.example .env                       # opcional
cp frontend/.env.example frontend/.env     # opcional
docker compose up -d --build
```

El primer arranque tarda más porque descarga imágenes, el modelo de embeddings y el LLM. Después:

| | |
| --- | --- |
| **Aplicación** | http://localhost:3000 |
| **API** | http://localhost:8000 |
| **Documentación de la API** | http://localhost:8000/docs |

Comandos útiles:

```bash
docker compose ps                  # estado de los servicios
docker compose logs -f backend     # registros de un servicio
docker stats --no-stream           # consumo de CPU y RAM
docker compose down                # detener (conserva los datos)
docker compose down -v             # detener y borrar volúmenes (obliga a reindexar)
```

### Configuración

| Variable | Dónde | Por defecto | Para qué |
| --- | --- | --- | --- |
| `OLLAMA_MODEL` | `.env` | `qwen2.5:3b` | Modelo que genera las respuestas y extrae los datos de las facturas. |
| `NEXT_PUBLIC_API_URL` | `frontend/.env` | `http://localhost:8000` | URL del backend vista desde el navegador. |
| `EMBEDDING_MODEL` | `docker-compose.yml` | `intfloat/multilingual-e5-small` | Modelo de embeddings. |
| `EMBEDDING_DEVICE` | `docker-compose.yml` | `cpu` | Dispositivo para calcular los embeddings. |
| `MAX_CHUNK_SIZE` | backend | `1500` | Tamaño máximo de un fragmento, en caracteres. |
| `SEMANTIC_SIMILARITY_THRESHOLD` | backend | `0.65` | Similitud por debajo de la cual se corta un fragmento. |

Si cambias `OLLAMA_MODEL` con los servicios ya creados, vuelve a ejecutar `docker compose up -d --build`.

## 🧩 Cómo funciona

```
PDF ──► PyMuPDF ──► encabezados ──► chunking semántico ──► «Documento: <título> / Sección: …» ──┐
                                                                                              ├──► embeddings E5 ──► ChromaDB
PNG ──► Tesseract OCR ──► extracción estructurada con el LLM ─────────────────────────────────┘

Pregunta ──► embedding ──► top-k en ChromaDB ──► contexto + prompt ──► Ollama ──► respuesta + fuentes
```

| Servicio | Responsabilidad |
| --- | --- |
| `pdf-ingestion` | Extrae, trocea e indexa los PDF de `documents/` al arrancar. |
| `invoice-ingestion` | Aplica OCR a las facturas de `invoices/`, extrae sus datos con el LLM y las indexa. |
| `ollama` / `ollama-init` | Sirve el LLM y descarga el modelo la primera vez. |
| `backend` | API FastAPI: recuperación y generación de respuestas. |
| `frontend` | Interfaz de chat en Next.js. |

## 🗂️ Cómo está construido

```
.
├── docker-compose.yml
├── documents/                              PDF técnicos de ejemplo
├── invoices/                               facturas PNG de ejemplo
├── backend/
│   ├── app/
│   │   ├── main.py                         aplicación FastAPI
│   │   ├── dependencies.py                 construcción de los servicios
│   │   ├── routes/                         /health y /query
│   │   ├── models/                         documentos, chunks, facturas y consultas
│   │   ├── propmt/rag_prompts.py           prompts del sistema y del usuario
│   │   ├── repositories/
│   │   │   └── vector_store_repository.py  acceso a ChromaDB
│   │   └── services/
│   │       ├── pdf_extraction_service.py   texto, fuentes y título de cada PDF
│   │       ├── heading_detection_service.py detecta secciones por numeración, tamaño y mayúsculas
│   │       ├── semantic_chunking_service.py corta por similitud entre párrafos
│   │       ├── chunking_service.py         monta los fragmentos con título y sección
│   │       ├── embedding_service.py        embeddings E5 (passage: / query:)
│   │       ├── ingestion_service.py        pipeline de ingesta de PDF
│   │       ├── invoice_*_service.py        OCR, extracción, validación e indexado de facturas
│   │       ├── retrieval_service.py        búsqueda de fragmentos relevantes
│   │       └── llm_service.py              llamada a Ollama y mapeo de fuentes
│   └── scripts/
│       ├── ingest_documents.py
│       ├── ingest_invoices.py
│       ├── rag_evaluate.py                 evaluación del endpoint /query
│       └── evaluation_cases.json
└── frontend/
    ├── app/                                layout y página principal
    ├── components/chat/                    chat, mensajes, fuentes y compositor
    ├── lib/api.ts                          cliente del backend
    └── types/chat.ts
```

## 🧪 Evaluación

Con los servicios levantados:

```bash
docker compose exec backend python scripts/rag_evaluate.py
```

Para cada caso comprueba que la API responde, que el rechazo coincide con el esperado, que las respuestas afirmativas incluyen fuentes y la latencia. Los casos están en `backend/scripts/evaluation_cases.json`:

```json
{
  "id": "technical_001",
  "question": "¿Qué distancia libre hay que dejar alrededor del inversor HX-5000?",
  "expected_answer": "300 mm por encima y por debajo del equipo y 200 mm a cada lateral.",
  "expected_refusal": false
}
```

## 🩺 Solución de problemas

<details>
<summary><code>could not select device driver "nvidia" with capabilities: [[gpu]]</code></summary>

Docker no tiene acceso a la GPU. Comprueba que `nvidia-smi` funciona e instala el NVIDIA Container Toolkit (Ubuntu/Debian, incluido WSL2 con Docker Engine nativo):

```bash
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
  sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
  sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list
sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
docker run --rm --gpus all ubuntu nvidia-smi   # comprobación
```

</details>

<details>
<summary><code>failed to bind host port 0.0.0.0:11434/tcp: address already in use</code></summary>

Hay otra instancia de Ollama usando el puerto, normalmente una instalación nativa. Detenla antes de levantar el proyecto:

```bash
sudo systemctl disable --now ollama
```

</details>

<details>
<summary><code>lookup ollama ... no such host</code> o servicios que se quedan en <code>Created</code></summary>

Suele deberse a contenedores de intentos fallidos anteriores. Recréalos (los volúmenes y modelos se conservan):

```bash
docker compose down
docker compose up -d --build
```

</details>

---

<div align="center">
<sub>Los documentos y facturas incluidos son ficticios y se han generado únicamente con fines de demostración.</sub>
</div>
