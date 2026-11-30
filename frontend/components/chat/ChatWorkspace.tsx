"use client";

import { useState } from "react";
import type { ChatMessage } from "@/types/chat";
import { askAssistant } from "@/lib/api";

import ChatHeader from "./ChatHeader";
import ChatPanel from "./ChatPanel";

export default function ChatWorkspace() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSend(message: string) {
    if (!message.trim() || isLoading) return;

    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: message,
    };

    setMessages((previous) => [...previous, userMessage]);
    setIsLoading(true);
    setError(null);

    try {
      const response = await askAssistant(message);

      const assistantMessage: ChatMessage = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: response.answer,
        sources: response.sources,
        refused: response.refused,
      };

      setMessages((previous) => [...previous, assistantMessage]);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "No se ha podido conectar con el servidor."
      );
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <div className="flex h-dvh w-full overflow-hidden bg-white text-neutral-900">

      <main className="flex min-h-0 min-w-0 flex-1 flex-col overflow-hidden">
        <ChatHeader />

        <ChatPanel
          messages={messages}
          isLoading={isLoading}
          error={error}
          onSend={handleSend}
        />
      </main>
    </div>
  );
}