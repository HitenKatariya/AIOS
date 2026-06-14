"use client";

import { useState } from "react";

interface Tab {
  id: string;
  label: string;
}

interface TabsProps {
  tabs: Tab[];
  children: (active: string) => React.ReactNode;
  defaultActive?: string;
}

export function Tabs({ tabs, children, defaultActive }: TabsProps) {
  const [active, setActive] = useState(defaultActive || tabs[0]?.id);

  return (
    <div>
      <div className="flex flex-wrap gap-0 border-b border-border-default">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActive(tab.id)}
            className={`px-4 py-2 text-[13px] font-medium border-b-2 transition-all duration-150 ${
              active === tab.id
                ? "border-text-primary text-text-primary"
                : "border-transparent text-text-muted hover:text-text-secondary"
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>
      <div className="mt-4">
        {children(active!)}
      </div>
    </div>
  );
}
