import { useNavigate } from "react-router-dom";

export default function Landing() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen flex flex-col bg-white">
      <div className="max-w-6xl mx-auto w-full px-10 flex-1">
        <header className="flex justify-between items-center pt-2">
          <img
            src="/human.png"
            alt="AIESEC Man"
            className="w-16 h-16 object-contain"
          />
        </header>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-14 items-center pt-5">
          <div>
            <h1 className="font-display font-bold text-5xl leading-[1.05] tracking-tight mb-6 text-ink">
              The compendium's{" "}
              <span className="underline decoration-brand decoration-4 underline-offset-[6px]">
                too big
              </span>{" "}
              to read?
            </h1>

            <p className="text-lg leading-relaxed text-ink/70 max-w-md mb-9">
              Don't worry. Ask the AIESEC Man directly and get a straight answer
              pulled from the real policy, with the exact clause cited every
              time.
            </p>

            <div className="flex items-center gap-5">
              <button
                onClick={() => navigate("/chat")}
                className="font-semibold text-[15.5px] bg-brand text-white px-7 py-4 rounded-lg inline-flex items-center gap-2.5 hover:opacity-90 transition"
              >
                Ask a Question <span className="font-mono">&rarr;</span>
              </button>
              <span className="text-[13px] text-ink/50">
                Don't Hesitate. Just ask.
              </span>
            </div>
          </div>

          {/* signature visual — a small stack of your real subdocuments,
              with one clean, cited answer card sitting in front. Same
              idea as Resumo's diff visual: show the "before" clutter
              and the clean result it becomes. */}
          <div className="relative h-105 hidden md:block">
            <DocCard label="HR Policy" className="top-0 left-4 -rotate-6" />
            <DocCard
              label="GDPR Sub-Document"
              className="top-10 left-28 rotate-3"
            />
            <DocCard
              label="Code of Ethics"
              className="top-4 left-52 -rotate-2"
            />
            <AnswerCard className="bottom-2 left-8 rotate-1" />
          </div>
        </div>
      </div>

      <footer className="border-t border-line mt-16">
        <div className="max-w-6xl mx-auto px-10 py-6 flex justify-between items-center">
          <span className="text-[13px] text-ink/50">
            A project of Muhammad Usman
          </span>
          <span className="font-mono text-xs text-ink/40">v1.0</span>
        </div>
      </footer>
    </div>
  );
}

function DocCard({ label, className }: { label: string; className: string }) {
  return (
    <div
      className={`absolute w-48 bg-white border-[1.5px] border-line rounded-2xl p-4 shadow-[0_10px_30px_-12px_rgba(18,33,60,0.12)] ${className}`}
    >
      <div className="font-mono text-[10px] uppercase tracking-wider text-ink/45 mb-3">
        {label}
      </div>
      {["w-4/5", "w-full", "w-3/5"].map((w, i) => (
        <div key={i} className={`h-1.5 bg-line rounded ${w} mb-2`} />
      ))}
    </div>
  );
}

function AnswerCard({ className }: { className: string }) {
  return (
    <div
      className={`absolute w-64 bg-white border-[1.5px] border-brand/30 rounded-2xl p-5 shadow-[0_16px_40px_-14px_rgba(3,126,243,0.35)] ${className}`}
    >
      <div className="font-mono text-[10px] uppercase tracking-wider text-brand mb-3">
        Answer
      </div>
      <p className="text-[13px] leading-relaxed text-ink/80 mb-3">
        Probation is triggered by the Office of Membership Experience...
      </p>
      <span className="inline-block text-[11px] font-mono bg-brand/10 text-brand px-2.5 py-1 rounded-full">
        Clause 6.1.1.2
      </span>
    </div>
  );
}
