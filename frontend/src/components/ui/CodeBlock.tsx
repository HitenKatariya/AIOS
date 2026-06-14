"use client";

import { useState } from "react";

interface CodeBlockProps {
  children: string;
  label?: string;
}

export function CodeBlock({ children, label }: CodeBlockProps) {
  const [copied, setCopied] = useState(false);

  const copy = async () => {
    await navigator.clipboard.writeText(children);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  return (
    <div className="rounded-[8px] bg-bg-input border border-border-default overflow-hidden">
      {label && (
        <div className="flex items-center justify-between px-[14px] py-[8px] border-b border-border-default">
          <span className="text-[12px] text-text-muted font-mono">{label}</span>
        </div>
      )}
      <div className="relative group">
        <pre className="overflow-x-auto p-[14px] text-[12px] leading-relaxed font-mono text-text-primary">
          <code>{children}</code>
        </pre>
        <button
          onClick={copy}
          className="absolute top-2 right-2 px-2 py-1 text-[11px] rounded-[6px] bg-transparent text-text-muted hover:text-text-primary hover:bg-bg-hover transition-all duration-150 opacity-0 group-hover:opacity-100"
        >
          {copied ? "Copied" : "Copy"}
        </button>
      </div>
    </div>
  );
}
