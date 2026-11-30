
"""
Evaluación del endpoint RAG /query.

Ejemplo:
    python scripts/ra_evaluate.py

    python scripts/ra_evaluate.py \
        --url http://localhost:8000/query \
        --dataset scripts/evaluation_cases.json \
        --output scripts/evaluation_results.json

El dataset debe contener una lista de casos con:
- id
- question
- expected_answer
- expected_refusal
"""

import argparse
import json
import os
import re
import sys
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


DEFAULT_DATASET = Path(__file__).parent / "evaluation_cases.json"

REFUSAL_PHRASES = [
    "no se ha encontrado en los documentos",
    "no se encuentra en los documentos",
    "no dispongo de esa informacion",
    "no hay informacion suficiente",
    "no puedo responder",
    "no consta en los documentos",
    "no aparece en los documentos",
]


def normalize_text(text: str) -> str:
    """Normaliza texto para comparar sin distinguir mayúsculas ni acentos."""
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(
        char for char in text
        if unicodedata.category(char) != "Mn"
    )
    return re.sub(r"\s+", " ", text).strip()


def is_refusal(answer: str, refused_flag: bool) -> bool:
    """Detecta rechazos mediante el flag del backend o frases conocidas."""
    if refused_flag:
        return True

    normalized_answer = normalize_text(answer)

    return any(
        normalize_text(phrase) in normalized_answer
        for phrase in REFUSAL_PHRASES
    )


def call_query_endpoint(url: str, question: str, timeout: int = 180) -> dict:
    """Realiza una petición POST al endpoint /query."""

    payload = json.dumps({
        "question": question
    }).encode("utf-8")

    request = Request(
        url=url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )

    start_time = time.perf_counter()

    try:
        with urlopen(request, timeout=timeout) as response:
            response_body = response.read().decode("utf-8")
            elapsed_time = time.perf_counter() - start_time

            return {
                "success": True,
                "status_code": response.status,
                "latency_seconds": round(elapsed_time, 4),
                "data": json.loads(response_body),
            }

    except HTTPError as error:
        elapsed_time = time.perf_counter() - start_time

        return {
            "success": False,
            "status_code": error.code,
            "latency_seconds": round(elapsed_time, 4),
            "error": error.read().decode("utf-8", errors="replace"),
        }

    except (URLError, TimeoutError, json.JSONDecodeError) as error:
        elapsed_time = time.perf_counter() - start_time

        return {
            "success": False,
            "status_code": None,
            "latency_seconds": round(elapsed_time, 4),
            "error": str(error),
        }


def evaluate_case(case: dict, url: str, timeout: int) -> dict:
    """Ejecuta y evalúa un caso individual."""

    response = call_query_endpoint(
        url=url,
        question=case["question"],
        timeout=timeout,
    )

    result = {
        "id": case["id"],
        "question": case["question"],
        "expected_answer": case["expected_answer"],
        "expected_refusal": case.get("expected_refusal", False),
        "success": response["success"],
        "latency_seconds": response["latency_seconds"],
        "passed": False,
    }

    if not response["success"]:
        result["error"] = response.get("error")
        result["actual_answer"] = None
        result["sources"] = []
        result["refusal_correct"] = False
        return result

    data = response["data"]

    actual_answer = data.get("answer", "")
    actual_sources = data.get("sources", [])
    refused_flag = data.get("refused", False)

    actual_refusal = is_refusal(
        answer=actual_answer,
        refused_flag=refused_flag,
    )

    expected_refusal = case.get("expected_refusal", False)

    # Comprueba que el comportamiento de rechazo sea el esperado.
    refusal_correct = actual_refusal == expected_refusal

    # Las respuestas afirmativas deben incluir fuentes.
    sources_correct = (
        expected_refusal or len(actual_sources) > 0
    )

    passed = (
        refusal_correct
        and sources_correct
    )

    result.update({
        "actual_answer": actual_answer,
        "actual_refusal": actual_refusal,
        "refusal_correct": refusal_correct,
        "sources_count": len(actual_sources),
        "sources": actual_sources,
        "sources_correct": sources_correct,
        "passed": passed,
    })

    return result


