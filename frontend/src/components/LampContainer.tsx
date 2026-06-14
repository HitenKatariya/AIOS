"use client";

import { motion } from "framer-motion";
import React from "react";

interface LampContainerProps {
  children: React.ReactNode;
  className?: string;
}

export function LampContainer({ children, className = "" }: LampContainerProps) {
  return (
    <div
      className={`relative flex min-h-screen flex-col items-center justify-center overflow-hidden w-full ${className}`}
      style={{ background: "#070711" }}
    >
      {/* ── Lamp beams ── */}
      <div className="relative flex w-full flex-1 scale-y-125 items-center justify-center isolate">

        {/* Left beam */}
        <motion.div
          initial={{ opacity: 0.4, width: "10rem" }}
          animate={{ opacity: 1, width: "22rem" }}
          transition={{ delay: 0.2, duration: 0.9, ease: "easeInOut" }}
          style={{
            backgroundImage:
              "conic-gradient(from 70deg at center top, #6366f1, transparent, transparent)",
            position: "absolute",
            right: "50%",
            height: "14rem",
            overflow: "visible",
          }}
        >
          {/* Edge masks to blend cleanly */}
          <div
            style={{
              position: "absolute", width: "100%", left: 0, height: "40%",
              bottom: 0, zIndex: 20,
              background: "linear-gradient(to top, #070711, transparent)",
            }}
          />
          <div
            style={{
              position: "absolute", width: "30%", height: "100%",
              left: 0, bottom: 0, zIndex: 20,
              background: "linear-gradient(to right, #070711, transparent)",
            }}
          />
        </motion.div>

        {/* Right beam */}
        <motion.div
          initial={{ opacity: 0.4, width: "10rem" }}
          animate={{ opacity: 1, width: "22rem" }}
          transition={{ delay: 0.2, duration: 0.9, ease: "easeInOut" }}
          style={{
            backgroundImage:
              "conic-gradient(from 290deg at center top, transparent, transparent, #6366f1)",
            position: "absolute",
            left: "50%",
            height: "14rem",
            overflow: "visible",
          }}
        >
          <div
            style={{
              position: "absolute", width: "30%", height: "100%",
              right: 0, bottom: 0, zIndex: 20,
              background: "linear-gradient(to left, #070711, transparent)",
            }}
          />
          <div
            style={{
              position: "absolute", width: "100%", right: 0, height: "40%",
              bottom: 0, zIndex: 20,
              background: "linear-gradient(to top, #070711, transparent)",
            }}
          />
        </motion.div>

        {/* Dark bg blur strip */}
        <div style={{
          position: "absolute", top: "50%", height: "12rem", width: "100%",
          transform: "translateY(3rem) scaleX(1.5)",
          background: "#070711", filter: "blur(16px)",
        }} />

        {/* Large glow orb */}
        <div style={{
          position: "absolute", top: "50%", zIndex: 50,
          height: "9rem", width: "22rem",
          transform: "translateY(-50%)",
          borderRadius: "9999px",
          background: "rgba(99,102,241,0.35)",
          filter: "blur(48px)",
        }} />

        {/* Small animated glow */}
        <motion.div
          initial={{ width: "5rem" }}
          animate={{ width: "12rem" }}
          transition={{ delay: 0.2, duration: 0.9, ease: "easeInOut" }}
          style={{
            position: "absolute", top: "50%", zIndex: 30,
            height: "9rem",
            transform: "translateY(-5.5rem)",
            borderRadius: "9999px",
            background: "rgba(129,140,248,0.5)",
            filter: "blur(24px)",
          }}
        />

        {/* Thin glowing line */}
        <motion.div
          initial={{ width: "10rem" }}
          animate={{ width: "22rem" }}
          transition={{ delay: 0.2, duration: 0.9, ease: "easeInOut" }}
          style={{
            position: "absolute", top: "50%", zIndex: 50,
            height: "2px",
            transform: "translateY(-7.5rem)",
            background: "linear-gradient(90deg, transparent, #818cf8, transparent)",
            boxShadow: "0 0 12px 2px rgba(129,140,248,0.8)",
          }}
        />

        {/* Top mask to hide top of beams */}
        <div style={{
          position: "absolute", top: 0, left: 0, right: 0,
          zIndex: 40, height: "45%",
          background: "#070711",
        }} />
      </div>

      {/* ── Content ── */}
      <motion.div
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.5, duration: 0.6, ease: "easeOut" }}
        style={{
          position: "relative",
          zIndex: 50,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          marginTop: "-14rem",
          paddingLeft: "1.25rem",
          paddingRight: "1.25rem",
        }}
      >
        {children}
      </motion.div>
    </div>
  );
}
