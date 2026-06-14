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

  const inputCls = "input-dark w-full rounded-[12px] px-4 py-3 text-[14px] outline-none";

  return (
    <LampContainer>
      {/* ── Hero headline above card ── */}
      <div className="text-center mb-8 space-y-3">
        <div className="flex items-center justify-center gap-3 mb-5">
          <div
            className="w-16 h-16 rounded-[18px] overflow-hidden flex items-center justify-center"
            style={{
              background: "linear-gradient(135deg, rgba(5,5,30,0.95), rgba(15,15,50,0.95))",
              border: "1px solid rgba(99,102,241,0.5)",
              boxShadow: "0 0 30px rgba(99,102,241,0.2), inset 0 1px 0 rgba(255,255,255,0.05)",
            }}
          >
            <Image src="/logo.png" alt="AI OS" width={56} height={56} className="object-contain" style={{ mixBlendMode: "screen" }} />
          </div>
        </div>
        <h1 className="text-[48px] sm:text-[58px] font-black leading-none tracking-tight">
          <span style={{ background: "linear-gradient(135deg,#e0e7ff,#a5b4fc,#818cf8)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>
            AI OS
          </span>
        </h1>
        <p className="text-[14px] font-medium" style={{ color: "#6060a0" }}>
          Your Autonomous Personal & Business Operating System
        </p>
        <div className="flex items-center justify-center gap-2 flex-wrap pt-2">
          {["Live Web Search", "Persistent Memory", "Multi-Agent AI"].map(f => (
            <span key={f} className="agent-chip">✦ {f}</span>
          ))}
        </div>
      </div>

      {/* ── Login Card ── */}
      <div
        className="w-full max-w-[400px]"
        style={{
          background: "rgba(9,9,22,0.88)",
          border: "1px solid rgba(99,102,241,0.2)",
          borderRadius: "22px",
          backdropFilter: "blur(32px)",
          boxShadow: "0 40px 100px rgba(0,0,0,0.8), 0 0 0 1px rgba(255,255,255,0.03) inset, 0 0 60px rgba(99,102,241,0.05)",
          padding: "36px",
        }}
      >
        {error && (
          <div className="rounded-[10px] p-3 text-[13px] mb-5 flex items-center gap-2"
            style={{ background: "rgba(248,113,113,0.08)", border: "1px solid rgba(248,113,113,0.25)", color: "#f87171" }}>
            <span>⚠</span> {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-[11px] font-bold mb-2 uppercase tracking-[0.1em]" style={{ color: "#35355a" }}>
              Username
            </label>
            <input
              type="text" value={username} onChange={e => setUsername(e.target.value)}
              required placeholder="Enter your username"
              className={inputCls}
            />
          </div>
          <div>
            <label className="block text-[11px] font-bold mb-2 uppercase tracking-[0.1em]" style={{ color: "#35355a" }}>
              Password
            </label>
            <input
              type="password" value={password} onChange={e => setPassword(e.target.value)}
              required placeholder="••••••••"
              className={inputCls}
            />
          </div>

          <div className="flex gap-3 pt-3">
            <button type="submit" disabled={busy}
              className="flex-1 py-3 rounded-[13px] text-[14px] font-bold btn-accent flex items-center justify-center gap-2">
              {busy
                ? <><span className="w-4 h-4 border-2 border-white/25 border-t-white rounded-full animate-spin-slow" />Signing in...</>
                : "Sign In →"}
            </button>
            <button type="button" onClick={handleDemo} disabled={busy}
              className="px-5 py-3 rounded-[13px] text-[13px] font-medium btn-ghost">
              Demo
            </button>
          </div>
        </form>

        <div className="divider my-5" />

        <p className="text-center text-[13px]" style={{ color: "#35355a" }}>
          Don&apos;t have an account?{" "}
          <Link href="/register" className="font-semibold transition-colors" style={{ color: "#818cf8" }}
            onMouseEnter={e => { (e.currentTarget as HTMLAnchorElement).style.color = "#c7d2fe"; }}
            onMouseLeave={e => { (e.currentTarget as HTMLAnchorElement).style.color = "#818cf8"; }}>
            Create one
          </Link>
        </p>
      </div>
    </LampContainer>
  );
}
