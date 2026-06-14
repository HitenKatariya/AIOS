"use client";

import { motion } from "framer-motion";
import React from "react";

interface LampContainerProps {
  children: React.ReactNode;
  className?: string;
}

/**
 * LampContainer — atmospheric dark wrapper.
 * All logo-specific glow is handled in the caller (login page)
 * so it stays perfectly aligned with the actual logo element.
 * This component only provides the page-level atmosphere.
 */
export function LampContainer({ children, className = "" }: LampContainerProps) {
  return (
    <div
      className={`relative min-h-screen w-full overflow-hidden flex flex-col items-center ${className}`}
      style={{ background: "#050509" }}
    >
      {/* ── Page-level atmospheric radial — very large, very subtle ── */}
      <div
        aria-hidden
        style={{
          position: "absolute",
          top: 0,
          left: "50%",
          transform: "translateX(-50%)",
          width: "140vw",
          height: "80vh",
          background:
            "radial-gradient(ellipse 55% 55% at 50% 0%, rgba(99,102,241,0.13) 0%, transparent 70%)",
          pointerEvents: "none",
          zIndex: 1,
        }}
      />

      {/* ── Content ── */}
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3, duration: 0.8, ease: "easeOut" }}
        className="relative w-full flex flex-col items-center"
        style={{
          zIndex: 10,
          paddingTop: "9vh",
          paddingBottom: "5rem",
          paddingLeft: "1.25rem",
          paddingRight: "1.25rem",
        }}
      >
        {children}
      </motion.div>
    </div>
  );
}
