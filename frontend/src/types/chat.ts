export interface SourceChunk {
  document_name: string;
  chunk_text: string;
  score: number;
}

export interface ChatResponse {
  session_id: string;
  reply: string;
  sources: SourceChunk[];
  is_handoff: boolean;
}

export type ChatRole = "user" | "assistant";

// This is the frontend's own local message shape, used to build up the
// on-screen conversation as responses come in. It's intentionally
// richer than the backend's ChatMessage schema (which has no sources
// field), because we're not persisting or re-fetching history, we just
// need enough on the frontend to render each turn correctly.
export interface DisplayMessage {
  id: string;
  role: ChatRole;
  content: string;
  sources: SourceChunk[];
  isHandoff: boolean;
}
