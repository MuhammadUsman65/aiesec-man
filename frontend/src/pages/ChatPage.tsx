import { useState, useRef, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { sendChatMessage } from "../api/client";
import type { DisplayMessage, ChatRole, SourceChunk } from "../types/chat";
import MessageBubble from "../components/messageBubble";
import ChatInput from "../components/ChatInput";

function createMessage(
  role: ChatRole,
  content: string,
  sources: SourceChunk[],
  isHandoff: boolean,
): DisplayMessage {
  return { id: crypto.randomUUID(), role, content, sources, isHandoff };
}

export default function ChatPage() {
  const navigate = useNavigate();
  const [messages, setMessages] = useState<DisplayMessage[]>([]);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  async function handleSend(content: string) {
    setError(null);
    setMessages((prev) => [...prev, createMessage("user", content, [], false)]);
    setIsLoading(true);

    try {
      const response = await sendChatMessage(content, sessionId);
      setSessionId(response.session_id);
      setMessages((prev) => [
        ...prev,
        createMessage(
          "assistant",
          response.reply,
          response.sources,
          response.is_handoff,
        ),
      ]);
    } catch {
      setError("Something went wrong reaching the server. Please try again.");
    } finally {
      setIsLoading(false);
    }
  }

  function handleNewChat() {
    setMessages([]);
    setSessionId(null);
    setError(null);
  }

  return (
    <div className="min-h-screen flex flex-col bg-white">
      <header className="border-b border-line px-6 py-4 flex items-center justify-between">
        <button
          onClick={() => navigate("/")}
          className="font-display font-bold text-lg text-ink"
        >
          <img
            src="/human.png"
            alt="AIESEC Man"
            className="w-16 h-16 object-contain"
          />
        </button>
        <button
          onClick={handleNewChat}
          className="text-[13px] font-semibold text-brand border border-brand/30 px-4 py-2 rounded-lg hover:bg-brand/5 transition"
        >
          New Chat
        </button>
      </header>

      <div className="flex-1 overflow-y-auto px-6 py-6 max-w-3xl mx-auto w-full">
        {messages.length === 0 && (
          <p className="text-ink/50 text-[15px] text-center mt-16">
            Ask anything about the AIESEC Pakistan compendium.
          </p>
        )}

        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}

        {isLoading && (
          <div className="flex justify-start mb-4">
            <div className="bg-white border border-line rounded-2xl px-5 py-3.5">
              <span className="text-ink/40 text-[15px]">Thinking...</span>
            </div>
          </div>
        )}

        {error && (
          <p className="text-red-500 text-[13px] text-center mt-2">{error}</p>
        )}

        <div ref={bottomRef} />
      </div>

      <div className="max-w-3xl mx-auto w-full">
        <ChatInput onSend={handleSend} disabled={isLoading} />
      </div>
    </div>
  );
}
