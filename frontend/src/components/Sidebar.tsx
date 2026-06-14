"use client";

import Image from "next/image";
import { useRouter, usePathname } from "next/navigation";
import { useAuth } from "@/context/AuthContext";

const navItems = [
  { label: "Dashboard",   href: "/dashboard",    icon: "⬡" },
  { label: "Chat",        href: "/workspace",    icon: "◎" },
  { label: "Agents",      href: "/agents",       icon: "◈" },
  { label: "Memory",      href: "/memory",       icon: "◉" },
  { label: "Knowledge",   href: "/knowledge",    icon: "◆" },
  { label: "Documents",   href: "/documents",    icon: "◻" },
  { label: "Tasks",       href: "/tasks",        icon: "◷" },
  { label: "Workflows",   href: "/workflows",    icon: "◌" },
  { label: "Integrations",href: "/integrations", icon: "◎" },
  { label: "Settings",    href: "/settings",     icon: "◐" },
];

export function Sidebar() {
  const { user, logout } = useAuth();
  const router = useRouter();
  const pathname = usePathname();

  const initial = user?.username?.[0]?.toUpperCase() || "?";

  return (
    <aside className="fixed left-0 top-0 bottom-0 w-[220px] flex flex-col z-40"
      style={{ background: "rgba(7,7,17,0.95)", borderRight: "1px solid rgba(255,255,255,0.06)", backdropFilter: "blur(20px)" }}>

      {/* Logo */}
      <div className="flex items-center gap-3 px-4 py-4 border-b" style={{ borderColor: "rgba(255,255,255,0.06)" }}>
        <div className="w-9 h-9 rounded-[10px] overflow-hidden flex items-center justify-center flex-shrink-0 animate-pulse-glow"
          style={{ background: "rgba(5,15,50,0.9)", border: "1px solid rgba(99,102,241,0.35)" }}>
          <Image src="/logo.png" alt="AI OS" width={36} height={36} className="object-contain" style={{ mixBlendMode: "screen" }} />
        </div>
        <div>
          <div className="text-[14px] font-bold gradient-text-subtle">AI OS</div>
          <div className="text-[10px] text-text-muted">v0.4.0</div>
        </div>
      </div>

      {/* Nav */}
      <nav className="flex-1 px-3 py-4 space-y-[2px] overflow-y-auto">
        {navItems.map((item) => {
          const active = pathname === item.href || pathname.startsWith(item.href + "/");
          return (
            <button
              key={item.label}
              onClick={() => router.push(item.href)}
              className={`w-full text-left px-3 py-[8px] text-[13px] rounded-[10px] flex items-center gap-3 transition-all duration-200 ${
                active
                  ? "nav-active font-medium"
                  : "text-text-secondary hover:text-text-primary hover:bg-bg-hover"
              }`}
            >
              <span className={`text-[14px] ${active ? "text-accent" : "text-text-muted"}`}
                style={active ? { color: "#818cf8" } : {}}>
                {item.icon}
              </span>
              {item.label}
            </button>
          );
        })}
      </nav>

      {/* User footer */}
      <div className="px-3 py-4 border-t" style={{ borderColor: "rgba(255,255,255,0.06)" }}>
        <div className="flex items-center gap-3 px-3 py-2 rounded-[10px] mb-2"
          style={{ background: "rgba(99,102,241,0.08)", border: "1px solid rgba(99,102,241,0.15)" }}>
          <div className="w-7 h-7 rounded-full flex items-center justify-center text-[11px] font-bold text-white flex-shrink-0"
            style={{ background: "linear-gradient(135deg,#6366f1,#c084fc)" }}>
            {initial}
          </div>
          <div className="flex-1 min-w-0">
            <div className="text-[12px] font-medium text-text-primary truncate">{user?.username}</div>
            <div className="text-[10px] text-text-muted truncate">{user?.email}</div>
          </div>
        </div>
        <button
          onClick={() => { logout(); router.push("/login"); }}
          className="w-full text-left px-3 py-[7px] text-[12px] rounded-[8px] text-text-muted hover:text-danger hover:bg-bg-hover transition-all duration-150 flex items-center gap-2"
        >
          <span>↩</span> Sign out
        </button>
      </div>
    </aside>
  );
}
