"use client";

import { useEffect, useState, FormEvent } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { DashboardLayout } from "@/components/DashboardLayout";
import { api } from "@/lib/api";

interface Profile {
  name?: string; username?: string; email?: string; location?: string;
  occupation?: string; skills?: string[]; goals?: string[]; projects?: string[];
  education?: string[]; facts?: string[];
}

const TABS = ["Profile", "History", "Facts"] as const;
type Tab = typeof TABS[number];

export default function MemoryPage() {
  const { user, loading } = useAuth();
  const router = useRouter();
  const [tab, setTab] = useState<Tab>("Profile");
  const [profile, setProfile] = useState<Profile>({});
  const [history, setHistory] = useState<any[]>([]);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [clearing, setClearing] = useState(false);

  // Edit form state
  const [form, setForm] = useState({ name: "", location: "", occupation: "", skills: "", goals: "", education: "" });

  useEffect(() => { if (!loading && !user) router.replace("/login"); }, [user, loading, router]);

  useEffect(() => {
    if (!user) return;
    api.get("/memory/profile").then(d => {
      const p = d.profile || {};
      setProfile(p);
      setForm({
        name: p.name || "",
        location: p.location || "",
        occupation: p.occupation || "",
        skills: (p.skills || []).join(", "),
        goals: (p.goals || []).join("\n"),
        education: (p.education || []).join(", "),
      });
    }).catch(() => {});
    api.get("/memory/history").then(d => setHistory(d.history || [])).catch(() => {});
  }, [user]);

  if (loading || !user) return null;

  const handleSave = async (e: FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      const updates: any = {};
      if (form.name) updates.name = form.name;
      if (form.location) updates.location = form.location;
      if (form.occupation) updates.occupation = form.occupation;
      if (form.skills) updates.skills = form.skills.split(",").map((s: string) => s.trim()).filter(Boolean);
      if (form.goals) updates.goals = form.goals.split("\n").map((s: string) => s.trim()).filter(Boolean);
      if (form.education) updates.education = form.education.split(",").map((s: string) => s.trim()).filter(Boolean);
      const data = await api.patch("/memory/profile", updates);
      setProfile(data.profile);
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
    } finally { setSaving(false); }
  };


  const handleClearHistory = async () => {
    setClearing(true);
    try {
      await fetch("/api/v1/memory/history", {
        method: "DELETE",
        headers: { Authorization: `Bearer ${localStorage.getItem("token")}` }
      });
      setHistory([]);
    } finally { setClearing(false); }
  };

  const inputCls = "w-full rounded-[10px] px-3 py-2 text-[13px] text-text-primary outline-none focus:ring-1 transition-all"
    + " bg-bg-input placeholder-text-muted";
  const inputStyle = { border: "1px solid var(--color-border-default)", focusBorderColor: "var(--color-accent)" };

  return (
    <DashboardLayout>
      <div className="p-8 space-y-8 animate-fade-in">
        <div>
          <h1 className="text-[28px] font-bold gradient-text-subtle">Memory Center</h1>
          <p className="text-[14px] text-text-secondary mt-1">Your AI's second brain — everything it knows about you</p>
        </div>

        {/* Stats row */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          {[
            { label: "Messages", value: history.length, color: "#818cf8" },
            { label: "Skills", value: profile.skills?.length || 0, color: "#22c55e" },
            { label: "Goals", value: profile.goals?.length || 0, color: "#fbbf24" },
            { label: "Facts", value: profile.facts?.length || 0, color: "#c084fc" },
          ].map(s => (
            <div key={s.label} className="stat-card p-5">
              <div className="text-[28px] font-bold mb-1" style={{ color: s.color }}>{s.value}</div>
              <div className="text-[12px] text-text-muted">{s.label}</div>
            </div>
          ))}
        </div>

        {/* Tabs */}
        <div className="flex gap-1 p-1 rounded-[12px]" style={{ background: "var(--color-bg-card)", width: "fit-content" }}>
          {TABS.map(t => (
            <button key={t} onClick={() => setTab(t)}
              className="px-4 py-2 rounded-[10px] text-[13px] font-medium transition-all"
              style={tab === t
                ? { background: "linear-gradient(135deg,#6366f1,#818cf8)", color: "white" }
                : { color: "var(--color-text-secondary)" }}>
              {t}
            </button>
          ))}
        </div>

        {/* Profile Tab */}
        {tab === "Profile" && (
          <form onSubmit={handleSave} className="rounded-[16px] p-6 space-y-5"
            style={{ background: "var(--color-bg-card)", border: "1px solid var(--color-border-default)" }}>
            <h2 className="text-[16px] font-semibold text-text-primary">Your Profile</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {[
                { label: "Full Name", key: "name", placeholder: "e.g. Hiten Shah" },
                { label: "Location", key: "location", placeholder: "e.g. Surat, India" },
                { label: "Role / Occupation", key: "occupation", placeholder: "e.g. AIML Student" },
                { label: "Education (comma-separated)", key: "education", placeholder: "e.g. B.Tech Computer Science" },
                { label: "Skills (comma-separated)", key: "skills", placeholder: "e.g. Python, React, ML" },
              ].map(f => (
                <div key={f.key} className={f.key === "skills" ? "sm:col-span-2" : ""}>
                  <label className="block text-[12px] text-text-muted mb-1.5 uppercase tracking-wider">{f.label}</label>
                  <input type="text" value={(form as any)[f.key]} placeholder={f.placeholder}
                    onChange={e => setForm(p => ({ ...p, [f.key]: e.target.value }))}
                    className={inputCls}
                    style={{ border: "1px solid var(--color-border-default)" }}
                    onFocus={e => { e.target.style.borderColor = "rgba(99,102,241,0.6)"; e.target.style.boxShadow = "0 0 12px rgba(99,102,241,0.15)"; }}
                    onBlur={e => { e.target.style.borderColor = "var(--color-border-default)"; e.target.style.boxShadow = "none"; }}
                  />
                </div>
              ))}
              <div className="sm:col-span-2">
                <label className="block text-[12px] text-text-muted mb-1.5 uppercase tracking-wider">Goals (one per line)</label>
                <textarea rows={3} value={form.goals} placeholder={"e.g. Find ML internship\nLearn LangChain\nBuild AI portfolio"}
                  onChange={e => setForm(p => ({ ...p, goals: e.target.value }))}
                  className={inputCls + " resize-none"}
                  style={{ border: "1px solid var(--color-border-default)" }}
                  onFocus={e => { e.target.style.borderColor = "rgba(99,102,241,0.6)"; e.target.style.boxShadow = "0 0 12px rgba(99,102,241,0.15)"; }}
                  onBlur={e => { e.target.style.borderColor = "var(--color-border-default)"; e.target.style.boxShadow = "none"; }}
                />
              </div>
            </div>
            <div className="flex items-center gap-3">
              <button type="submit" disabled={saving} className="px-5 py-2 rounded-[10px] text-[13px] font-semibold btn-accent">
                {saving ? "Saving..." : saved ? "✓ Saved!" : "Save Profile"}
              </button>
              <p className="text-[12px] text-text-muted">AI OS will use this in every conversation.</p>
            </div>
          </form>
        )}

        {/* History Tab */}
        {tab === "History" && (
          <div className="rounded-[16px] p-6 space-y-4"
            style={{ background: "var(--color-bg-card)", border: "1px solid var(--color-border-default)" }}>
            <div className="flex items-center justify-between">
              <h2 className="text-[16px] font-semibold text-text-primary">Conversation History ({history.length} messages)</h2>
              {history.length > 0 && (
                <button onClick={handleClearHistory} disabled={clearing}
                  className="px-3 py-1.5 text-[12px] rounded-[8px] text-danger border transition-all hover:bg-danger/10"
                  style={{ borderColor: "rgba(248,113,113,0.3)" }}>
                  {clearing ? "Clearing..." : "Clear History"}
                </button>
              )}
            </div>
            {history.length === 0 ? (
              <p className="text-[13px] text-text-muted py-8 text-center">No conversation history yet. Start chatting!</p>
            ) : (
              <div className="space-y-2 max-h-[500px] overflow-y-auto">
                {[...history].reverse().map((m, i) => (
                  <div key={i} className={`p-3 rounded-[10px] text-[13px] flex gap-3 ${m.role === "user" ? "bg-bg-hover" : ""}`}
                    style={m.role === "assistant" ? { background: "rgba(99,102,241,0.05)", border: "1px solid rgba(99,102,241,0.1)" } : {}}>
                    <span className="font-semibold flex-shrink-0 text-[11px] w-12 pt-0.5" style={{ color: m.role === "user" ? "#fbbf24" : "#818cf8" }}>
                      {m.role === "user" ? "YOU" : "AI OS"}
                    </span>
                    <span className="text-text-secondary flex-1">{m.content}</span>
                    {m.timestamp && (
                      <span className="text-[10px] text-text-muted flex-shrink-0">{new Date(m.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</span>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Facts Tab */}
        {tab === "Facts" && (
          <div className="rounded-[16px] p-6 space-y-4"
            style={{ background: "var(--color-bg-card)", border: "1px solid var(--color-border-default)" }}>
            <h2 className="text-[16px] font-semibold text-text-primary">Auto-Extracted Facts</h2>
            <p className="text-[13px] text-text-secondary">These facts were automatically extracted from your conversations.</p>
            {(!profile.facts || profile.facts.length === 0) ? (
              <p className="text-[13px] text-text-muted py-8 text-center">
                No facts extracted yet. Tell AI OS about yourself in chat — e.g. "My name is Hiten, I'm an AIML student from Surat".
              </p>
            ) : (
              <ul className="space-y-2">
                {profile.facts.map((f, i) => (
                  <li key={i} className="flex items-start gap-3 p-3 rounded-[10px]" style={{ background: "rgba(99,102,241,0.05)", border: "1px solid rgba(99,102,241,0.1)" }}>
                    <span style={{ color: "#818cf8" }}>◎</span>
                    <span className="text-[13px] text-text-secondary">{f}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
