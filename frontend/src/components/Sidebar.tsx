"use client";

import Image from "next/image";
import { useRouter, usePathname } from "next/navigation";
import { useAuth } from "@/context/AuthContext";

const NAV_SECTIONS = [
  {
    label: "Workspace",
    items: [
      { label: "Dashboard",    href: "/dashboard",    icon: "⬡" },
      { label: "Chat",         href: "/workspace",    icon: "◎" },
      { label: "Agents",       href: "/agents",       icon: "◈" },
    ],
  },
  {
    label: "Knowledge",
    items: [
      { label: "Memory",       href: "/memory",       icon: "◉" },
      { label: "Knowledge",    href: "/knowledge",    icon: "◆" },
      { label: "Documents",    href: "/documents",    icon: "◻" },
    ],
  },
  {
    label: "Automation",
    items: [
      { label: "Tasks",        href: "/tasks",        icon: "◷" },
      { label: "Workflows",    href: "/workflows",    icon: "◌" },
      { label: "Integrations", href: "/integrations", icon: "⬡" },
    ],
  },
  {
    label: "System",
    items: [
      { label: "Settings",     href: "/settings",     icon: "◐" },
    ],
  },
];

export function Sidebar() {
  const { user, logout } = useAuth();
  const router = useRouter();
  const pathname = usePathname();
  const initial = user?.username?.[0]?.toUpperCase() ?? "?";

  return (
    <aside
      className="fixed left-0 top-0 bottom-0 z-40 flex flex-col"
      style={{
        width: "232px",
        background: "rgba(5,5,14,0.97)",
        borderRight: "1px solid rgba(255,255,255,0.05)",
        backdropFilter: "blur(24px)",
      }}
    >
      {/* ══════════════════════════════════════════
          LOGO — full AIOS logo, no container/frame
      ══════════════════════════════════════════ */}
      <div
        className="relative flex items-center justify-center px-5 pt-6 pb-5"
        style={{ borderBottom: "1px solid rgba(255,255,255,0.045)" }}
      >
        {/* Subtle radial glow behind logo */}
        <div
          aria-hidden
          style={{
            position: "absolute",
            inset: 0,
            background:
              "radial-gradient(ellipse 80% 70% at 50% 55%, rgba(99,102,241,0.14) 0%, transparent 70%)",
            pointerEvents: "none",
          }}
        />
        {/* Logo — raw image, no border/card/frame */}
        <div className="relative z-10 w-[148px]">
          <Image
            src="/logo.png"
            alt="AI OS"
            width={1536}
            height={1024}
            className="w-full h-auto object-contain select-none"
            priority
            draggable={false}
          />
        </div>
      </div>

      {/* ══════════════════════════════════════════
          NAVIGATION
      ══════════════════════════════════════════ */}
      <nav className="flex-1 px-3 py-4 overflow-y-auto space-y-5">
        {NAV_SECTIONS.map((section) => (
          <div key={section.label}>
            {/* Section label */}
            <div
              className="px-3 mb-1 text-[10px] font-bold uppercase tracking-[0.12em]"
              style={{ color: "#1e1e36" }}
            >
              {section.label}
            </div>

            {/* Nav items */}
            <div className="space-y-[2px]">
              {section.items.map((item) => {
                const active =
                  pathname === item.href ||
                  (item.href !== "/dashboard" && pathname.startsWith(item.href + "/"));

                return (
                  <button
                    key={item.label}
                    onClick={() => router.push(item.href)}
                    className={`w-full text-left px-3 py-[7px] text-[13px] rounded-[9px] flex items-center gap-2.5 transition-all duration-150 ${
                      active
                        ? "nav-active font-medium"
                        : "text-text-secondary hover:text-text-primary hover:bg-bg-hover"
                    }`}
                  >
                    <span
                      className="text-[13px] flex-shrink-0 w-4 text-center"
                      style={active ? { color: "#818cf8" } : { color: "#30304e" }}
                    >
                      {item.icon}
                    </span>
                    <span>{item.label}</span>
                    {active && (
                      <span
                        className="ml-auto w-1 h-1 rounded-full flex-shrink-0"
                        style={{ background: "#818cf8" }}
                      />
                    )}
                  </button>
                );
              })}
            </div>
          </div>
        ))}
      </nav>

      {/* ══════════════════════════════════════════
          USER PROFILE FOOTER
      ══════════════════════════════════════════ */}
      <div
        className="px-3 py-3"
        style={{ borderTop: "1px solid rgba(255,255,255,0.045)" }}
      >
        {/* User row */}
        <div
          className="flex items-center gap-2.5 px-3 py-2.5 rounded-[10px] mb-1"
          style={{
            background: "rgba(99,102,241,0.07)",
            border: "1px solid rgba(99,102,241,0.12)",
          }}
        >
          {/* Avatar */}
          <div
            className="w-7 h-7 rounded-full flex items-center justify-center text-[11px] font-bold text-white flex-shrink-0"
            style={{ background: "linear-gradient(135deg,#6366f1,#a855f7)" }}
          >
            {initial}
          </div>
          {/* Name + email */}
          <div className="flex-1 min-w-0">
            <div className="text-[12px] font-semibold text-text-primary truncate leading-tight">
              {user?.username}
            </div>
            <div className="text-[10px] truncate leading-tight" style={{ color: "#28283e" }}>
              {user?.email}
            </div>
          </div>
          {/* Online dot */}
          <div
            className="w-1.5 h-1.5 rounded-full flex-shrink-0"
            style={{ background: "#22c55e", boxShadow: "0 0 6px rgba(34,197,94,0.6)" }}
          />
        </div>

        {/* Sign out */}
        <button
          onClick={() => { logout(); router.push("/login"); }}
          className="w-full text-left px-3 py-[6px] text-[11px] rounded-[8px] transition-all duration-150 flex items-center gap-2"
          style={{ color: "#28283e" }}
          onMouseEnter={(e) => {
            (e.currentTarget as HTMLElement).style.color = "#f87171";
            (e.currentTarget as HTMLElement).style.background = "rgba(248,113,113,0.06)";
          }}
          onMouseLeave={(e) => {
            (e.currentTarget as HTMLElement).style.color = "#28283e";
            (e.currentTarget as HTMLElement).style.background = "transparent";
          }}
        >
          <span style={{ fontSize: "11px" }}>↩</span>
          Sign out
        </button>
      </div>
    </aside>
  );
}
