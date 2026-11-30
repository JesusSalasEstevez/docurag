import type { ChatMessage as ChatMessageType } from "@/types/chat";
import MessageAvatar from "./MessageAvatar";
import SourcesList from "./SourcesList";

interface Props {
  message: ChatMessageType;
}

export default function ChatMessage({ message }: Props) {
  const isAssistant = message.role === "assistant";

  return (
    <article className="flex gap-4">
      <MessageAvatar role={message.role} />

      <div className="min-w-0 flex-1">
        <div className="flex min-h-9 items-center gap-3">
          <span className="text-sm font-semibold text-neutral-900">
            {isAssistant ? "DocuRAG Assistant" : "You"}
          </span>

          {isAssistant && (
            <span className="font-mono text-[9px] uppercase tracking-wider text-neutral-400">
              Respuesta de IA
            </span>
          )}
        </div>

        <div className="mt-3 whitespace-pre-wrap text-[15px] leading-8 text-neutral-700">
          {message.content}
        </div>

        {message.refused && (
          <div className="mt-5 border-l-2 border-neutral-400 bg-neutral-50 p-4 text-sm leading-6 text-neutral-600">
            Esta pregunta está fuera del alcance de estos documentos.
          </div>
        )}

        {isAssistant && (
          <SourcesList sources={message.sources ?? []} />
        )}
      </div>
    </article>
  );
}