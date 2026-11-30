import type { Source } from "@/types/chat";
import SourceCard from "./SourceCard";

interface Props {
  sources: Source[];
}

export default function SourcesList({ sources }: Props) {
  if (!sources || sources.length === 0) return null;

  return (
    <section className="mt-7">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="font-mono text-[10px] uppercase tracking-wider text-neutral-500">
          Fuentes recuperadas
        </h3>

        <span className="font-mono text-[10px] text-neutral-400">
          {sources.length} {sources.length === 1 ? "SOURCE" : "SOURCES"}
        </span>
      </div>

      <div className="space-y-2">
        {sources.map((source, index) => (
          <SourceCard
            key={`${source.document}-${source.page ?? index}-${index}`}
            source={source}
            index={index}
          />
        ))}
      </div>
    </section>
  );
}