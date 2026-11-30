"use client";

import type { ChatMessage } from "@/types/chat";
import MessageList from "./MessageList";
import WelcomePanel from "./WelcomePanel";
import ChatComposer from "./ChatComposer";

interface Props {
  messages: ChatMessage[];
  isLoading: boolean;
  error: string | null;
  onSend: (message: string) => void;
}

export default function ChatPanel({
  messages,
  isLoading,
  error,
  onSend,
}: Props) {
  const hasMessages = messages.length > 0;

  return (
    <section className="flex min-h-0 flex-1 flex-col overflow-hidden">
      {!hasMessages ? (
        <WelcomePanel onSelectSuggestion={onSend} />
      ) : (
        <MessageList messages={messages} isLoading={isLoading} />
      )}

      {error && (
        <div className="shrink-0 border-t border-neutral-200 bg-neutral-50 px-5 py-3 text-sm text-neutral-700 md:px-10">
          {error}
        </div>
      )}

      <ChatComposer onSend={onSend} disabled={isLoading} />
    </section>
  );
}