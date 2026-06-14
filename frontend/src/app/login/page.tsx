"use client";
import Image from "next/image";

import { useState, useEffect, FormEvent } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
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

  const inputCls = "w-full rounded-[12px] px-4 py-3 text-[14px] text-text-primary placeholder-text-muted outline-none transition-all bg-bg-input";
  const inputStyle = { border: "1px solid var(--color-border-default)" };
  const inputFocus = (e: React.FocusEvent<HTMLInputElement>) => {
    e.target.style.borderColor = "rgba(99,102,241,0.6)";
    e.target.style.boxShadow = "0 0 0 3px rgba(99,102,241,0.12)";
  };
  const inputBlur = (e: React.FocusEvent<HTMLInputElement>) => {
    e.target.style.borderColor = "var(--color-border-default)";
    e.target.style.boxShadow = "none";
  };

  return (
    <div className="min-h-screen flex items-center justify-center px-4">
      {/* Glow orb */}
      <div className="fixed top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] rounded-full pointer-events-none"
        style={{ background: "radial-gradient(ellipse, rgba(99,102,241,0.12) 0%, transparent 70%)" }} />

      <div className="w-full max-w-[380px] animate-slide-up">
        {/* Card */}
        <div className="rounded-[20px] p-8 space-y-6"
          style={{ background: "rgba(13,13,26,0.9)", border: "1px solid rgba(255,255,255,0.08)", backdropFilter: "blur(20px)", boxShadow: "0 40px 80px rgba(0,0,0,0.6)" }}>

          {/* Logo */}
          <div className="text-center space-y-3">
            <div className="mx-auto w-20 h-20 rounded-[20px] overflow-hidden flex items-center justify-center animate-pulse-glow"
              style={{ background: "rgba(10,20,60,0.8)", border: "1px solid rgba(99,102,241,0.3)" }}>
              <Image src="/logo.png" alt="AI OS" width={80} height={80} className="object-contain" style={{ mixBlendMode: "screen" }} />
            </div>
            <div>
              <h1 className="text-[24px] font-bold gradient-text">AI OS</h1>
              <p className="text-[13px] text-text-muted mt-1">Autonomous Personal & Business OS</p>
            </div>
          </div>

          {/* Error */}
          {error && (
            <div className="rounded-[10px] p-3 text-[13px] animate-slide-up"
              style={{ background: "rgba(248,113,113,0.1)", border: "1px solid rgba(248,113,113,0.3)", color: "#f87171" }}>
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-[12px] text-text-muted mb-1.5 uppercase tracking-wider">Username</label>
              <input type="text" value={username} onChange={e => setUsername(e.target.value)}
                required placeholder="Enter your username"
                className={inputCls} style={inputStyle} onFocus={inputFocus} onBlur={inputBlur} />
            </div>
            <div>
              <label className="block text-[12px] text-text-muted mb-1.5 uppercase tracking-wider">Password</label>
              <input type="password" value={password} onChange={e => setPassword(e.target.value)}
                required placeholder="Enter your password"
                className={inputCls} style={inputStyle} onFocus={inputFocus} onBlur={inputBlur} />
            </div>

            <div className="flex gap-3 pt-1">
              <button type="submit" disabled={busy} className="flex-1 py-3 rounded-[12px] text-[14px] font-semibold btn-accent">
                {busy ? <span className="inline-flex items-center gap-2"><span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin-slow" />Signing in...</span> : "Sign In"}
              </button>
              <button type="button" onClick={handleDemo} disabled={busy}
                className="px-4 py-3 rounded-[12px] text-[13px] font-medium transition-all hover:bg-bg-hover"
                style={{ border: "1px solid var(--color-border-hover)", color: "var(--color-text-secondary)" }}>
                Demo
              </button>
            </div>
          </form>

          <p className="text-center text-[13px] text-text-muted">
            Don&apos;t have an account?{" "}
            <Link href="/register" className="font-medium hover:underline" style={{ color: "#818cf8" }}>Create one</Link>
          </p>
        </div>
      </div>
    </div>
  );
}
