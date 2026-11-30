
import json
import os

import httpx

from app.models.query import RetrievedChunk
from app.propmt.rag_prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE


class LLMService:

    def __init__(
        self,
        model: str = os.getenv("OLLAMA_MODEL", "qwen2.5:3b"),
        base_url: str = os.getenv(
            "OLLAMA_BASE_URL",
            "http://ollama:11434"
        ),
        timeout: float = 120.0,
    ):
        self._model = model
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    def generate_answer(
        self,
        question: str,
        chunks: list[RetrievedChunk],
    ) -> dict:

        # No evidence: do not invoke the LLM.
        if not chunks:
            return {
                "answer": (
                    "No dispongo de información suficiente en la "
                    "documentación para responder a esta pregunta."
                ),
                "source_ids": [],
                "refused": True,
            }

        # Generate short, temporary IDs to avoid UUID reproduction errors.
        source_map = {
            f"SOURCE_{i + 1}": chunk.chunk_id
            for i, chunk in enumerate(chunks)
        }

        # Build context using temporary source IDs.
        context = "\n\n".join(
            (
                f"[SOURCE_ID: SOURCE_{i + 1}]\n"
                f"Documento: {chunk.document_title or chunk.filename}\n"
                f"Archivo: {chunk.filename}\n"
                f"Página: {chunk.page}\n"
                f"Sección: {chunk.section or 'No identificada'}\n"
                f"Contenido:\n{chunk.content}"
            )
            for i, chunk in enumerate(chunks)
        )

        user_prompt = USER_PROMPT_TEMPLATE.format(
            question=question,
            context=context,
        )

        payload = {
            "model": self._model,
            "messages": [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0,
            },
        }

        try:
            response = httpx.post(
                f"{self._base_url}/api/chat",
                json=payload,
                timeout=self._timeout,
            )
            response.raise_for_status()

            content = response.json()["message"]["content"]
            result = json.loads(content)

        except (httpx.HTTPError, KeyError, ValueError) as error:
            raise RuntimeError(
                f"Error generating answer with Ollama: {error}"
            ) from error

        # Validate the generated response.
        if not isinstance(result, dict):
            raise RuntimeError("LLM returned an invalid JSON structure.")

        source_ids = result.get("source_ids", [])

        if not isinstance(source_ids, list):
            raise RuntimeError("Invalid source_ids returned by LLM.")

        # Map temporary IDs to real ChromaDB chunk IDs.
        # Unknown IDs are discarded.
        valid_source_ids = [
            source_map[source_id]
            for source_id in source_ids
            if isinstance(source_id, str)
            and source_id in source_map
        ]

        refused = result.get("refused") is True
        answer = result.get("answer")

        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError("LLM returned an empty answer.")

        # An answer without valid supporting sources must be rejected.
        if refused or not valid_source_ids:
            return {
                "answer": (
                    answer if refused else
                    "No dispongo de información suficiente en la "
                    "documentación para responder a esta pregunta."
                ),
                "source_ids": [],
                "refused": True,
            }

        return {
            "answer": answer.strip(),
            "source_ids": list(dict.fromkeys(valid_source_ids)),
            "refused": False,
        }
