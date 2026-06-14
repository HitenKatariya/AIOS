"use client";
import Image from "next/image";

import { useState, useEffect, FormEvent } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { LampContainer } from "@/components/LampContainer";
import Link from "next/link";

export default function LoginPage() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const { user, loading, login } = useAuth();
  const router = useRouter();

  useEffect(() => { if (!loading && user) router.replace("/dashboard"); }, [user, loading, router]);
  if (loading) return null;
  if (user) return null;

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(""); setBusy(true);
    try { await login(username, password); router.push("/dashboard"); }
    catch (err: any) { setError(err.message || "Login failed"); }
    finally { setBusy(false); }
  };

  const handleDemo = async () => {
    setError(""); setBusy(true);
    try { await login("demo", "demo123"); router.push("/dashboard"); }
    catch (err: any) { setError(err.message || "Demo login failed"); setBusy(false); }
  };

  const inputFocus = (e: React.FocusEvent<HTMLInputElement>) => {
    e.target.style.borderColor = "rgba(99,102,241,0.7)";
    e.target.style.boxShadow = "0 0 0 3px rgba(99,102,241,0.15)";
  };
  const inputBlur = (e: React.FocusEvent<HTMLInputElement>) => {
    e.target.style.borderColor = "rgba(255,255,255,0.08)";
    e.target.style.boxShadow = "none";
  };

  const inputCls = "w-full rounded-[12px] px-4 py-3 text-[14px] text-white placeholder-[#44445a] outline-none transition-all";
  const inputStyle: React.CSSProperties = {
    background: "rgba(255,255,255,0.04)",
    border: "1px solid rgba(255,255,255,0.08)",
  };

  return (
    <LampContainer>
      {/* ── Hero headline above card ── */}
      <div className="text-center mb-8 space-y-3">
        <div className="flex items-center justify-center gap-3 mb-4">
          <div
            className="w-14 h-14 rounded-[16px] overflow-hidden flex items-center justify-center"
            style={{ background: "rgba(5,15,60,0.9)", border: "1px solid rgba(99,102,241,0.4)" }}
          >
            <Image
              src="/logo.png" alt="AI OS" width={56} height={56}
              className="object-contain" style={{ mixBlendMode: "screen" }}
            />
          </div>
        </div>
        <h1 className="text-[40px] sm:text-[52px] font-bold leading-none">
          <span style={{
            background: "linear-gradient(135deg,#c7d2fe,#818cf8,#6366f1)",
            WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent",
          }}>
            AI OS
          </span>
        </h1>
        <p className="text-[15px]" style={{ color: "#8888aa" }}>
          Your Autonomous Personal & Business Operating System
        </p>
        {/* Feature badges */}
        <div className="flex items-center justify-center gap-2 flex-wrap pt-1">
          {["Live Web Search", "Persistent Memory", "Multi-Agent AI"].map(f => (
            <span key={f} className="px-2.5 py-1 rounded-full text-[11px] font-medium"
              style={{ background: "rgba(99,102,241,0.12)", border: "1px solid rgba(99,102,241,0.3)", color: "#818cf8" }}>
              ✦ {f}
            </span>
          ))}
        </div>
      </div>

      {/* ── Login Card ── */}
      <div
        className="w-full max-w-[380px]"
        style={{
          background: "rgba(13,13,26,0.85)",
          border: "1px solid rgba(99,102,241,0.25)",
          borderRadius: "20px",
          backdropFilter: "blur(24px)",
          boxShadow: "0 32px 80px rgba(0,0,0,0.7), 0 0 40px rgba(99,102,241,0.08)",
          padding: "32px",
        }}
      >
        {error && (
          <div className="rounded-[10px] p-3 text-[13px] mb-4"
            style={{ background: "rgba(248,113,113,0.1)", border: "1px solid rgba(248,113,113,0.3)", color: "#f87171" }}>
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-[11px] font-semibold mb-1.5 uppercase tracking-widest" style={{ color: "#44445a" }}>
              Username
            </label>
            <input type="text" value={username} onChange={e => setUsername(e.target.value)}
              required placeholder="Enter your username"
              className={inputCls} style={inputStyle} onFocus={inputFocus} onBlur={inputBlur} />
          </div>
          <div>
            <label className="block text-[11px] font-semibold mb-1.5 uppercase tracking-widest" style={{ color: "#44445a" }}>
              Password
            </label>
            <input type="password" value={password} onChange={e => setPassword(e.target.value)}
              required placeholder="Enter your password"
              className={inputCls} style={inputStyle} onFocus={inputFocus} onBlur={inputBlur} />
          </div>

          <div className="flex gap-3 pt-2">
            <button type="submit" disabled={busy}
              className="flex-1 py-3 rounded-[12px] text-[14px] font-semibold transition-all flex items-center justify-center gap-2"
              style={{ background: "linear-gradient(135deg,#6366f1,#818cf8)", color: "white" }}
              onMouseEnter={e => { (e.currentTarget as HTMLElement).style.boxShadow = "0 0 24px rgba(99,102,241,0.5)"; }}
              onMouseLeave={e => { (e.currentTarget as HTMLElement).style.boxShadow = "none"; }}>
              {busy
                ? <><span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />Signing in...</>
                : "Sign In →"}
            </button>
            <button type="button" onClick={handleDemo} disabled={busy}
              className="px-4 py-3 rounded-[12px] text-[13px] font-medium transition-all"
              style={{ border: "1px solid rgba(255,255,255,0.12)", color: "#8888aa" }}
              onMouseEnter={e => { (e.currentTarget as HTMLElement).style.background = "rgba(255,255,255,0.05)"; }}
              onMouseLeave={e => { (e.currentTarget as HTMLElement).style.background = "transparent"; }}>
              Demo
            </button>
          </div>
        </form>

        <p className="text-center text-[13px] mt-5" style={{ color: "#44445a" }}>
          Don&apos;t have an account?{" "}
          <Link href="/register" className="font-medium hover:underline" style={{ color: "#818cf8" }}>
            Create one
          </Link>
        </p>
      </div>

      {/* ── Bottom feature strip ── */}
      <div className="flex items-center justify-center gap-8 mt-10 flex-wrap">
        {[
          { icon: "◈", label: "Responsive Design", desc: "Works on all devices" },
          { icon: "◆", label: "SEO Friendly", desc: "Clean, optimised structure" },
          { icon: "◎", label: "Interactive", desc: "Dynamic animations & AI" },
        ].map(f => (
          <div key={f.label} className="flex flex-col items-center text-center gap-1">
            <span className="text-[20px]" style={{ color: "#6366f1" }}>{f.icon}</span>
            <div className="text-[12px] font-semibold" style={{ color: "#c7d2fe" }}>{f.label}</div>
            <div className="text-[11px]" style={{ color: "#44445a" }}>{f.desc}</div>
          </div>
        ))}
      </div>
    </LampContainer>
  );
}
