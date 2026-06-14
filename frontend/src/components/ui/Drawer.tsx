"use client";

import { useEffect, useCallback } from "react";

interface DrawerProps {
  open: boolean;
  onClose: () => void;
  title: string;
  children: React.ReactNode;
}

export function Drawer({ open, onClose, title, children }: DrawerProps) {
  const handleKey = useCallback((e: KeyboardEvent) => {
    if (e.key === "Escape") onClose();
  }, [onClose]);

  useEffect(() => {
    if (open) document.addEventListener("keydown", handleKey);
    return () => document.removeEventListener("keydown", handleKey);
  }, [open, handleKey]);

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50">
      <div className="absolute inset-0 bg-black/70" onClick={onClose} />
      <div className="absolute right-0 top-0 bottom-0 w-[400px] bg-bg-surface border-l border-border-default shadow-lg animate-slide-in">
        <div className="flex items-center justify-between p-6 border-b border-border-default">
          <h2 className="text-[18px] font-semibold text-text-primary">{title}</h2>
          <button
            onClick={onClose}
            className="text-text-muted hover:text-text-primary transition-colors text-[18px] leading-none"
          >
            ✕
          </button>
        </div>
        <div className="p-6 overflow-y-auto h-full pb-24">
          {children}
        </div>
      </div>
    </div>
  );
}
