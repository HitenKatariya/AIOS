"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { DashboardLayout } from "@/components/DashboardLayout";
import { api } from "@/lib/api";

interface Profile {
  name?: string; username?: string; skills?: string[];
  goals?: string[]; location?: string; occupation?: string;
}

export default function DashboardPage() {
  const { user, loading } = useAuth();
  const router = useRouter();
  const [profile,  setProfile]  = useState<Profile>({});
  const [history,  setHistory]  = useState<any[]>([]);
  const [time,     setTime]     = useState(new Date());

  useEffect(() => { if (!loading && !user) router.replace("/login"); }, [user, loading, router]);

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
  const recentMsgs  = history.slice(-5).reverse();

  const quickStats = [
    { label: "Memory Entries", value: history.length,           icon: "◉", color: "#818cf8" },
    { label: "Skills Known",   value: profile.skills?.length ?? 0, icon: "◆", color: "#22c55e" },
    { label: "Goals Tracked",  value: profile.goals?.length  ?? 0, icon: "◷", color: "#fbbf24" },
    { label: "Active Agents",  value: 5,                        icon: "◈", color: "#c084fc"  },
  ];

  const quickActions = [
    { label: "Start a Chat",        href: "/workspace",   icon: "◎", desc: "Talk to your AI OS" },
    { label: "Run an Agent",        href: "/agents",      icon: "◈", desc: "Research, code & more" },
    { label: "Upload Document",     href: "/documents",   icon: "◻", desc: "Expand knowledge base" },
    { label: "Update Profile",      href: "/memory",      icon: "◉", desc: "Improve AI memory" },
  ];

  return (
    <DashboardLayout>
      <div className="p-8 max-w-[1200px] mx-auto space-y-8 animate-fade-in">

        {/* ── Header ───────────────────────────────────────────── */}
        <div className="flex items-start justify-between gap-6">
          <div>
            <p className="text-[12px] mb-1.5" style={{ color: "#28283e" }}>
              {time.toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" })}
            </p>
            <h1 className="text-[30px] font-bold leading-none tracking-tight">
              <span className="gradient-text">{greeting},</span>
              <span className="text-text-primary ml-2">{displayName} 👋</span>
            </h1>
            {(profile.occupation || profile.location) && (
              <p className="text-[13px] text-text-secondary mt-2 flex items-center gap-2">
                {profile.occupation && <span>{profile.occupation}</span>}
                {profile.location  && (
                  <span style={{ color: "#28283e" }}>📍 {profile.location}</span>
                )}
              </p>
            )}
          </div>

          {/* Clock + status — no logo badge */}
          <div className="flex flex-col items-end gap-1.5 flex-shrink-0 pt-1">
            <div className="text-[28px] font-mono font-bold gradient-text leading-none">
              {time.toLocaleTimeString("en-US", { hour: "2-digit", minute: "2-digit" })}
            </div>
            <div className="flex items-center gap-1.5">
              <div
                className="w-1.5 h-1.5 rounded-full"
                style={{ background: "#22c55e", boxShadow: "0 0 6px rgba(34,197,94,0.7)" }}
              />
              <span className="text-[11px]" style={{ color: "#22c55e" }}>System Online</span>
            </div>
          </div>
        </div>

        {/* ── Divider ─────────────────────────────────────────── */}
        <div className="divider" />

        {/* ── Quick stats ─────────────────────────────────────── */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {quickStats.map((s) => (
            <div key={s.label} className="stat-card p-5">
              <div className="flex items-center justify-between mb-4">
                <span className="text-[18px]" style={{ color: s.color }}>{s.icon}</span>
                <span
                  className="text-[34px] font-bold leading-none"
                  style={{ color: s.color }}
                >
                  {s.value}
                </span>
              </div>
              <div className="text-[11px] font-medium uppercase tracking-wider" style={{ color: "#28283e" }}>
                {s.label}
              </div>
            </div>
          ))}
        </div>

        {/* ── Quick actions ────────────────────────────────────── */}
        <div>
          <h2
            className="text-[10px] font-bold uppercase tracking-[0.12em] mb-3"
            style={{ color: "#28283e" }}
          >
            Quick Actions
          </h2>
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
            {quickActions.map((a) => (
              <button
                key={a.label}
                onClick={() => router.push(a.href)}
                className="p-4 rounded-[14px] text-left transition-all duration-200 hover:scale-[1.015] group"
                style={{
                  background: "var(--color-bg-card)",
                  border: "1px solid var(--color-border-default)",
                }}
                onMouseEnter={(e) => {
                  (e.currentTarget as HTMLElement).style.borderColor = "rgba(99,102,241,0.35)";
                  (e.currentTarget as HTMLElement).style.boxShadow   = "0 0 24px rgba(99,102,241,0.08)";
                }}
                onMouseLeave={(e) => {
                  (e.currentTarget as HTMLElement).style.borderColor = "var(--color-border-default)";
                  (e.currentTarget as HTMLElement).style.boxShadow   = "none";
                }}
              >
                <div className="text-[20px] mb-3" style={{ color: "#818cf8" }}>{a.icon}</div>
                <div className="text-[13px] font-semibold text-text-primary leading-tight">{a.label}</div>
                <div className="text-[11px] mt-1" style={{ color: "#28283e" }}>{a.desc}</div>
              </button>
            ))}
          </div>
        </div>

        {/* ── Profile + Recent conversations ──────────────────── */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">

          {/* Profile card */}
          <div
            className="rounded-[16px] p-6 space-y-5"
            style={{ background: "var(--color-bg-card)", border: "1px solid var(--color-border-default)" }}
          >
            <div className="flex items-center justify-between">
              <h2 className="text-[13px] font-semibold text-text-primary">Your Profile</h2>
              <button
                onClick={() => router.push("/memory")}
                className="text-[12px] transition-colors"
                style={{ color: "#818cf8" }}
                onMouseEnter={(e) => ((e.currentTarget as HTMLElement).style.color = "#c7d2fe")}
                onMouseLeave={(e) => ((e.currentTarget as HTMLElement).style.color = "#818cf8")}
              >
                Edit →
              </button>
            </div>

            {/* Avatar + name */}
            <div className="flex items-center gap-3">
              <div
                className="w-12 h-12 rounded-[12px] flex items-center justify-center text-xl font-bold text-white flex-shrink-0"
                style={{ background: "linear-gradient(135deg,#6366f1,#a855f7)" }}
              >
                {displayName[0]?.toUpperCase()}
              </div>
              <div>
                <div className="font-semibold text-text-primary text-[14px]">{displayName}</div>
                <div className="text-[11px]" style={{ color: "#28283e" }}>{user.email}</div>
                {profile.location && (
                  <div className="text-[11px] mt-0.5" style={{ color: "#28283e" }}>
                    📍 {profile.location}
                  </div>
                )}
              </div>
            </div>

            {/* Skills */}
            {profile.skills && profile.skills.length > 0 && (
              <div>
                <div className="text-[10px] font-bold uppercase tracking-[0.12em] mb-2" style={{ color: "#28283e" }}>
                  Skills
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {profile.skills.slice(0, 8).map((s) => (
                    <span
                      key={s}
                      className="px-2 py-0.5 rounded-full text-[11px]"
                      style={{
                        background: "rgba(99,102,241,0.12)",
                        color: "#818cf8",
                        border: "1px solid rgba(99,102,241,0.22)",
                      }}
                    >
                      {s}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Goals */}
            {profile.goals && profile.goals.length > 0 && (
              <div>
                <div className="text-[10px] font-bold uppercase tracking-[0.12em] mb-2" style={{ color: "#28283e" }}>
                  Goals
                </div>
                <ul className="space-y-1.5">
                  {profile.goals.slice(0, 3).map((g) => (
                    <li key={g} className="text-[12px] text-text-secondary flex items-start gap-2">
                      <span style={{ color: "#fbbf24", marginTop: "2px" }}>◎</span>
                      {g}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {(!profile.skills || profile.skills.length === 0) && (
              <p className="text-[12px]" style={{ color: "#28283e" }}>
                Chat with AI OS and it will build your profile automatically.
              </p>
            )}
          </div>

          {/* Recent conversations */}
          <div
            className="rounded-[16px] p-6 space-y-5"
            style={{ background: "var(--color-bg-card)", border: "1px solid var(--color-border-default)" }}
          >
            <div className="flex items-center justify-between">
              <h2 className="text-[13px] font-semibold text-text-primary">Recent Conversations</h2>
              <button
                onClick={() => router.push("/workspace")}
                className="text-[12px] transition-colors"
                style={{ color: "#818cf8" }}
                onMouseEnter={(e) => ((e.currentTarget as HTMLElement).style.color = "#c7d2fe")}
                onMouseLeave={(e) => ((e.currentTarget as HTMLElement).style.color = "#818cf8")}
              >
                Open Chat →
              </button>
            </div>

            {recentMsgs.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-10 text-center">
                <div className="text-[30px] mb-3" style={{ color: "#18182e" }}>◎</div>
                <p className="text-[12px]" style={{ color: "#28283e" }}>No conversations yet.</p>
                <button
                  onClick={() => router.push("/workspace")}
                  className="mt-4 px-4 py-2 rounded-[8px] text-[12px] font-semibold btn-accent"
                >
                  Start Chatting
                </button>
              </div>
            ) : (
              <div className="space-y-2 overflow-y-auto max-h-[280px]">
                {recentMsgs.map((m, i) => (
                  <div
                    key={i}
                    className="p-3 rounded-[10px] text-[12px] flex gap-2.5"
                    style={
                      m.role === "user"
                        ? { background: "var(--color-bg-hover)" }
                        : { background: "rgba(99,102,241,0.05)", border: "1px solid rgba(99,102,241,0.1)" }
                    }
                  >
                    <span
                      className="font-bold flex-shrink-0 text-[11px]"
                      style={{ color: m.role === "user" ? "#fbbf24" : "#818cf8" }}
                    >
                      {m.role === "user" ? "You" : "AI"}
                    </span>
                    <span className="text-text-secondary line-clamp-2 leading-relaxed">{m.content}</span>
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