def print_results(results: list[dict]) -> None:
    """Muestra un resumen legible de la evaluación."""

    print("\n" + "=" * 90)
    print("RAG EVALUATION")
    print("=" * 90)

    for result in results:
        status = "PASS" if result["passed"] else "FAIL"

        print(f"\n[{status}] {result['id']}")
        print(f"Pregunta: {result['question']}")

        print(
            f"Latencia: {result['latency_seconds']:.2f}s"
        )

        if result.get("error"):
            print(f"Error: {result['error']}")
            continue

        print(f"Respuesta esperada: {result['expected_answer']}")
        print(f"Respuesta obtenida: {result['actual_answer']}")
        print(f"Rechazo esperado: {result['expected_refusal']}")
        print(f"Rechazo detectado: {result['actual_refusal']}")
        print(f"Fuentes recuperadas: {result['sources_count']}")

    total = len(results)
    passed = sum(result["passed"] for result in results)
    failed = total - passed

    latencies = [
        result["latency_seconds"]
        for result in results
        if result["success"]
    ]

    average_latency = (
        sum(latencies) / len(latencies)
        if latencies else 0
    )

    print("\n" + "=" * 90)
    print("SUMMARY")
    print("=" * 90)

    print(f"Total de preguntas: {total}")
    print(f"Correctas: {passed}")
    print(f"Incorrectas: {failed}")
    print(
        f"Accuracy del conjunto: "
        f"{(passed / total * 100):.2f}%"
        if total else "Accuracy: N/A"
    )
    print(f"Latencia media: {average_latency:.2f}s")
    print("=" * 90)


def main():
    parser = argparse.ArgumentParser(
        description="Evaluación del sistema RAG mediante el endpoint /query."
    )

    parser.add_argument(
        "--url",
        default=os.getenv(
            "QUERY_API_URL",
            "http://localhost:8000/query",
        ),
        help="URL completa del endpoint /query.",
    )

    parser.add_argument(
        "--dataset",
        type=Path,
        default=DEFAULT_DATASET,
        help="Ruta del dataset de evaluación JSON.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Ruta opcional para guardar los resultados JSON.",
    )

    parser.add_argument(
        "--timeout",
        type=int,
        default=180,
        help="Timeout de cada petición en segundos.",
    )

    args = parser.parse_args()

    if not args.dataset.exists():
        print(f"No se encuentra el dataset: {args.dataset}")
        sys.exit(1)

    with args.dataset.open("r", encoding="utf-8") as file:
        cases = json.load(file)

    if not isinstance(cases, list) or not cases:
        print("El dataset debe contener una lista no vacía de casos.")
        sys.exit(1)

    print(f"Endpoint: {args.url}")
    print(f"Casos de evaluación: {len(cases)}")

    results = []

    for index, case in enumerate(cases, start=1):
        print(
            f"\nEjecutando caso {index}/{len(cases)}: "
            f"{case.get('id', 'unknown')}"
        )

        try:
            result = evaluate_case(
                case=case,
                url=args.url,
                timeout=args.timeout,
            )
        except (KeyError, TypeError) as error:
            result = {
                "id": case.get("id", f"case_{index}"),
                "question": case.get("question", ""),
                "success": False,
                "passed": False,
                "latency_seconds": 0,
                "error": f"Dataset inválido: {error}",
            }

        results.append(result)

    print_results(results)

    if args.output:
        args.output.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        output_data = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "endpoint": args.url,
            "total_cases": len(results),
            "passed": sum(r["passed"] for r in results),
            "failed": sum(not r["passed"] for r in results),
            "results": results,
        }

        with args.output.open("w", encoding="utf-8") as file:
            json.dump(
                output_data,
                file,
                ensure_ascii=False,
                indent=2,
            )

        print(f"\nResultados guardados en: {args.output}")

    if any(not result["passed"] for result in results):
        sys.exit(1)


if __name__ == "__main__":
    main()
