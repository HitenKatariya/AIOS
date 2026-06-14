"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { DashboardLayout } from "@/components/DashboardLayout";

const AGENTS = [
  {
    id: "research", name: "Research Agent", icon: "◆", color: "#38bdf8",
    desc: "Deep research, web analysis, competitor research, and technology trend analysis.",
    tools: ["Web Search", "Memory", "RAG"], access: "Read",
    examples: ["List AI/ML papers with links", "Analyze React vs Vue in 2025", "Research LangChain vs LlamaIndex"],
  },
  {
    id: "career", name: "Career Agent", icon: "◷", color: "#22c55e",
    desc: "Job search assistance, resume tailoring, interview prep, and career advice.",
    tools: ["LinkedIn", "Indeed", "GPT"], access: "Read/Write",
    examples: ["Find ML internships in India", "Review my resume", "Prepare me for a Python interview"],
  },
  {
    id: "coding", name: "Coding Agent", icon: "◈", color: "#f59e0b",
    desc: "Code generation, bug fixing, code review, documentation, and refactoring.",
    tools: ["GitHub", "Code Analysis", "Terminal"], access: "Admin",
    examples: ["Write a FastAPI CRUD endpoint", "Explain this algorithm", "Fix my Python bug"],
  },
  {
    id: "content", name: "Content Agent", icon: "◻", color: "#c084fc",
    desc: "Blog posts, social media content, emails, LinkedIn posts, and copywriting.",
    tools: ["GPT", "Templates", "Memory"], access: "Read/Write",
    examples: ["Write a LinkedIn post about AI", "Draft an email to my manager", "Write a blog intro about RAG"],
  },
  {
    id: "", name: "General Chat", icon: "◎", color: "#818cf8",
    desc: "General purpose AI assistant with full memory and knowledge base access.",
    tools: ["Memory", "RAG", "Profile"], access: "Full",
    examples: ["Who am I?", "What do I know?", "Summarize my goals"],
  },
];

export default function AgentsPage() {
  const { user, loading } = useAuth();
  const router = useRouter();

  useEffect(() => { if (!loading && !user) router.replace("/login"); }, [user, loading, router]);
  if (loading || !user) return null;

  const launchAgent = (agentId: string) => {
    // Store selected agent and navigate to workspace
    if (typeof window !== "undefined") {
      sessionStorage.setItem("selectedAgentId", agentId);
    }
    router.push("/workspace");
  };

  const accessColors: Record<string, string> = {
    "Read": "rgba(56,189,248,0.15)",
    "Read/Write": "rgba(251,191,36,0.15)",
    "Admin": "rgba(248,113,113,0.15)",
    "Full": "rgba(99,102,241,0.15)",
  };
  const accessText: Record<string, string> = {
    "Read": "#38bdf8", "Read/Write": "#fbbf24", "Admin": "#f87171", "Full": "#818cf8",
  };

  return (
    <DashboardLayout>
      <div className="p-8 space-y-8 animate-fade-in">
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-[28px] font-bold gradient-text-subtle">Agent Marketplace</h1>
            <p className="text-[14px] text-text-secondary mt-1">Deploy specialized AI agents for any task</p>
          </div>
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-full text-[12px]"
            style={{ background: "rgba(34,197,94,0.1)", border: "1px solid rgba(34,197,94,0.3)", color: "#22c55e" }}>
            <div className="w-1.5 h-1.5 rounded-full bg-success animate-pulse" />
            {AGENTS.length} Agents Online
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {AGENTS.map((agent) => (
            <div key={agent.id} className="rounded-[18px] p-6 flex flex-col gap-4 transition-all duration-200 cursor-pointer group"
              style={{ background: "var(--color-bg-card)", border: "1px solid var(--color-border-default)" }}
              onMouseEnter={e => {
                (e.currentTarget as HTMLElement).style.borderColor = agent.color + "66";
                (e.currentTarget as HTMLElement).style.boxShadow = `0 0 30px ${agent.color}18`;
                (e.currentTarget as HTMLElement).style.transform = "translateY(-2px)";
              }}
              onMouseLeave={e => {
                (e.currentTarget as HTMLElement).style.borderColor = "var(--color-border-default)";
                (e.currentTarget as HTMLElement).style.boxShadow = "none";
                (e.currentTarget as HTMLElement).style.transform = "translateY(0)";
              }}>

              {/* Header */}
              <div className="flex items-start justify-between">
                <div className="w-12 h-12 rounded-[12px] flex items-center justify-center text-2xl"
                  style={{ background: agent.color + "20", border: `1px solid ${agent.color}40` }}>
                  <span style={{ color: agent.color }}>{agent.icon}</span>
                </div>
                <span className="px-2 py-1 rounded-full text-[11px] font-medium"
                  style={{ background: accessColors[agent.access] || "transparent", color: accessText[agent.access] || "#888", border: `1px solid ${accessText[agent.access] || "#888"}40` }}>
                  {agent.access}
                </span>
              </div>

              {/* Info */}
              <div className="flex-1 space-y-2">
                <h3 className="text-[15px] font-semibold text-text-primary">{agent.name}</h3>
                <p className="text-[13px] text-text-secondary leading-relaxed">{agent.desc}</p>
              </div>

              {/* Tools */}
              <div className="flex flex-wrap gap-1.5">
                {agent.tools.map(t => (
                  <span key={t} className="px-2 py-0.5 rounded-full text-[11px]"
                    style={{ background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.08)", color: "var(--color-text-muted)" }}>
                    {t}
                  </span>
                ))}
              </div>

              {/* Example prompts */}
              <div className="space-y-1">
                {agent.examples.slice(0, 2).map(ex => (
                  <div key={ex} className="text-[11px] text-text-muted flex items-start gap-1.5">
                    <span style={{ color: agent.color }}>›</span>{ex}
                  </div>
                ))}
              </div>

              {/* Launch button */}
              <button onClick={() => launchAgent(agent.id)}
                className="w-full py-2.5 rounded-[12px] text-[13px] font-semibold transition-all mt-1"
                style={{ background: agent.color + "20", border: `1px solid ${agent.color}50`, color: agent.color }}
                onMouseEnter={e => { (e.currentTarget as HTMLElement).style.background = agent.color + "35"; }}
                onMouseLeave={e => { (e.currentTarget as HTMLElement).style.background = agent.color + "20"; }}>
                Launch {agent.name} →
              </button>
            </div>
          ))}
        </div>
      </div>
    </DashboardLayout>
  );
}
