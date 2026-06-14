"use client";
import Image from "next/image";

import { useState, useEffect, FormEvent } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import Link from "next/link";

export default function RegisterPage() {
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const { user, loading, register } = useAuth();
  const router = useRouter();

  useEffect(() => { if (!loading && user) router.replace("/dashboard"); }, [user, loading, router]);
  if (loading) return null;
  if (user) return null;

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(""); setBusy(true);
    try { await register(username, email, password); router.push("/dashboard"); }
    catch (err: any) { setError(err.message || "Registration failed"); }
    finally { setBusy(false); }
  };

  const inputCls = "w-full rounded-[12px] px-4 py-3 text-[14px] text-text-primary placeholder-text-muted outline-none transition-all bg-bg-input";
  const inputStyle = { border: "1px solid var(--color-border-default)" };
  const inputFocus = (e: any) => { e.target.style.borderColor = "rgba(99,102,241,0.6)"; e.target.style.boxShadow = "0 0 0 3px rgba(99,102,241,0.12)"; };
  const inputBlur = (e: any) => { e.target.style.borderColor = "var(--color-border-default)"; e.target.style.boxShadow = "none"; };

  return (
    <div className="min-h-screen flex items-center justify-center px-4">
      <div className="fixed top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] rounded-full pointer-events-none"
        style={{ background: "radial-gradient(ellipse, rgba(99,102,241,0.12) 0%, transparent 70%)" }} />

      <div className="w-full max-w-[400px] animate-slide-up">
        <div className="rounded-[20px] p-8 space-y-6"
          style={{ background: "rgba(13,13,26,0.9)", border: "1px solid rgba(255,255,255,0.08)", backdropFilter: "blur(20px)", boxShadow: "0 40px 80px rgba(0,0,0,0.6)" }}>

          <div className="text-center space-y-3">
            <div className="mx-auto w-20 h-20 rounded-[20px] overflow-hidden flex items-center justify-center animate-pulse-glow"
              style={{ background: "rgba(10,20,60,0.8)", border: "1px solid rgba(99,102,241,0.3)" }}>
              <Image src="/logo.png" alt="AI OS" width={80} height={80} className="object-contain" style={{ mixBlendMode: "screen" }} />
            </div>
            <div>
              <h1 className="text-[24px] font-bold gradient-text">Create Account</h1>
              <p className="text-[13px] text-text-muted mt-1">Join your autonomous AI OS</p>
            </div>
          </div>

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
                required placeholder="Choose a username"
                className={inputCls} style={inputStyle} onFocus={inputFocus} onBlur={inputBlur} />
            </div>
            <div>
              <label className="block text-[12px] text-text-muted mb-1.5 uppercase tracking-wider">Email</label>
              <input type="email" value={email} onChange={e => setEmail(e.target.value)}
                required placeholder="you@example.com"
                className={inputCls} style={inputStyle} onFocus={inputFocus} onBlur={inputBlur} />
            </div>
            <div>
              <label className="block text-[12px] text-text-muted mb-1.5 uppercase tracking-wider">Password</label>
              <input type="password" value={password} onChange={e => setPassword(e.target.value)}
                required minLength={6} placeholder="At least 6 characters"
                className={inputCls} style={inputStyle} onFocus={inputFocus} onBlur={inputBlur} />
            </div>
            <button type="submit" disabled={busy} className="w-full py-3 rounded-[12px] text-[14px] font-semibold btn-accent mt-2">
              {busy ? <span className="inline-flex items-center justify-center gap-2"><span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin-slow" />Creating account...</span> : "Create Account"}
            </button>
          </form>

          <p className="text-center text-[13px] text-text-muted">
            Already have an account?{" "}
            <Link href="/login" className="font-medium hover:underline" style={{ color: "#818cf8" }}>Sign in</Link>
          </p>
        </div>
      </div>
    </div>
  );
}
