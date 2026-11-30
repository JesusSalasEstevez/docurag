import type { QueryResponse, Source } from "@/types/chat";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export async function askAssistant(message: string): Promise<{
  answer: string;
  sources: Source[];
  refused: boolean;
}> {
  const response = await fetch(`${API_URL}/query`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ question: message}),
  });

  if (!response.ok) {
    throw new Error(`Error del servidor: ${response.status}`);
  }

  const data: QueryResponse = await response.json();

  return {
    answer:
      data.answer ??
      data.response ??
      "No se ha recibido una respuesta del asistente.",

    sources: data.sources ?? data.references ?? [],

    refused: data.refused ?? data.is_refusal ?? false,
  };
}