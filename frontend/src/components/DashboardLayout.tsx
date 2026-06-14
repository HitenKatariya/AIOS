"use client";

import React from "react";
import { Sidebar } from "./Sidebar";

export function DashboardLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex h-full min-h-screen" style={{ background: "var(--color-bg-base)" }}>
      <Sidebar />
      <main
        className="flex-1 h-full overflow-auto"
        style={{ marginLeft: "232px" }}
      >
        {children}
      </main>
    </div>
  );
}
