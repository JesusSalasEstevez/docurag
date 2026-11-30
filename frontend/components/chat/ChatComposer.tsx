"use client";

import { useState } from "react";

interface Props {
  onSend: (message: string) => void;
  disabled?: boolean;
}

export default function ChatComposer({
  onSend,
  disabled = false,
}: Props) {
  const [value, setValue] = useState("");

  function handleSubmit() {
    const message = value.trim();

    if (!message || disabled) return;

    onSend(message);
    setValue("");
  }

  function handleKeyDown(
    event: React.KeyboardEvent<HTMLTextAreaElement>
  ) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      handleSubmit();
    }
  }

  return (
    <div className="shrink-0 border-t border-neutral-200 bg-white px-5 py-5 md:px-10">
      <div className="mx-auto max-w-[850px]">
        <div className="flex min-h-[64px] items-center gap-3 border border-neutral-300 bg-white px-4 transition focus-within:border-black">
          <textarea
            value={value}
            onChange={(event) => setValue(event.target.value)}
            onKeyDown={handleKeyDown}
            disabled={disabled}
            rows={1}
            placeholder="Ask something about your documentation..."
            className="max-h-32 min-h-8 flex-1 resize-none bg-transparent py-2 text-sm leading-6 text-neutral-900 outline-none placeholder:text-neutral-400 disabled:cursor-not-allowed"
          />

          <button
            type="button"
            onClick={handleSubmit}
            disabled={disabled || !value.trim()}
            aria-label="Send message"
            className="flex h-10 w-10 shrink-0 items-center justify-center bg-black text-xl text-white transition hover:bg-neutral-700 disabled:cursor-not-allowed disabled:bg-neutral-200 disabled:text-neutral-400"
          >
            ↑
          </button>
        </div>

        <div className="mt-3 flex justify-between font-mono text-[9px] uppercase tracking-wider text-neutral-400">
          <span>Mayús + Enter para insertar una nueva línea</span>
          <span>IA basada en documentos</span>
        </div>
      </div>
    </div>
  );
}