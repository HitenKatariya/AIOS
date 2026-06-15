"use client";

import { useEffect, useState, useRef } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { api } from "@/lib/api";
import { DashboardLayout } from "@/components/DashboardLayout";

export default function IntegrationsCallbackPage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const service = searchParams.get("service");
  const state = searchParams.get("state");
  const [status, setStatus] = useState<"loading" | "success" | "error">("loading");
  const [errorMsg, setErrorMsg] = useState("");
  const calledRef = useRef(false);

  useEffect(() => {
    if (!service || !state) {
      setStatus("error");
      setErrorMsg("Missing query parameters (service or state).");
      return;
    }

    if (calledRef.current) return;
    calledRef.current = true;

    const claimIntegration = async () => {
      try {
        console.log(`Claiming integration for service: ${service}, state: ${state}`);
        // Claim the token with backend POST API
        await api.post(`/integrations/${service}/claim`, { state }, false);
        setStatus("success");
        setTimeout(() => {
          router.push("/integrations");
        }, 1500);
      } catch (err: any) {
        console.error("Error claiming integration:", err);
        setStatus("error");
        setErrorMsg(err.message || "An error occurred while linking integration.");
      }
    };

    claimIntegration();
  }, [service, state, router]);

  return (
    <DashboardLayout>
      <div className="flex flex-col items-center justify-center min-h-[60vh] text-center p-6 space-y-6">
        {status === "loading" && (
          <div className="space-y-4">
            <div className="w-12 h-12 border-4 border-indigo-500 border-t-transparent rounded-full animate-spin mx-auto"></div>
            <h2 className="text-xl font-semibold text-text-primary">
              Connecting your {service ? service.toUpperCase() : "Google"} integration...
            </h2>
            <p className="text-sm text-text-secondary">Please wait while we secure your connection credentials.</p>
          </div>
        )}

        {status === "success" && (
          <div className="space-y-4">
            <div className="w-12 h-12 bg-green-500/20 text-green-500 rounded-full flex items-center justify-center mx-auto text-2xl font-bold">
              ✓
            </div>
            <h2 className="text-xl font-semibold text-text-primary">Integration Connected!</h2>
            <p className="text-sm text-text-secondary">Redirecting you back to integrations dashboard...</p>
          </div>
        )}

        {status === "error" && (
          <div className="space-y-4 max-w-md">
            <div className="w-12 h-12 bg-red-500/20 text-red-500 rounded-full flex items-center justify-center mx-auto text-2xl font-bold">
              ✕
            </div>
            <h2 className="text-xl font-semibold text-text-primary">Connection Failed</h2>
            <p className="text-sm text-red-400">{errorMsg}</p>
            <button
              onClick={() => router.push("/integrations")}
              className="mt-4 px-4 py-2 bg-indigo-600 text-white rounded-md text-sm hover:bg-indigo-700 transition"
            >
              Back to Integrations
            </button>
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
