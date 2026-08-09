import ReactMarkdown, { type Components } from "react-markdown";
import type { DisplayMessage } from "../types/chat";

// Custom renderers so the bot's markdown (bold text, bullet lists) gets
// styled with our own Tailwind classes instead of unstyled browser
// defaults. Keeps us from needing the @tailwindcss/typography plugin
// just for a few basic elements.
const markdownComponents: Components = {
  p: ({ children }) => <p className="mb-2 last:mb-0">{children}</p>,
  strong: ({ children }) => <strong className="font-semibold">{children}</strong>,
  ul: ({ children }) => <ul className="list-disc pl-5 mb-2 space-y-1">{children}</ul>,
  ol: ({ children }) => <ol className="list-decimal pl-5 mb-2 space-y-1">{children}</ol>,
  li: ({ children }) => <li>{children}</li>,
};

interface MessageBubbleProps {
  message: DisplayMessage;
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"} mb-4`}>
      <div
        className={`max-w-[75%] rounded-2xl px-5 py-3.5 ${
          isUser
            ? "bg-brand text-white"
            : message.isHandoff
              ? "bg-amber-50 border border-amber-200 text-ink"
              : "bg-white border border-line text-ink"
        }`}
      >
        {isUser ? (
          <p className="text-[15px] leading-relaxed whitespace-pre-wrap">{message.content}</p>
        ) : (
          <div className="text-[15px] leading-relaxed">
            <ReactMarkdown components={markdownComponents}>{message.content}</ReactMarkdown>
          </div>
        )}

        {!isUser && message.sources.length > 0 && (
          <div className="mt-3 pt-3 border-t border-line/70 flex flex-wrap gap-1.5">
            {message.sources.map((source) => (
              <span
                key={`${source.document_name}-${source.score}`}
                title={source.chunk_text}
                className="text-[11px] font-mono bg-brand/10 text-brand px-2 py-1 rounded-full cursor-help"
              >
                {source.document_name}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}