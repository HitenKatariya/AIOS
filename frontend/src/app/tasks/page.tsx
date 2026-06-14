"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { DashboardLayout } from "@/components/DashboardLayout";
import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/ui/EmptyState";

export default function TasksPage() {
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
            <h1 className="text-[24px] font-semibold text-text-primary">Tasks</h1>
            <p className="text-[14px] text-text-secondary mt-1">Track and manage your to-dos</p>
          </div>
          <Button variant="primary">New Task</Button>
        </div>

        <EmptyState title="No tasks yet" description="Create a task or ask an agent to generate one." />
      </div>
    </DashboardLayout>
  );
}
