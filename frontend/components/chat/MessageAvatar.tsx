interface Props {
  role: "user" | "assistant";
}

export default function MessageAvatar({ role }: Props) {
  const isAssistant = role === "assistant";

  return (
    <div
      className={`flex h-9 w-9 shrink-0 items-center justify-center border text-xs font-semibold ${
        isAssistant
          ? "border-black bg-black text-white"
          : "border-neutral-300 bg-white text-neutral-700"
      }`}
    >
      {isAssistant ? "D" : "U"}
    </div>
  );
}