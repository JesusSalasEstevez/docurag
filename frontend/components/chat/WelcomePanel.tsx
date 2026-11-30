interface Props {
  onSelectSuggestion: (value: string) => void;
}


export default function WelcomePanel({ onSelectSuggestion }: Props) {
  return (
    <div className="flex flex-1 items-center overflow-y-auto">
      <div className="mx-auto w-full max-w-[850px] px-5 py-12 md:px-10">
        <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-neutral-500">
        <span className="mr-2 inline-block h-2 w-2 bg-black" />
        Asistente de conocimiento
        </p>

        <div className="mt-12">
          <p className="text-5xl font-bold tracking-[-0.06em] text-black md:text-7xl">
            DocuRAG<span className="text-neutral-400">.</span>
          </p>

          <h2 className="mt-7 max-w-2xl text-3xl font-normal leading-tight tracking-tight text-neutral-900 md:text-5xl">
            Tu documentación,
            <span className="text-neutral-400"> al alcance de tu mano.</span>
          </h2>

          <p className="mt-6 max-w-xl text-base leading-8 text-neutral-500">
            Haz preguntas sobre tu documentación y obtén respuestas
            fundamentadas con referencias precisas a sus fuentes originales.
          </p>
        </div>

        <p className="mt-8 font-mono text-[10px] uppercase tracking-wider text-neutral-400">
          Respuestas basadas exclusivamente en la documentación disponible
        </p>
      </div>
    </div>
  );
}