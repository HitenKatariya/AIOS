"use client";

import { useState, useRef, useEffect, KeyboardEvent } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { DashboardLayout } from "@/components/DashboardLayout";
import { MessageContent } from "@/components/MessageContent";

interface Message {
  role: "user" | "assistant";
  content: string;
  agent?: string;
  timestamp?: Date;
}

const AGENTS = [
  { id: "",          name: "General Chat",   icon: "◎", desc: "Default AI OS assistant",           color: "#818cf8" },
  { id: "research",  name: "Research Agent", icon: "◆", desc: "Deep research & analysis",           color: "#38bdf8" },
  { id: "career",    name: "Career Agent",   icon: "◷", desc: "Jobs, resume & interview prep",      color: "#22c55e" },
  { id: "coding",    name: "Coding Agent",   icon: "◈", desc: "Code generation & review",           color: "#f59e0b" },
  { id: "content",   name: "Content Agent",  icon: "◻", desc: "Writing, blogs & social posts",      color: "#c084fc" },
];

export default function WorkspacePage() {
  const { user, loading } = useAuth();
  const router = useRouter();
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [selectedAgent, setSelectedAgent] = useState(AGENTS[0]);
  const [showPicker, setShowPicker] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const pickerRef = useRef<HTMLDivElement>(null);

  useEffect(() => { if (!loading && !user) router.replace("/login"); }, [user, loading, router]);

  // Pick up agent pre-selected from Agents page
  useEffect(() => {
    const stored = typeof window !== "undefined" ? sessionStorage.getItem("selectedAgentId") : null;
    if (stored !== null) {
      const found = AGENTS.find(a => a.id === stored);
      if (found) setSelectedAgent(found);
      sessionStorage.removeItem("selectedAgentId");
    }
  }, []);

  // Close picker on outside click
  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (pickerRef.current && !pickerRef.current.contains(e.target as Node)) setShowPicker(false);
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, busy]);

  if (loading || !user) return null;

  const handleSend = async () => {
    const text = input.trim();
    if (!text || busy) return;
    setInput("");
    setMessages(m => [...m, { role: "user", content: text, agent: selectedAgent.name, timestamp: new Date() }]);
    setBusy(true);

    const token = localStorage.getItem("token");
    const endpoint = selectedAgent.id ? "/api/v1/agent" : "/api/v1/chat";

    try {
      const res = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify({
          message: text,
          ...(selectedAgent.id ? { agent_id: selectedAgent.id } : {}),
        }),
      });
      const data = await res.json();
      if (res.ok) {
        setMessages(m => [...m, { role: "assistant", content: data.response || "(no response)", agent: selectedAgent.name, timestamp: new Date() }]);
      } else {
        setMessages(m => [...m, { role: "assistant", content: `⚠️ ${data.detail || `Error ${res.status}`}`, agent: selectedAgent.name, timestamp: new Date() }]);
      }
    } catch {
      setMessages(m => [...m, { role: "assistant", content: "⚠️ Network error. Is the backend running?", agent: selectedAgent.name, timestamp: new Date() }]);
    } finally {
      setBusy(false);
      setTimeout(() => inputRef.current?.focus(), 100);
    }
  };

  const handleKey = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); handleSend(); }
  };

  const clearChat = () => setMessages([]);

  return (
    <DashboardLayout>
      <div className="flex flex-col h-screen">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-3 border-b flex-shrink-0"
          style={{ background: "rgba(7,7,17,0.9)", borderColor: "rgba(255,255,255,0.06)", backdropFilter: "blur(12px)" }}>
          <div className="flex items-center gap-3">
            <span className="text-[18px]" style={{ color: selectedAgent.color }}>{selectedAgent.icon}</span>
            <div>
              <div className="text-[14px] font-semibold text-text-primary">{selectedAgent.name}</div>
              <div className="text-[11px] text-text-muted">{selectedAgent.desc}</div>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {messages.length > 0 && (
              <button onClick={clearChat} className="px-3 py-1.5 text-[12px] rounded-[8px] text-text-muted hover:text-danger hover:bg-bg-hover transition-all">
                Clear
              </button>
            )}
            {/* Agent picker */}
            <div className="relative" ref={pickerRef}>
              <button onClick={() => setShowPicker(!showPicker)}
                className="flex items-center gap-2 px-3 py-1.5 rounded-[10px] text-[13px] transition-all"
                style={{ background: "rgba(99,102,241,0.1)", border: "1px solid rgba(99,102,241,0.3)", color: "#818cf8" }}>
                <span>{selectedAgent.icon}</span>
                <span>{selectedAgent.name}</span>
                <span className="text-[10px] opacity-60">▼</span>
              </button>
              {showPicker && (
                <div className="absolute right-0 top-full mt-2 w-64 rounded-[14px] py-2 z-50 animate-slide-up"
                  style={{ background: "#0d0d1a", border: "1px solid rgba(255,255,255,0.08)", boxShadow: "0 20px 60px rgba(0,0,0,0.6)" }}>
                  {AGENTS.map((a) => (
                    <button key={a.id} onClick={() => { setSelectedAgent(a); setShowPicker(false); }}
                      className="w-full text-left px-4 py-3 transition-all hover:bg-bg-hover flex items-center gap-3"
                      style={selectedAgent.id === a.id ? { background: "rgba(99,102,241,0.1)" } : {}}>
                      <span className="text-[18px]" style={{ color: a.color }}>{a.icon}</span>
                      <div>
                        <div className="text-[13px] font-medium text-text-primary">{a.name}</div>
                        <div className="text-[11px] text-text-muted">{a.desc}</div>
                      </div>
                      {selectedAgent.id === a.id && <span className="ml-auto text-[10px]" style={{ color: a.color }}>✓</span>}
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto px-6 py-6 space-y-6">
          {messages.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full text-center animate-fade-in">
              <div className="text-[64px] mb-4 animate-pulse-glow"
                style={{ filter: "drop-shadow(0 0 20px rgba(99,102,241,0.4))" }}>
                {selectedAgent.icon}
              </div>
              <h2 className="text-[20px] font-bold gradient-text mb-2">{selectedAgent.name}</h2>
              <p className="text-[14px] text-text-secondary max-w-md">{selectedAgent.desc}</p>
              <div className="mt-6 flex flex-wrap gap-2 justify-center max-w-lg">
                {["Who am I?", "What do you know about me?", "List AI/ML research papers with links", "Help me write a resume"].map(s => (
                  <button key={s} onClick={() => { setInput(s); inputRef.current?.focus(); }}
                    className="px-3 py-1.5 rounded-full text-[12px] transition-all hover:scale-105"
                    style={{ background: "rgba(99,102,241,0.1)", border: "1px solid rgba(99,102,241,0.3)", color: "#818cf8" }}>
                    {s}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            messages.map((m, i) => (
              <div key={i} className={`flex gap-3 animate-slide-up ${m.role === "user" ? "justify-end" : "justify-start"}`}>
                {m.role === "assistant" && (
                  <div className="w-8 h-8 rounded-[8px] flex items-center justify-center text-[16px] flex-shrink-0 mt-1"
                    style={{ background: "rgba(99,102,241,0.15)", border: "1px solid rgba(99,102,241,0.3)" }}>
                    {selectedAgent.icon}
                  </div>
                )}
                <div className={`max-w-[75%] space-y-1 ${m.role === "user" ? "items-end" : "items-start"} flex flex-col`}>
                  <div className={`rounded-[14px] px-4 py-3 text-[14px] leading-relaxed ${
                    m.role === "user"
                      ? "text-white"
                      : "text-text-primary"
                  }`}
                    style={m.role === "user"
                      ? { background: "linear-gradient(135deg,#6366f1,#818cf8)" }
                      : { background: "var(--color-bg-card)", border: "1px solid var(--color-border-default)" }
                    }>
                    {m.role === "user" ? m.content : <MessageContent content={m.content} />}
                  </div>
                  <div className="flex items-center gap-2 px-1">
                    <span className="text-[10px] text-text-muted">
                      {m.timestamp?.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
                    </span>
                    {m.role === "assistant" && (
                      <span className="text-[10px] px-1.5 py-0.5 rounded-full"
                        style={{ background: "rgba(99,102,241,0.1)", color: "#818cf8" }}>
                        {m.agent}
                      </span>
                    )}
                  </div>
                </div>
                {m.role === "user" && (
                  <div className="w-8 h-8 rounded-full flex items-center justify-center text-[13px] font-bold text-white flex-shrink-0 mt-1"
                    style={{ background: "linear-gradient(135deg,#6366f1,#c084fc)" }}>
                    {user.username[0].toUpperCase()}
                  </div>
                )}
              </div>
            ))
          )}
          {busy && (
            <div className="flex gap-3 justify-start animate-slide-up">
              <div className="w-8 h-8 rounded-[8px] flex items-center justify-center text-[16px] flex-shrink-0"
                style={{ background: "rgba(99,102,241,0.15)", border: "1px solid rgba(99,102,241,0.3)" }}>
                {selectedAgent.icon}
              </div>
              <div className="rounded-[14px] px-4 py-4" style={{ background: "var(--color-bg-card)", border: "1px solid var(--color-border-default)" }}>
                <div className="flex items-center gap-1.5">
                  <div className="typing-dot" />
                  <div className="typing-dot" />
                  <div className="typing-dot" />
                </div>
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        {/* Input area */}
        <div className="px-6 py-4 flex-shrink-0 border-t"
          style={{ background: "rgba(7,7,17,0.9)", borderColor: "rgba(255,255,255,0.06)", backdropFilter: "blur(12px)" }}>
          <div className="flex items-end gap-3 rounded-[14px] p-2"
            style={{ background: "var(--color-bg-card)", border: "1px solid rgba(99,102,241,0.25)", boxShadow: "0 0 20px rgba(99,102,241,0.05)" }}>
            <textarea
              ref={inputRef}
              rows={1}
              value={input}
              onChange={e => { setInput(e.target.value); e.target.style.height = "auto"; e.target.style.height = Math.min(e.target.scrollHeight, 120) + "px"; }}
              onKeyDown={handleKey}
              placeholder={`Message ${selectedAgent.name}... (Enter to send, Shift+Enter for new line)`}
              disabled={busy}
              className="flex-1 resize-none bg-transparent px-3 py-2 text-[14px] text-text-primary placeholder-text-muted outline-none"
              style={{ maxHeight: "120px", lineHeight: "1.5" }}
            />
            <button onClick={handleSend} disabled={busy || !input.trim()}
              className="px-4 py-2 rounded-[10px] text-[13px] font-semibold btn-accent flex items-center gap-2 flex-shrink-0">
              {busy ? (
                <span className="inline-block w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin-slow" />
              ) : (
                <>Send ↑</>
              )}
            </button>
          </div>
          <p className="text-[11px] text-text-muted mt-2 text-center">
            AI OS remembers your conversations and profile across sessions.
          </p>
        </div>
      </div>
    </DashboardLayout>
  );
}
