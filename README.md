# DocuRAG – Asistente documental con RAG local

Sistema local de consulta documental basado en RAG (*Retrieval-Augmented Generation*) que permite consultar documentación técnica en PDF y facturas en imagen, obtener respuestas fundamentadas y visualizar las fuentes utilizadas.

Todo el procesamiento (OCR, embeddings, búsqueda vectorial y generación) se ejecuta en local mediante Docker, sin depender de servicios externos.

### Datos de ejemplo

El repositorio incluye un conjunto de datos **ficticio** para probar el sistema:

- `documents/`: cuatro documentos técnicos en PDF sobre una instalación fotovoltaica doméstica (inversor híbrido HX-5000, batería B-10, cargador de vehículo eléctrico W-22 y procedimiento de seguridad y mantenimiento).
- `invoices/`: cinco facturas en PNG de proveedores ficticios, procesadas mediante OCR y extracción estructurada con el LLM.

Ejemplos de preguntas:

- *¿Qué distancia libre hay que dejar alrededor del inversor HX-5000?*
- *¿Cuántos ciclos de vida tiene la batería B-10?*
- *¿Qué significa el código de error E-205?*
- *¿Cuánto se pagó por el retoque fotográfico?*
- *¿Qué facturas superan los 2.000 euros?*

### Capturas

<table>
  <tr>
    <td align="center" width="33%"><img src="docs/images/01-interfaz-inicial.png" alt="Interfaz inicial de DocuRAG"></td>
    <td align="center" width="33%"><img src="docs/images/02-pregunta-incendio-fotovoltaica.png" alt="Respuesta sobre actuación ante incendio con la fuente PV-SEC-PM.pdf"></td>
    <td align="center" width="33%"><img src="docs/images/03-pregunta-factura.png" alt="Respuesta con el importe de la factura y la fuente factura_4.png"></td>
  </tr>
  <tr>
    <td align="center"><sub><b>Interfaz inicial</b></sub></td>
    <td align="center"><sub><b>Documentación técnica</b><br><i>¿Qué hacer en caso de incendio de fotovoltaicas?</i></sub></td>
    <td align="center"><sub><b>Facturas</b><br><i>¿Cuál es el importe total de la factura de Climatización Rías Baixas?</i></sub></td>
  </tr>
</table>

### Stack tecnológico

| Capa | Tecnologías |
|---|---|
| Frontend | Next.js 16, React 19, TypeScript, Tailwind CSS 4, pnpm |
| Backend | Python 3.12, FastAPI, Uvicorn, Pydantic, HTTPX |
| Procesamiento de PDF | PyMuPDF (extracción de texto, detección de encabezados y título del documento) |
| OCR de facturas | Tesseract (`pytesseract`, idioma `spa`) y Pillow |
| Embeddings | Sentence Transformers con `intfloat/multilingual-e5-small` |
| Base de datos vectorial | ChromaDB (persistente, similitud coseno) |
| LLM | Ollama con `qwen2.5:3b` (configurable mediante `OLLAMA_MODEL`), aceleración por GPU NVIDIA |
| Infraestructura | Docker y Docker Compose |

## 1. Requisitos previos

Para ejecutar el proyecto se necesita:

