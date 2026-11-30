import type { Source } from "@/types/chat";

interface Props {
  source: Source;
  index: number;
}

export default function SourceCard({ source, index }: Props) {
  return (
    <details className="group border border-neutral-200 bg-white">
      <summary className="flex cursor-pointer list-none items-center gap-4 p-4">
        <span className="font-mono text-xs text-neutral-400">
          {String(index + 1).padStart(2, "0")}
        </span>

        <div className="min-w-0 flex-1">
          <p className="truncate text-sm font-medium text-neutral-900">
            {source.document}
          </p>

          <p className="mt-1 truncate text-xs text-neutral-500">
            {[
              source.section,
              source.page ? `Página ${source.page}` : undefined,
            ]
              .filter(Boolean)
              .join(" · ") || "Referencia documental"}
          </p>
        </div>

        <span className="text-lg text-neutral-500 transition-transform group-open:rotate-180">
          ↓
        </span>
      </summary>

      <div className="border-t border-neutral-200 p-4">
        <p className="border-l-2 border-black bg-neutral-50 p-4 text-sm leading-7 text-neutral-700 whitespace-pre-wrap">
          {source.excerpt || "No se ha proporcionado un fragmento."}
        </p>
      </div>
    </details>
  );
}