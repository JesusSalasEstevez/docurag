export default function ChatHeader() {
  return (
    <header className="flex h-[72px] shrink-0 items-center justify-between border-b border-neutral-200 bg-white px-5 md:px-10">
      <div>
        <p className="font-mono text-[10px] uppercase tracking-[0.15em] text-neutral-400">
          DOCURAG / BASE DE CONOCIMIENTO
        </p>

        <h1 className="mt-1 text-sm font-semibold text-neutral-900">
          Asistente técnico
        </h1>
        </div>

        <div className="flex items-center gap-2">
          <span className="h-2 w-2 rounded-full bg-neutral-900" />

          <span className="font-mono text-[10px] uppercase tracking-wider text-neutral-500">
            Búsqueda documental
          </span>
      </div>
    </header>
  );
}