import { useEffect, useRef, useState } from "react";
import useChat from "../hooks/useChat";

const AGENT_COLORS = {
  BillingAgent: "bg-amber-100 text-amber-800",
  TechnicalAgent: "bg-sky-100 text-sky-800",
  ProductAgent: "bg-violet-100 text-violet-800",
  ComplaintAgent: "bg-rose-100 text-rose-800",
  FAQAgent: "bg-emerald-100 text-emerald-800",
};

function AgentBadges({ agents }) {
  if (!agents || agents.length === 0) return null;
  return (
    <div className="flex flex-wrap gap-1.5 mt-2">
      {agents.map((a) => (
        <span
          key={a.agent}
          className={`text-xs font-medium px-2 py-0.5 rounded-full ${AGENT_COLORS[a.agent] || "bg-slate-100 text-slate-700"}`}
        >
          {a.agent.replace("Agent", "")} · {(a.confidence * 100).toFixed(0)}%
        </span>
      ))}
    </div>
  );
}

function TypingIndicator() {
  return (
    <div className="flex items-center gap-1 px-4 py-3">
      <span className="w-2 h-2 rounded-full bg-slate-400 animate-bounce [animation-delay:-0.3s]" />
      <span className="w-2 h-2 rounded-full bg-slate-400 animate-bounce [animation-delay:-0.15s]" />
      <span className="w-2 h-2 rounded-full bg-slate-400 animate-bounce" />
    </div>
  );
}

export default function ChatWindow({ sessionId }) {
  const { messages, isTyping, send } = useChat(sessionId);
  const [draft, setDraft] = useState("");
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isTyping]);

  const handleSubmit = (e) => {
    e.preventDefault();
    send(draft);
    setDraft("");
  };

  return (
    <div className="flex flex-col h-[600px] w-full max-w-2xl mx-auto bg-white rounded-2xl shadow-xl border border-slate-200 overflow-hidden">
      <header className="bg-slate-900 text-white px-5 py-4">
        <h1 className="font-semibold text-lg">TechMart Support Assistant</h1>
        <p className="text-slate-300 text-xs">Multi-agent AI · Billing · Technical · Product · Complaints · FAQ</p>
      </header>

      <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4 bg-slate-50">
        {messages.length === 0 && (
          <p className="text-sm text-slate-400 text-center mt-10">
            Ask about billing, technical issues, products, or file a complaint — I'll route it to the right specialist.
          </p>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
            <div
              className={`max-w-[80%] rounded-2xl px-4 py-2.5 text-sm whitespace-pre-wrap ${
                m.role === "user" ? "bg-slate-900 text-white rounded-br-sm" : "bg-white border border-slate-200 rounded-bl-sm"
              }`}
            >
              {m.text}
              {m.role === "assistant" && <AgentBadges agents={m.agents} />}
              {m.escalated && (
                <p className="text-xs text-rose-600 font-medium mt-2">⚠ Escalated to a human agent</p>
              )}
            </div>
          </div>
        ))}
        {isTyping && <TypingIndicator />}
        <div ref={bottomRef} />
      </div>

      <form onSubmit={handleSubmit} className="flex items-center gap-2 p-3 border-t border-slate-200 bg-white">
        <input
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          placeholder="Type your message..."
          className="flex-1 rounded-full border border-slate-300 px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-slate-900"
        />
        <button
          type="submit"
          className="bg-slate-900 text-white rounded-full px-5 py-2 text-sm font-medium hover:bg-slate-700 transition"
        >
          Send
        </button>
      </form>
    </div>
  );
}
