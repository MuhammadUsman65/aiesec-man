import type { ChatResponse } from "../types/chat";

const API_BASE_URL: string =
  (import.meta.env.VITE_API_BASE_URL as string | undefined) ??
  "http://127.0.0.1:8000";

export async function sendChatMessage(
  message: string,
  sessionId: string | null,
): Promise<ChatResponse> {
  // Only include session_id in the request body when we actually have
  // one. Sending session_id: null would work too (FastAPI's Optional
  // field accepts it), but omitting the key entirely is cleaner and
  // matches how you'd naturally read the request on the network tab.
  const body =
    sessionId === null ? { message } : { message, session_id: sessionId };

  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  if (!response.ok) {
    throw new Error(`Chat request failed with status ${response.status}`);
  }

  return (await response.json()) as ChatResponse;
}
