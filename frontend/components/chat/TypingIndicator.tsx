import MessageAvatar from "./MessageAvatar";

export default function TypingIndicator() {
  return (
    <div className="flex gap-4">
      <MessageAvatar role="assistant" />

      <div className="flex items-center gap-1 pt-3">
        <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-neutral-900 [animation-delay:-0.3s]" />
        <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-neutral-900 [animation-delay:-0.15s]" />
        <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-neutral-900" />
      </div>
    </div>
  );
}