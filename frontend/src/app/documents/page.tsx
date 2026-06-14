"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { DashboardLayout } from "@/components/DashboardLayout";
import { SectionTitle } from "@/components/ui/SectionTitle";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { Table } from "@/components/ui/Table";
import { EmptyState } from "@/components/ui/EmptyState";

const pipelineSteps = [
  { step: "Upload", desc: "PDF · DOCX · TXT · Images · Markdown" },
  { step: "Chunking", desc: "Split into semantic segments" },
  { step: "Embedding", desc: "Vectorize with sentence-transformers" },
  { step: "Vector DB", desc: "Store in Chroma for retrieval" },
  { step: "Available", desc: "Ready for AI queries" },
];

const docs: any[] = [];

const docColumns = [
  { key: "name", header: "Name", className: "w-full" },
  { key: "type", header: "Type", render: (d: any) => <Badge>{d.type || "unknown"}</Badge> },
  { key: "chunks", header: "Chunks", mono: true },
  { key: "created", header: "Uploaded", mono: true, render: (d: any) => d.created ? new Date(d.created).toLocaleDateString() : "-" },
];

export default function DocumentsPage() {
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
            <h1 className="text-[24px] font-semibold text-text-primary">Documents</h1>
            <p className="text-[14px] text-text-secondary mt-1">Upload and manage knowledge sources</p>
          </div>
          <Button variant="primary">Upload</Button>
        </div>

        <div className="rounded-[16px] border border-border-default bg-bg-surface p-6">
          <SectionTitle>Pipeline</SectionTitle>
          <div className="flex items-center gap-1 mt-3 flex-wrap">
            {pipelineSteps.map((s, i) => (
              <div key={s.step} className="flex items-center gap-1">
                <div className="px-3 py-1.5 rounded-[8px] bg-bg-input border border-border-default text-[12px] text-text-secondary text-center min-w-[80px]">
                  <div className="font-medium text-text-primary">{s.step}</div>
                  <div className="text-[10px] text-text-muted mt-0.5 leading-tight">{s.desc}</div>
                </div>
                {i < pipelineSteps.length - 1 && <span className="text-text-muted text-[14px]">→</span>}
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-[16px] border border-border-default bg-bg-surface overflow-hidden">
          {docs.length > 0 ? (
            <Table columns={docColumns} data={docs} />
          ) : (
            <div className="p-6">
              <EmptyState title="No documents yet" description="Upload a PDF, DOCX, or Markdown file to get started." />
            </div>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
}
