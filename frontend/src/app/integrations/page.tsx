"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { DashboardLayout } from "@/components/DashboardLayout";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { api } from "@/lib/api";

type IntegrationStatus = "connected" | "not_connected" | "coming_soon";

interface IntegrationItem {
  id: string;
  name: string;
  desc: string;
  status: IntegrationStatus;
  canConnect: boolean;
}

const statusLabels: Record<IntegrationStatus, { label: string; variant: "success" | "danger" | "default" }> = {
  connected: { label: "Connected", variant: "success" },
  not_connected: { label: "Not Connected", variant: "danger" },
  coming_soon: { label: "Coming Soon", variant: "default" },
};

export default function IntegrationsPage() {
  const { user, loading } = useAuth();
  const router = useRouter();
  const [statuses, setStatuses] = useState<Record<string, boolean>>({});
  const [fetching, setFetching] = useState(true);

  const fetchStatuses = async () => {
    try {
      setFetching(true);
      const data = await api.get("/integrations/status");
      setStatuses(data);
    } catch (err) {
      console.error("Failed to fetch integration statuses:", err);
    } finally {
      setFetching(false);
    }
  };

  useEffect(() => {
    if (!loading && !user) {
      router.replace("/login");
      return;
    }
    if (user) {
      fetchStatuses();
    }
  }, [user, loading, router]);

  const handleConnect = (id: string) => {
    if (id === "google") {
      window.location.href = "/api/v1/integrations/gmail/auth";
    } else if (id === "drive" || id === "calendar" || id === "linkedin") {
      window.location.href = `/api/v1/integrations/${id}/auth`;
    } else {
      // GitHub or Slack
      alert(
        `${id.toUpperCase()} uses global environment credentials. To connect it, please configure GITHUB_TOKEN or SLACK_BOT_TOKEN in your backend .env file.`
      );
    }
  };

  const handleDisconnect = async (id: string) => {
    if (id === "github" || id === "slack") {
      alert(
        `${id.toUpperCase()} is configured globally via environment variables in the backend .env file. To disconnect it, please remove GITHUB_TOKEN or SLACK_BOT_TOKEN from your backend .env file and restart the backend.`
      );
      return;
    }
    const serviceMap: Record<string, string> = {
      google: "google",
      drive: "drive",
      calendar: "calendar",
      linkedin: "linkedin",
      github: "github",
      slack: "slack",
    };
    const backendService = serviceMap[id] || id;
    try {
      const res = await api.post(`/integrations/${backendService}/disconnect`);
      if (res && res.message) {
        alert(res.message);
      }
      await fetchStatuses();
    } catch (err: any) {
      alert(`Failed to disconnect: ${err.message}`);
    }
  };

  if (loading || !user) return null;

  const integrationsList: IntegrationItem[] = [
    {
      id: "google",
      name: "Google",
      desc: "Gmail, Drive, Calendar",
      status: statuses["google"] ? "connected" : "not_connected",
      canConnect: true,
    },
    {
      id: "github",
      name: "GitHub",
      desc: "Repositories, issues, PRs",
      status: statuses["github"] ? "connected" : "not_connected",
      canConnect: false,
    },
    {
      id: "slack",
      name: "Slack",
      desc: "Messages, channels, threads",
      status: statuses["slack"] ? "connected" : "not_connected",
      canConnect: false,
    },
    {
      id: "linkedin",
      name: "LinkedIn",
      desc: "Profile, jobs, network",
      status: statuses["linkedin"] ? "connected" : "not_connected",
      canConnect: true,
    },
    {
      id: "drive",
      name: "Drive",
      desc: "File storage and sync",
      status: statuses["drive"] ? "connected" : "not_connected",
      canConnect: true,
    },
    {
      id: "notion",
      name: "Notion",
      desc: "Docs, wikis, databases",
      status: "coming_soon",
      canConnect: false,
    },
    {
      id: "calendar",
      name: "Calendar",
      desc: "Events and scheduling",
      status: statuses["calendar"] ? "connected" : "not_connected",
      canConnect: true,
    },
  ];

  return (
    <DashboardLayout>
      <div className="p-6 space-y-6">
        <div>
          <h1 className="text-[24px] font-semibold text-text-primary">Integrations</h1>
          <p className="text-[14px] text-text-secondary mt-1">Connect your tools and services</p>
        </div>

        {fetching && Object.keys(statuses).length === 0 ? (
          <div className="flex items-center justify-center p-12">
            <div className="w-8 h-8 border-4 border-indigo-500 border-t-transparent rounded-full animate-spin"></div>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {integrationsList.map((int) => (
              <div key={int.name} className="rounded-[16px] border border-border-default bg-bg-surface p-6 space-y-4 flex flex-col justify-between">
                <div className="space-y-4">
                  <div className="flex items-start justify-between">
                    <div>
                      <h3 className="text-[14px] font-semibold text-text-primary">{int.name}</h3>
                      <p className="text-[13px] text-text-secondary mt-0.5">{int.desc}</p>
                    </div>
                    <Badge variant={statusLabels[int.status]?.variant || "default"}>
                      {statusLabels[int.status]?.label || int.status}
                    </Badge>
                  </div>
                </div>

                <div className="pt-2">
                  {int.status === "not_connected" && (
                    <Button
                      variant="secondary"
                      className="w-full"
                      onClick={() => handleConnect(int.id)}
                    >
                      Connect
                    </Button>
                  )}
                  {int.status === "connected" && (
                    <Button
                      variant="danger"
                      className="w-full"
                      onClick={() => handleDisconnect(int.id)}
                    >
                      Disconnect
                    </Button>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}
