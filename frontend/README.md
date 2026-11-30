# DocuRAG — Chat UI

Interfaz de chatbot minimalista para consultar la documentación indexada por el backend RAG.
Stack: Next.js (App Router), React, TypeScript y Tailwind CSS.

## Ejecutar

```bash
npm install
cp .env.example .env.local
npm run dev
```

Abre http://localhost:3000.

## Conectar con el backend

La interfaz realiza `POST ${NEXT_PUBLIC_API_URL}/query` con:

```json
{ "question": "¿Qué distancia libre hay que dejar alrededor del inversor?" }
```

Contrato esperado:

```json
{
  "answer": "Respuesta basada en el contenido recuperado.",
  "sources": [
    {
      "id": "source-1",
      "document": "manual_tecnico.pdf",
      "page": 12,
      "section": "4.2 Configuración",
      "excerpt": "Fragmento literal recuperado del documento.",
      "relevance": 0.91
    }
  ],
  "refused": false
}
```

`relevance` es opcional. Si el backend devuelve `response` en lugar de `answer`, o `references` en lugar de `sources`, el adaptador contempla esos alias básicos. Ajusta `lib/api.ts` si tu API usa otro contrato.

## Componentes

- `ChatWorkspace`: estado de conversación y orquestación.
- `ChatHeader`: cabecera del workspace.
- `MessageList`: renderizado de mensajes, bienvenida y sugerencias.
- `ChatComposer`: entrada, envío con Enter y sugerencias.
- `SourceCard`: fuente desplegable con fragmento original.
- `lib/api.ts`: único punto de integración con FastAPI.

## Próximos pasos

1. Implementar la carga de documentos y su integración con el índice.
2. Conectar historial y biblioteca documental con endpoints reales.
3. Adaptar `Source` al esquema exacto devuelto por el backend.
4. Añadir estados de carga/error y tests de componentes.
