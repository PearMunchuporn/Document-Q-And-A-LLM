export type UploadResponse = { document_id: string; page_count: number };
export type Source = { page: number; text: string };
export type AskRequest = { document_id: string; question: string; top_k: number };
export type StreamEvent =
  | { type: "sources"; sources: Source[] }
  | { type: "token"; text: string }
  | { type: "error"; message: string };