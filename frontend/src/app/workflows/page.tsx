"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { DashboardLayout } from "@/components/DashboardLayout";
import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/ui/EmptyState";

export default function WorkflowsPage() {
  const { user, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && !user) router.replace("/login");
  }, [user, loading, router]);

  if (loading || !user) return null;

  return (
    <DashboardLayout>
      <div className="p-6 space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-[24px] font-semibold text-text-primary">Workflow Builder</h1>
            <p className="text-[14px] text-text-secondary mt-1">Automate multi-step processes like Zapier</p>
          </div>
          <Button variant="primary">New Workflow</Button>
        </div>

        <div className="rounded-[16px] border border-border-default bg-bg-surface p-6">
          <div className="flex items-center justify-center gap-2 text-[13px] text-text-secondary py-8">
            <span className="px-3 py-1.5 rounded-[8px] bg-bg-input border border-border-default">Trigger</span>
            <span className="text-text-muted">↓</span>
            <span className="px-3 py-1.5 rounded-[8px] bg-bg-input border border-border-default">Action</span>
            <span className="text-text-muted">↓</span>
            <span className="px-3 py-1.5 rounded-[8px] bg-bg-input border border-border-default">Agent</span>
            <span className="text-text-muted">↓</span>
            <span className="px-3 py-1.5 rounded-[8px] bg-bg-input border border-border-default">Output</span>
          </div>
          <p className="text-center text-[12px] text-text-muted">Drag and drop nodes to build your workflow</p>
        </div>

        <div className="rounded-[16px] border border-border-default bg-bg-surface p-6 space-y-3">
          <h3 className="text-[14px] font-medium text-text-primary">Example: Email → Research → Slack</h3>
          <div className="flex items-center gap-2 text-[13px] text-text-secondary flex-wrap">
            <span className="px-2 py-1 rounded-[6px] bg-bg-input text-text-primary text-[12px] font-mono">New Email</span>
            <span className="text-text-muted">→</span>
            <span className="px-2 py-1 rounded-[6px] bg-bg-input text-text-primary text-[12px] font-mono">Research Agent</span>
            <span className="text-text-muted">→</span>
            <span className="px-2 py-1 rounded-[6px] bg-bg-input text-text-primary text-[12px] font-mono">Summarize</span>
            <span className="text-text-muted">→</span>
            <span className="px-2 py-1 rounded-[6px] bg-bg-input text-text-primary text-[12px] font-mono">Slack Message</span>
          </div>
        </div>

        <EmptyState title="No workflows yet" description="Create your first automation to get started." />
      </div>
    </DashboardLayout>
  );
}
