export type Source = {
  id: string;
  document: string;
  page?: number | null;
  section?: string | null;
  excerpt: string;
  relevance?: number | null;
};

export type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
  refused?: boolean;
};

export type QueryResponse = {
  answer?: string;
  response?: string;
  sources?: Source[];
  references?: Source[];
  refused?: boolean;
  is_refusal?: boolean;
};