- Docker.
- Docker Compose (plugin `docker compose`).
- Git, para clonar el repositorio.
- Una GPU NVIDIA con sus drivers y el [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html), ya que el servicio `ollama` reserva la GPU (ver [Solución de problemas](#9-solución-de-problemas)).
- Recursos de hardware suficientes para ejecutar los modelos seleccionados.
- Los puertos `3000`, `8000` y `11434` libres en la máquina.

La aplicación se ejecuta mediante contenedores Docker, evitando la necesidad de instalar manualmente las dependencias de Python, Node.js o los servicios de infraestructura.

## 2. Arquitectura

La solución está compuesta por los siguientes servicios:

| Servicio | Responsabilidad |
|---|---|
| `frontend` | Interfaz de usuario desarrollada con Next.js, React y Tailwind CSS. |
| `backend` | API REST desarrollada con FastAPI. Gestiona la ingesta, recuperación documental y generación de respuestas. |
| `ollama` | Ejecución local del modelo de lenguaje. |
| ChromaDB | Almacenamiento y recuperación de embeddings vectoriales. |

Los datos persistentes se almacenan mediante volúmenes Docker para conservar la información entre reinicios.

## 3. Puesta en marcha

### 3.1. Configurar las variables de entorno

Los ficheros `.env` no se versionan. El repositorio incluye plantillas `.env.example` con valores por defecto que funcionan sin cambios:

```bash
cp .env.example .env
cp frontend/.env.example frontend/.env
```

| Fichero | Variable | Valor por defecto | Descripción |
|---|---|---|---|
| `.env` | `OLLAMA_MODEL` | `qwen2.5:3b` | Modelo de Ollama usado para generar respuestas y extraer datos de las facturas. Se descarga automáticamente en el primer arranque. |
| `frontend/.env` | `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | URL del backend vista desde el navegador. |

Ambos ficheros son opcionales: si no existen, se usan los valores por defecto.

El resto de la configuración del backend se define directamente en `docker-compose.yml`:

| Variable | Valor | Descripción |
|---|---|---|
| `OLLAMA_BASE_URL` | `http://ollama:11434` | Dirección del servicio Ollama dentro de la red de Docker. |
| `EMBEDDING_MODEL` | `intfloat/multilingual-e5-small` | Modelo de embeddings (se descarga de Hugging Face en el primer arranque). |
| `EMBEDDING_DEVICE` | `cpu` | Dispositivo para calcular los embeddings. |
| `EMBEDDING_BATCH_SIZE` | `32` | Tamaño de lote al calcular embeddings. |
| `HF_HOME` | `/models/huggingface` | Caché de modelos de Hugging Face (volumen persistente). |
| `INVOICES_DIR` | `/app/invoices` | Directorio de facturas que procesa `invoice-ingestion`. |

Variables opcionales del backend, con su valor por defecto: `MAX_CHUNK_SIZE` (`1500`) y `SEMANTIC_SIMILARITY_THRESHOLD` (`0.65`).

Si se cambia `OLLAMA_MODEL` con los servicios ya creados, hay que volver a levantarlos para que todos usen el nuevo modelo:

```bash
docker compose up -d --build
```

### 3.2. Construir y levantar los contenedores

Ejecutar desde el directorio que contiene `docker-compose.yml`:

```bash
docker compose up -d --build
```

Este comando construye las imágenes necesarias y levanta los servicios definidos en Docker Compose.

La primera ejecución puede tardar más tiempo debido a la descarga de imágenes, dependencias y modelos.

### 3.3. Comprobar el estado de los servicios

Para consultar el estado de los contenedores:

```bash
docker compose ps
```

Para consultar los registros de todos los servicios:

```bash
docker compose logs -f
```

También es posible consultar los registros de un servicio concreto:

```bash
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f ollama
```

### 3.4. Acceder a la aplicación

Una vez iniciados los servicios, la aplicación estará disponible en:

- **Frontend:** http://localhost:3000
- **Backend:** http://localhost:8000
- **Documentación de la API:** http://localhost:8000/docs

## 4. Inicialización de los datos

Durante el arranque se debe completar la inicialización de los servicios necesarios para que la aplicación pueda realizar consultas.

Este proceso comprende:

1. Disponibilidad del servicio Ollama y del modelo de lenguaje seleccionado.
2. Inicialización del almacenamiento vectorial.
3. Ingesta de los documentos PDF.
4. Procesamiento OCR y extracción estructurada de las facturas con el LLM.
5. Indexación del contenido para permitir su consulta.

La inicialización debe realizarse de acuerdo con las dependencias y condiciones de arranque definidas en Docker Compose.

Para comprobar los registros de inicialización:

```bash
docker compose logs -f backend
```

Si la inicialización se realiza correctamente, el backend estará preparado para recibir consultas.

## 5. Ejecución de las pruebas de evaluación

El proyecto incluye un conjunto de pruebas automatizadas para evaluar el comportamiento del endpoint `/query`.

El conjunto de evaluación se encuentra en:

```text
backend/
└── scripts/
    ├── rag_evaluate.py
    ├── evaluation_cases.json
    └── evaluation_results.json
```

### 5.1. Ejecutar la evaluación

Con los contenedores levantados, ejecutar:

```bash
docker compose exec backend python scripts/rag_evaluate.py
```

El script realiza peticiones HTTP al endpoint `/query` y evalúa cada caso del conjunto de pruebas.

Para cada pregunta se comprueba:

- Si el sistema responde correctamente a nivel de disponibilidad.
- Si el comportamiento de rechazo coincide con el esperado.
- Si las respuestas afirmativas incluyen fuentes.
- La latencia de la consulta.

### 5.2. Añadir nuevos casos de evaluación

Los casos se definen en `backend/scripts/evaluation_cases.json`.

Ejemplo:

```json
[
  {
    "id": "technical_001",
    "question": "¿Cuáles son los requisitos de montaje del inversor HX-5000?",
    "expected_answer": "Se instala en pared vertical con cuatro tacos de expansión M8, dejando 300 mm libres por encima y por debajo y 200 mm a cada lateral. Pesa 21 kg y no debe exponerse a la radiación solar directa.",
    "expected_refusal": false
  },
  {
    "id": "out_of_scope_001",
    "question": "¿Cuál es la capital de Francia?",
    "expected_answer": "El sistema debe indicar que no dispone de información suficiente para responder.",
    "expected_refusal": true
  }
]
```

Los campos disponibles son:

| Campo | Descripción |
|---|---|
| `id` | Identificador único del caso. |
| `question` | Pregunta que se enviará al sistema. |
| `expected_answer` | Respuesta de referencia para la evaluación. |
| `expected_refusal` | Indica si el sistema debe rechazar la consulta. |

## 6. Monitorización de recursos

Para consultar el consumo de recursos de los contenedores:

```bash
docker stats
```

Para obtener una instantánea:

```bash
docker stats --no-stream
```

Estas mediciones permiten observar el consumo de CPU y RAM durante la ejecución.

Para consultar la información de la GPU NVIDIA, cuando esté disponible:

```bash
nvidia-smi
```

Se recomienda realizar las mediciones durante:

- La inicialización de los modelos.
- La ingesta de documentos.
- La ejecución de consultas.
- La extracción de datos de facturas.

Los resultados deben registrarse junto con las especificaciones del hardware utilizado.

## 7. Detener los servicios

Para detener y eliminar los contenedores y la red creada por Docker Compose:

```bash
docker compose down
```

Este comando conserva los volúmenes persistentes, por lo que no elimina la base de datos vectorial ni las cachés almacenadas en ellos.

Para volver a levantar el proyecto:

```bash
docker compose up -d
```

**Importante:** si se desea eliminar también los volúmenes y todos los datos persistentes:

```bash
docker compose down -v
```

Este último comando elimina los datos almacenados en los volúmenes y obliga a realizar nuevamente los procesos de inicialización e ingesta.

## 8. Consideraciones

- El procesamiento de documentos y la inferencia se realizan localmente.
- Los modelos y sus dependencias deben estar disponibles en el entorno antes de ejecutar el procesamiento.
- Los volúmenes Docker permiten conservar los datos entre reinicios.
- La evaluación puede ampliarse incorporando nuevos casos al dataset.
- La eliminación de volúmenes implica perder los datos persistidos y tener que repetir la ingesta.
- Los documentos y facturas incluidos son ficticios y se han generado únicamente con fines de demostración.

## 9. Solución de problemas

### `could not select device driver "nvidia" with capabilities: [[gpu]]`

Docker no tiene acceso a la GPU. Comprobar que `nvidia-smi` funciona en la máquina e instalar el NVIDIA Container Toolkit (en Ubuntu/Debian, incluido WSL2 con Docker Engine nativo):

```bash
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
  sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
  sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list
sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```

Para comprobarlo:

```bash
docker run --rm --gpus all ubuntu nvidia-smi
```

### `failed to bind host port 0.0.0.0:11434/tcp: address already in use`

Hay otra instancia de Ollama usando el puerto 11434, normalmente una instalación nativa en la máquina. Detenerla (y evitar que arranque sola) antes de levantar el proyecto:

```bash
sudo systemctl disable --now ollama
```

### `lookup ollama ... no such host` o servicios que quedan en estado `Created`

Suele deberse a contenedores de intentos fallidos anteriores. Recrearlos (los volúmenes y modelos descargados se conservan):

```bash
docker compose down
docker compose up -d --build
```
