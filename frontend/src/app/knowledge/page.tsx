"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { DashboardLayout } from "@/components/DashboardLayout";
import { Badge } from "@/components/ui/Badge";

export default function KnowledgeGraphPage() {
  const { user, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && !user) router.replace("/login");
  }, [user, loading, router]);

  if (loading || !user) return null;

  const nodes = [
    { name: "AI OS", type: "project", x: 50, y: 15, children: [
      { name: "Documents", type: "doc", x: 15, y: 40 },
      { name: "People", type: "people", x: 35, y: 40 },
      { name: "Companies", type: "company", x: 55, y: 40 },
      { name: "Tasks", type: "task", x: 75, y: 40 },
    ]}
  ];

  return (
    <DashboardLayout>
      <div className="p-6 space-y-6">
        <div>
          <h1 className="text-[24px] font-semibold text-text-primary">Knowledge Graph</h1>
          <p className="text-[14px] text-text-secondary mt-1">Your second brain visualized</p>
        </div>

        <div className="rounded-[16px] border border-border-default bg-bg-surface p-6 min-h-[500px] flex items-center justify-center">
          <svg viewBox="0 0 100 60" className="w-full max-w-2xl" style={{ filter: "drop-shadow(0 0 20px rgba(136,170,255,0.08))" }}>
            {nodes[0].children.map((child, i) => (
              <g key={child.name}>
                <line x1="50" y1="22" x2={child.x} y2={child.y - 5} stroke="#3a3a5a" strokeWidth="0.5" />
              </g>
            ))}
            <circle cx="50" cy="15" r="6" fill="#3a3a5a" />
            <text x="50" y="18" textAnchor="middle" fill="#e0e0e0" fontSize="2.5" fontWeight="600" fontFamily="Inter, sans-serif">AI OS</text>
            {nodes[0].children.map((child) => (
              <g key={child.name}>
                <circle cx={child.x} cy={child.y} r="3.5" fill="#1a1a2a" stroke="#3b82f6" strokeWidth="0.4" />
                <text x={child.x} y={child.y + 5.5} textAnchor="middle" fill="#888888" fontSize="2" fontFamily="Inter, sans-serif">{child.name}</text>
              </g>
            ))}
          </svg>
        </div>
      </div>
    </DashboardLayout>
  );
}
