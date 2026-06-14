"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { DashboardLayout } from "@/components/DashboardLayout";
import { api } from "@/lib/api";

export default function SettingsPage() {
  const { user, loading, logout } = useAuth();
  const router = useRouter();
  const [health, setHealth] = useState<any>(null);

  useEffect(() => { if (!loading && !user) router.replace("/login"); }, [user, loading, router]);
  useEffect(() => {
    fetch("/api/health").then(r => r.json()).then(setHealth).catch(() => {});
  }, []);

  if (loading || !user) return null;

  const sections = [
    { label: "Account", items: [
      { key: "Username", val: user.username },
      { key: "Email", val: user.email },
      { key: "Status", val: "Active", badge: true },
    ]},
    { label: "System", items: [
      { key: "Version", val: health?.version || "0.4.0" },
      { key: "Phase", val: `Phase ${health?.phase || 4}` },
      { key: "Backend", val: health?.status === "ok" ? "Online ✓" : "Checking...", green: health?.status === "ok" },
      { key: "Database", val: "PostgreSQL + Chroma" },
      { key: "Memory", val: "Persistent (disk)" },
    ]},
  ];

  return (
    <DashboardLayout>
      <div className="p-8 space-y-8 animate-fade-in max-w-2xl">
        <div>
          <h1 className="text-[28px] font-bold gradient-text-subtle">Settings</h1>
          <p className="text-[14px] text-text-secondary mt-1">Account & system configuration</p>
        </div>

        {/* Avatar section */}
        <div className="rounded-[16px] p-6 flex items-center gap-5"
          style={{ background: "var(--color-bg-card)", border: "1px solid var(--color-border-default)" }}>
          <div className="w-16 h-16 rounded-[16px] flex items-center justify-center text-[28px] font-bold text-white"
            style={{ background: "linear-gradient(135deg,#6366f1,#c084fc)" }}>
            {user.username[0].toUpperCase()}
          </div>
          <div>
            <div className="text-[18px] font-semibold text-text-primary">{user.username}</div>
            <div className="text-[13px] text-text-secondary mt-0.5">{user.email}</div>
            <div className="flex items-center gap-1.5 mt-1.5">
              <div className="w-2 h-2 rounded-full" style={{ background: "#22c55e" }} />
              <span className="text-[12px]" style={{ color: "#22c55e" }}>Active Account</span>
            </div>
          </div>
        </div>

        {sections.map(section => (
          <div key={section.label} className="rounded-[16px] p-6 space-y-4"
            style={{ background: "var(--color-bg-card)", border: "1px solid var(--color-border-default)" }}>
            <h2 className="text-[12px] font-semibold text-text-muted uppercase tracking-widest">{section.label}</h2>
            <div className="space-y-3">
              {section.items.map(item => (
                <div key={item.key} className="flex items-center justify-between py-2 border-b"
                  style={{ borderColor: "rgba(255,255,255,0.04)" }}>
                  <span className="text-[13px] text-text-secondary">{item.key}</span>
                  {(item as any).badge ? (
                    <span className="px-2 py-0.5 rounded-full text-[11px] font-medium"
                      style={{ background: "rgba(34,197,94,0.15)", color: "#22c55e", border: "1px solid rgba(34,197,94,0.3)" }}>
                      {item.val}
                    </span>
                  ) : (
                    <span className="text-[13px] font-mono" style={{ color: (item as any).green ? "#22c55e" : "var(--color-text-primary)" }}>
                      {item.val}
                    </span>
                  )}
                </div>
              ))}
            </div>
          </div>
        ))}

        {/* Danger zone */}
        <div className="rounded-[16px] p-6 space-y-4"
          style={{ background: "rgba(248,113,113,0.04)", border: "1px solid rgba(248,113,113,0.2)" }}>
          <h2 className="text-[12px] font-semibold uppercase tracking-widest" style={{ color: "#f87171" }}>Danger Zone</h2>
          <div className="flex items-center justify-between">
            <div>
              <div className="text-[13px] text-text-primary">Sign Out</div>
              <div className="text-[12px] text-text-muted">End your current session</div>
            </div>
            <button onClick={() => { logout(); router.push("/login"); }}
              className="px-4 py-2 rounded-[10px] text-[13px] font-medium transition-all"
              style={{ border: "1px solid rgba(248,113,113,0.4)", color: "#f87171" }}
              onMouseEnter={e => (e.currentTarget as HTMLElement).style.background = "rgba(248,113,113,0.1)"}
              onMouseLeave={e => (e.currentTarget as HTMLElement).style.background = "transparent"}>
              Sign Out
            </button>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
