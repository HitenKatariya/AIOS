"use client";

import Image from "next/image";
import Link from "next/link";
import { motion } from "framer-motion";
import { useState, useEffect, FormEvent } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";

export default function LoginPage() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError]     = useState("");
  const [busy,  setBusy]      = useState(false);

  const { user, loading, login } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && user) router.replace("/dashboard");
  }, [user, loading, router]);

  if (loading || user) return null;

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(""); setBusy(true);
    try   { await login(username, password); router.push("/dashboard"); }
    catch (err: any) { setError(err.message || "Invalid credentials"); }
    finally { setBusy(false); }
  };

  const handleDemo = async () => {
    setError(""); setBusy(true);
    try   { await login("demo", "demo123"); router.push("/dashboard"); }
    catch (err: any) { setError(err.message || "Demo login failed"); setBusy(false); }
  };

  return (
    <div
      className="relative min-h-screen w-full overflow-hidden flex flex-col items-center justify-center"
      style={{ background: "#050509" }}
    >
      {/* ── Page-level radial atmosphere ── */}
      <div
        aria-hidden
        style={{
          position: "absolute",
          inset: 0,
          background:
            "radial-gradient(ellipse 70% 60% at 50% 20%, rgba(99,102,241,0.11) 0%, transparent 65%)",
          pointerEvents: "none",
          zIndex: 0,
        }}
      />

      {/* ── Content stack ── */}
      <div
        className="relative flex flex-col items-center w-full"
        style={{ zIndex: 10, padding: "2rem 1.25rem 3rem" }}
      >

        {/* ══════════════════════════════════════
            LOGO — light source hero
        ══════════════════════════════════════ */}
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, ease: "easeOut" }}
          className="relative flex flex-col items-center"
        >
          {/* Radial backlight — largest, widest, behind robot */}
          <div
            aria-hidden
            style={{
              position: "absolute",
              top: "-30px",
              left: "50%",
              transform: "translateX(-50%)",
              width: "500px",
              height: "280px",
              background:
                "radial-gradient(ellipse 70% 65% at 50% 42%, rgba(99,102,241,0.28) 0%, rgba(79,70,229,0.10) 55%, transparent 75%)",
              filter: "blur(4px)",
              pointerEvents: "none",
              zIndex: 0,
            }}
          />

          {/* Tight inner bloom — robot head area */}
          <div
            aria-hidden
            style={{
              position: "absolute",
              top: "0px",
              left: "50%",
              transform: "translateX(-50%)",
              width: "220px",
              height: "140px",
              background:
                "radial-gradient(ellipse 60% 55% at 50% 28%, rgba(129,140,248,0.38) 0%, transparent 70%)",
              filter: "blur(10px)",
              pointerEvents: "none",
              zIndex: 0,
            }}
          />

          {/* Logo — no container, no border, transparent PNG */}
          <div className="relative z-10 w-[220px] sm:w-[280px] lg:w-[340px]">
            <Image
              src="/logo.png"
              alt="AI OS — Autonomous Operating System"
              width={1536}
              height={1024}
              className="w-full h-auto object-contain select-none"
              priority
              draggable={false}
            />
          </div>

          {/* Soft downward beam — logo drip effect */}
          <motion.div
            aria-hidden
            initial={{ opacity: 0, scaleX: 0.3 }}
            animate={{ opacity: 1, scaleX: 1 }}
            transition={{ delay: 0.3, duration: 0.9, ease: "easeOut" }}
            style={{
              marginTop: "-6px",
              width: "min(380px, 65vw)",
              height: "22px",
              background:
                "radial-gradient(ellipse 75% 100% at 50% 0%, rgba(129,140,248,0.38) 0%, rgba(99,102,241,0.10) 60%, transparent 100%)",
              filter: "blur(8px)",
              borderRadius: "50%",
              flexShrink: 0,
              pointerEvents: "none",
              zIndex: 0,
            }}
          />
        </motion.div>

        {/* ── Spacing ── */}
        <div className="h-7 sm:h-9" />

        {/* ══════════════════════════════════════
            LOGIN CARD
        ══════════════════════════════════════ */}
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.35, duration: 0.65, ease: "easeOut" }}
          className="w-full max-w-[400px] sm:max-w-[420px]"
          style={{
            background: "rgba(8, 8, 20, 0.84)",
            border: "1px solid rgba(99,102,241,0.14)",
            borderRadius: "24px",
            backdropFilter: "blur(40px)",
            WebkitBackdropFilter: "blur(40px)",
            boxShadow: [
              "0 48px 120px rgba(0,0,0,0.9)",
              "0 0 0 1px rgba(255,255,255,0.035) inset",
              "0 1px 0 rgba(255,255,255,0.07) inset",
              "0 0 60px rgba(99,102,241,0.04)",
            ].join(", "),
            padding: "36px",
          }}
        >
          {/* Error */}
          {error && (
            <div
              className="flex items-center gap-2 rounded-[12px] px-4 py-3 text-[13px] mb-5"
              style={{
                background: "rgba(248,113,113,0.07)",
                border: "1px solid rgba(248,113,113,0.18)",
                color: "#fca5a5",
              }}
            >
              <span>⚠</span> {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-5">
            {/* Username */}
            <div>
              <label
                className="block mb-2 text-[10px] font-bold uppercase tracking-[0.14em]"
                style={{ color: "#28284a" }}
              >
                Username
              </label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
                autoComplete="username"
                placeholder="Enter your username"
                className="input-dark w-full rounded-[13px] px-4 py-3 text-[14px] outline-none"
              />
            </div>

            {/* Password */}
            <div>
              <label
                className="block mb-2 text-[10px] font-bold uppercase tracking-[0.14em]"
                style={{ color: "#28284a" }}
              >
                Password
              </label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                autoComplete="current-password"
                placeholder="••••••••••"
                className="input-dark w-full rounded-[13px] px-4 py-3 text-[14px] outline-none"
              />
            </div>

            {/* Buttons */}
            <div className="flex gap-3 pt-1">
              <button
                type="submit"
                disabled={busy}
                className="flex-1 py-[13px] rounded-[13px] text-[14px] font-bold btn-accent flex items-center justify-center gap-2"
              >
                {busy ? (
                  <>
                    <span className="w-4 h-4 border-2 border-white/25 border-t-white rounded-full animate-spin-slow" />
                    Signing in…
                  </>
                ) : (
                  "Sign in →"
                )}
              </button>
              <button
                type="button"
                onClick={handleDemo}
                disabled={busy}
                className="px-5 py-[13px] rounded-[13px] text-[13px] font-semibold btn-ghost"
              >
                Demo
              </button>
            </div>
          </form>

          {/* Divider */}
          <div className="divider my-5" />

          {/* Register */}
          <p className="text-center text-[13px]" style={{ color: "#28284a" }}>
            No account?{" "}
            <Link
              href="/register"
              className="font-semibold transition-colors duration-150"
              style={{ color: "#818cf8" }}
              onMouseEnter={(e) =>
                ((e.currentTarget as HTMLAnchorElement).style.color = "#c7d2fe")
              }
              onMouseLeave={(e) =>
                ((e.currentTarget as HTMLAnchorElement).style.color = "#818cf8")
              }
            >
              Create account
            </Link>
          </p>
        </motion.div>
      </div>
    </div>
  );
}
