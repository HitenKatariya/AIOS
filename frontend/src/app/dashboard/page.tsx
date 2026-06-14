"use client";

import Image from "next/image";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { DashboardLayout } from "@/components/DashboardLayout";
import { api } from "@/lib/api";

interface Profile {
  name?: string; username?: string; skills?: string[]; goals?: string[]; location?: string; occupation?: string;
}

export default function DashboardPage() {
  const { user, loading } = useAuth();
  const router = useRouter();
  const [profile, setProfile] = useState<Profile>({});
  const [history, setHistory] = useState<any[]>([]);
  const [time, setTime] = useState(new Date());

  useEffect(() => {
    if (!loading && !user) router.replace("/login");
  }, [user, loading, router]);

  useEffect(() => {
    if (!user) return;
    api.get("/memory/profile").then(d => setProfile(d.profile || {})).catch(() => {});
    api.get("/memory/history").then(d => setHistory(d.history || [])).catch(() => {});
    const t = setInterval(() => setTime(new Date()), 30000);
    return () => clearInterval(t);
  }, [user]);

  if (loading || !user) return null;

  const hour = time.getHours();
  const greeting = hour < 12 ? "Good morning" : hour < 17 ? "Good afternoon" : "Good evening";
  const displayName = profile.name || user.username;

  const recentMsgs = history.slice(-6).reverse();

  const quickStats = [
    { label: "Memory Entries",  value: history.length, icon: "◉", color: "#818cf8" },
    { label: "Skills Known",    value: profile.skills?.length || 0, icon: "◆", color: "#22c55e" },
    { label: "Goals Tracked",   value: profile.goals?.length || 0, icon: "◷", color: "#fbbf24" },
    { label: "Active Agents",   value: 5, icon: "◈", color: "#c084fc" },
  ];

  const quickActions = [
    { label: "Start a Chat",       href: "/workspace",   icon: "◎", desc: "Talk to AI OS" },
    { label: "Run an Agent",       href: "/agents",      icon: "◈", desc: "Research, code, more" },
    { label: "Upload Document",    href: "/documents",   icon: "◻", desc: "Add to knowledge base" },
    { label: "Update Your Profile",href: "/memory",      icon: "◉", desc: "Improve memory" },
  ];

  return (
    <DashboardLayout>
      <div className="p-8 space-y-8 animate-fade-in">

        {/* Header greeting */}
        <div className="flex items-start justify-between">
          <div>
            <p className="text-[13px] text-text-muted mb-1">
              {time.toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" })}
            </p>
            <h1 className="text-[32px] font-bold leading-none">
              <span className="gradient-text">{greeting},</span>
              <span className="text-text-primary ml-2">{displayName} 👋</span>
            </h1>
            <p className="text-[14px] text-text-secondary mt-2">
              {profile.occupation || "Your autonomous AI operating system is ready."}
              {profile.location && <span className="ml-2 text-text-muted">📍 {profile.location}</span>}
            </p>
          </div>
          <div className="text-right flex flex-col items-end gap-2">
            {/* Logo badge */}
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-[12px]"
              style={{ background: "rgba(5,15,50,0.7)", border: "1px solid rgba(99,102,241,0.25)" }}>
              <div className="w-6 h-6 overflow-hidden rounded-[6px]" style={{ background: "rgba(5,15,50,0.9)" }}>
                <Image src="/logo.png" alt="AI OS" width={24} height={24} className="object-contain" style={{ mixBlendMode: "screen" }} />
              </div>
              <span className="text-[12px] font-semibold" style={{ color: "#818cf8" }}>AI OS</span>
            </div>
            <div className="text-[26px] font-mono font-bold gradient-text">
              {time.toLocaleTimeString("en-US", { hour: "2-digit", minute: "2-digit" })}
            </div>
            <div className="flex items-center gap-1.5">
              <div className="w-2 h-2 rounded-full bg-success animate-pulse" />
              <span className="text-[12px] text-success">System Online</span>
            </div>
          </div>
        </div>

        {/* Quick stats */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {quickStats.map((s) => (
            <div key={s.label} className="stat-card p-5">
              <div className="flex items-center justify-between mb-3">
                <span className="text-[20px]" style={{ color: s.color }}>{s.icon}</span>
                <span className="text-[32px] font-bold" style={{ color: s.color }}>{s.value}</span>
              </div>
              <div className="text-[12px] text-text-muted">{s.label}</div>
            </div>
          ))}
        </div>

        {/* Quick actions */}
        <div>
          <h2 className="text-[13px] font-semibold text-text-muted uppercase tracking-widest mb-4">Quick Actions</h2>
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
            {quickActions.map((a) => (
              <button key={a.label} onClick={() => router.push(a.href)}
                className="p-4 rounded-[14px] text-left transition-all duration-200 hover:scale-[1.02] group"
                style={{ background: "var(--color-bg-card)", border: "1px solid var(--color-border-default)" }}
                onMouseEnter={e => { (e.currentTarget as HTMLElement).style.borderColor = "rgba(99,102,241,0.4)"; (e.currentTarget as HTMLElement).style.boxShadow = "0 0 20px rgba(99,102,241,0.1)"; }}
                onMouseLeave={e => { (e.currentTarget as HTMLElement).style.borderColor = "var(--color-border-default)"; (e.currentTarget as HTMLElement).style.boxShadow = "none"; }}
              >
                <div className="text-[22px] mb-2" style={{ color: "#818cf8" }}>{a.icon}</div>
                <div className="text-[13px] font-semibold text-text-primary">{a.label}</div>
                <div className="text-[11px] text-text-muted mt-0.5">{a.desc}</div>
              </button>
            ))}
          </div>
        </div>

        {/* Profile + Recent chat */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Profile card */}
          <div className="rounded-[16px] p-6 space-y-4" style={{ background: "var(--color-bg-card)", border: "1px solid var(--color-border-default)" }}>
            <div className="flex items-center justify-between">
              <h2 className="text-[14px] font-semibold text-text-primary">Your Profile</h2>
              <button onClick={() => router.push("/memory")} className="text-[12px] text-accent hover:underline" style={{ color: "#818cf8" }}>Edit →</button>
            </div>
            <div className="flex items-center gap-4">
              <div className="w-14 h-14 rounded-[14px] flex items-center justify-center text-2xl font-bold text-white"
                style={{ background: "linear-gradient(135deg,#6366f1,#c084fc)" }}>
                {displayName[0]?.toUpperCase()}
              </div>
              <div>
                <div className="font-semibold text-text-primary">{displayName}</div>
                <div className="text-[12px] text-text-secondary">{user.email}</div>
                {profile.location && <div className="text-[12px] text-text-muted mt-0.5">📍 {profile.location}</div>}
              </div>
            </div>
            {profile.skills && profile.skills.length > 0 && (
              <div>
                <div className="text-[11px] text-text-muted uppercase tracking-wider mb-2">Skills</div>
                <div className="flex flex-wrap gap-1.5">
                  {profile.skills.slice(0, 8).map(s => (
                    <span key={s} className="px-2 py-0.5 rounded-full text-[11px]"
                      style={{ background: "rgba(99,102,241,0.15)", color: "#818cf8", border: "1px solid rgba(99,102,241,0.3)" }}>
                      {s}
                    </span>
                  ))}
                </div>
              </div>
            )}
            {profile.goals && profile.goals.length > 0 && (
              <div>
                <div className="text-[11px] text-text-muted uppercase tracking-wider mb-2">Goals</div>
                <ul className="space-y-1">
                  {profile.goals.slice(0, 3).map(g => (
                    <li key={g} className="text-[12px] text-text-secondary flex items-start gap-2">
                      <span className="text-accent mt-0.5" style={{ color: "#fbbf24" }}>◎</span>{g}
                    </li>
                  ))}
                </ul>
              </div>
            )}
            {(!profile.skills || profile.skills.length === 0) && (
              <p className="text-[13px] text-text-muted">Tell AI OS about yourself in chat — it will remember everything.</p>
            )}
          </div>

          {/* Recent conversations */}
          <div className="rounded-[16px] p-6 space-y-4" style={{ background: "var(--color-bg-card)", border: "1px solid var(--color-border-default)" }}>
            <div className="flex items-center justify-between">
              <h2 className="text-[14px] font-semibold text-text-primary">Recent Conversations</h2>
              <button onClick={() => router.push("/workspace")} className="text-[12px] hover:underline" style={{ color: "#818cf8" }}>Open Chat →</button>
            </div>
            {recentMsgs.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-8 text-center">
                <div className="text-[32px] mb-3">◎</div>
                <p className="text-[13px] text-text-muted">No conversations yet.</p>
                <button onClick={() => router.push("/workspace")} className="mt-3 px-4 py-2 rounded-[8px] text-[12px] btn-accent">Start Chatting</button>
              </div>
            ) : (
              <div className="space-y-2 overflow-y-auto max-h-[280px]">
                {recentMsgs.map((m, i) => (
                  <div key={i} className={`p-3 rounded-[10px] text-[12px] flex gap-2 ${
                    m.role === "user"
                      ? "bg-bg-hover"
                      : "border border-border-default"
                  }`} style={m.role === "assistant" ? { background: "rgba(99,102,241,0.05)" } : {}}>
                    <span className="font-semibold flex-shrink-0" style={{ color: m.role === "user" ? "#fbbf24" : "#818cf8" }}>
                      {m.role === "user" ? "You" : "AI"}
                    </span>
                    <span className="text-text-secondary line-clamp-2">{m.content}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
