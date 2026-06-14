"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { DashboardLayout } from "@/components/DashboardLayout";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";

type IntegrationStatus = "connected" | "not_connected" | "syncing" | "coming_soon";

const integrations: { name: string; desc: string; status: IntegrationStatus }[] = [
  { name: "Google", desc: "Gmail, Drive, Calendar", status: "not_connected" },
  { name: "GitHub", desc: "Repositories, issues, PRs", status: "not_connected" },
  { name: "Slack", desc: "Messages, channels, threads", status: "not_connected" },
  { name: "LinkedIn", desc: "Profile, jobs, network", status: "not_connected" },
  { name: "Drive", desc: "File storage and sync", status: "not_connected" },
  { name: "Notion", desc: "Docs, wikis, databases", status: "coming_soon" },
  { name: "Calendar", desc: "Events and scheduling", status: "not_connected" },
];

const statusLabels: Record<string, { label: string; variant: "success" | "danger" | "warning" | "default" }> = {
  connected: { label: "Connected", variant: "success" },
  not_connected: { label: "Not Connected", variant: "danger" },
  syncing: { label: "Syncing", variant: "warning" },
  coming_soon: { label: "Coming Soon", variant: "default" },
};

export default function IntegrationsPage() {
  const { user, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && !user) router.replace("/login");
  }, [user, loading, router]);

  if (loading || !user) return null;

  return (
    <DashboardLayout>
      <div className="p-6 space-y-6">
        <div>
          <h1 className="text-[24px] font-semibold text-text-primary">Integrations</h1>
          <p className="text-[14px] text-text-secondary mt-1">Connect your tools and services</p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {integrations.map((int) => (
            <div key={int.name} className="rounded-[16px] border border-border-default bg-bg-surface p-6 space-y-4">
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="text-[14px] font-semibold text-text-primary">{int.name}</h3>
                  <p className="text-[13px] text-text-secondary mt-0.5">{int.desc}</p>
                </div>
                <Badge variant={statusLabels[int.status]?.variant || "default"}>{statusLabels[int.status]?.label || int.status}</Badge>
              </div>
              {int.status === "not_connected" && (
                <Button variant="secondary" className="w-full">Connect</Button>
              )}
              {int.status === "connected" && (
                <Button variant="danger" className="w-full">Disconnect</Button>
              )}
            </div>
          ))}
        </div>
      </div>
    </DashboardLayout>
  );
}
