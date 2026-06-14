"use client";

import { useEffect, useState, useRef } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { DashboardLayout } from "@/components/DashboardLayout";
import { SectionTitle } from "@/components/ui/SectionTitle";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { Table } from "@/components/ui/Table";
import { EmptyState } from "@/components/ui/EmptyState";
import { Modal } from "@/components/ui/Modal";
import { api } from "@/lib/api";

const pipelineSteps = [
  { step: "Upload", desc: "PDF · DOCX · TXT · Markdown" },
  { step: "Chunking", desc: "Split into semantic segments" },
  { step: "Embedding", desc: "Vectorize with sentence-transformers" },
  { step: "Vector DB", desc: "Store in Chroma for retrieval" },
  { step: "Available", desc: "Ready for AI queries" },
];

export default function DocumentsPage() {
  const { user, loading } = useAuth();
  const router = useRouter();
  
  const [documents, setDocuments] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isUploadOpen, setIsUploadOpen] = useState(false);
  const [uploadingFile, setUploadingFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadStep, setUploadStep] = useState(0); // 0 = idle, 1 = Upload, 2 = Chunking, 3 = Embedding, 4 = Vector DB, 5 = Available
  const [dragActive, setDragActive] = useState(false);
  
  const fileInputRef = useRef<HTMLInputElement>(null);

  const fetchDocuments = async () => {
    setIsLoading(true);
    try {
      const data = await api.get("/documents");
      setDocuments(data);
    } catch (err: any) {
      console.error("Failed to fetch documents:", err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (!loading && !user) router.replace("/login");
  }, [user, loading, router]);

  useEffect(() => {
    if (user) {
      fetchDocuments();
    }
  }, [user]);

  const handleDelete = async (docId: number) => {
    if (!confirm("Are you sure you want to delete this document? This will remove all its chunks from the vector database as well.")) return;
    try {
      await api.delete(`/documents/${docId}`);
      fetchDocuments();
    } catch (err: any) {
      alert(err.message || "Failed to delete document");
    }
  };

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setUploadingFile(e.dataTransfer.files[0]);
    }
  };

  const selectFile = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setUploadingFile(e.target.files[0]);
    }
  };

  const handleUploadSubmit = async () => {
    if (!uploadingFile) return;
    setIsUploading(true);
    setUploadStep(1); // 1 = Uploading
    
    // Smooth visual steps transitions
    let stepTimer1 = setTimeout(() => {
      setUploadStep(2); // 2 = Chunking
      let stepTimer2 = setTimeout(() => {
        setUploadStep(3); // 3 = Embedding
        let stepTimer3 = setTimeout(() => {
          setUploadStep(4); // 4 = Vector DB
        }, 1200);
      }, 800);
    }, 600);

    try {
      const formData = new FormData();
      formData.append("file", uploadingFile);
      
      await api.upload("/documents/upload", formData);
      
      // Clear timers and finish
      clearTimeout(stepTimer1);
      setUploadStep(5); // 5 = Available
      
      setTimeout(() => {
        setIsUploadOpen(false);
        setUploadingFile(null);
        setIsUploading(false);
        setUploadStep(0);
        fetchDocuments();
      }, 1500);
    } catch (err: any) {
      clearTimeout(stepTimer1);
      setIsUploading(false);
      setUploadStep(0);
      alert(err.message || "Failed to ingest document");
    }
  };

  // Determine styles for pipeline step visualizer
  const getStepClass = (stepIndex: number) => {
    const stepNum = stepIndex + 1;
    if (!isUploading) {
      return "bg-bg-input border-border-default text-text-secondary";
    }
    
    if (uploadStep > stepNum) {
      return "bg-success/10 border-success/30 text-success glow-sm";
    } else if (uploadStep === stepNum) {
      return "bg-accent/10 border-accent text-text-primary animate-pulse-glow";
    } else {
      return "bg-bg-input/20 border-border-default/40 text-text-muted opacity-40";
    }
  };

  if (loading || !user) return null;

  const docColumns = [
    { key: "filename", header: "Name", className: "w-full font-medium" },
    { 
      key: "content_type", 
      header: "Type", 
      render: (d: any) => {
        const ext = d.filename.split(".").pop()?.toUpperCase() || "TXT";
        const variant = ext === "PDF" ? "danger" : ext === "DOCX" ? "admin" : "success";
        return <Badge variant={variant}>{ext}</Badge>;
      } 
    },
    { key: "chunk_count", header: "Chunks", mono: true },
    { 
      key: "created_at", 
      header: "Uploaded", 
      mono: true, 
      render: (d: any) => d.created_at ? new Date(d.created_at).toLocaleDateString() : "-" 
    },
    {
      key: "actions",
      header: "",
      render: (d: any) => (
        <button
          onClick={() => handleDelete(d.id)}
          className="text-text-muted hover:text-danger hover:underline transition-colors px-2 py-1 text-[13px] font-medium"
        >
          Delete
        </button>
      )
    }
  ];

  return (
    <DashboardLayout>
      <div className="p-6 space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-[24px] font-semibold text-text-primary">Documents</h1>
            <p className="text-[14px] text-text-secondary mt-1">Upload and manage knowledge sources</p>
          </div>
          <Button variant="primary" onClick={() => setIsUploadOpen(true)}>Upload</Button>
        </div>

        {/* Ingestion Pipeline Progress */}
        <div className="rounded-[16px] border border-border-default bg-bg-surface p-6">
          <SectionTitle>Pipeline Status {isUploading && <span className="text-[13px] text-accent animate-pulse font-normal ml-2">(Processing Ingestion...)</span>}</SectionTitle>
          <div className="flex items-center gap-1 mt-3 flex-wrap">
            {pipelineSteps.map((s, i) => (
              <div key={s.step} className="flex items-center gap-1">
                <div className={`px-4 py-2 rounded-[12px] border text-[12px] text-center min-w-[100px] transition-all duration-300 ${getStepClass(i)}`}>
                  <div className="font-medium">{s.step}</div>
                  <div className="text-[10px] opacity-75 mt-0.5 leading-tight">{s.desc}</div>
                </div>
                {i < pipelineSteps.length - 1 && (
                  <span className={`text-[14px] px-1 ${isUploading && uploadStep > i + 1 ? "text-success" : "text-text-muted"}`}>
                    →
                  </span>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Documents Table */}
        <div className="rounded-[16px] border border-border-default bg-bg-surface overflow-hidden">
          {isLoading ? (
            <div className="p-12 text-center text-text-secondary">
              <div className="skeleton h-8 w-3/4 mx-auto mb-3" />
              <div className="skeleton h-8 w-1/2 mx-auto" />
            </div>
          ) : documents.length > 0 ? (
            <Table columns={docColumns} data={documents} />
          ) : (
            <div className="p-6">
              <EmptyState title="No documents yet" description="Upload a PDF, DOCX, or Markdown file to get started." />
            </div>
          )}
        </div>
      </div>

      {/* Upload Modal */}
      <Modal open={isUploadOpen} onClose={() => !isUploading && setIsUploadOpen(false)} title="Upload Document">
        <div className="space-y-4">
          {!isUploading ? (
            <>
              <div 
                onDragEnter={handleDrag} 
                onDragOver={handleDrag} 
                onDragLeave={handleDrag} 
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
                className={`glass border-2 border-dashed rounded-[12px] p-8 text-center cursor-pointer flex flex-col items-center justify-center gap-2 transition-all duration-200 ${
                  dragActive ? "border-accent bg-accent/5" : "border-border-default hover:border-border-hover"
                }`}
              >
                <input 
                  ref={fileInputRef} 
                  type="file" 
                  accept=".pdf,.docx,.txt,.md" 
                  className="hidden" 
                  onChange={selectFile} 
                />
                <div className="text-[28px] mb-1">📁</div>
                <div className="text-[14px] font-medium text-text-primary">
                  {uploadingFile ? uploadingFile.name : "Drag & drop your file here"}
                </div>
                <div className="text-[12px] text-text-secondary">
                  {uploadingFile ? `${(uploadingFile.size / 1024).toFixed(1)} KB` : "Supports PDF, DOCX, TXT or MD (Max 15MB)"}
                </div>
                {!uploadingFile && (
                  <Button variant="secondary" size="small" className="mt-2 pointer-events-none">
                    Browse File
                  </Button>
                )}
              </div>
              
              <div className="flex justify-end gap-2 mt-4">
                <Button variant="secondary" onClick={() => setIsUploadOpen(false)}>Cancel</Button>
                <Button variant="primary" disabled={!uploadingFile} onClick={handleUploadSubmit}>
                  Start Ingestion
                </Button>
              </div>
            </>
          ) : (
            <div className="py-8 text-center space-y-4">
              <div className="animate-spin-slow text-[48px] inline-block">⚙️</div>
              <div className="text-[16px] font-semibold text-text-primary">
                {uploadStep === 1 && "Uploading file to server..."}
                {uploadStep === 2 && "Splitting document into chunks..."}
                {uploadStep === 3 && "Generating vector embeddings..."}
                {uploadStep === 4 && "Storing vectors in Chroma database..."}
                {uploadStep === 5 && "Document fully ingested!"}
              </div>
              
              {/* Progress step bar */}
              <div className="w-full bg-bg-input rounded-full h-2 overflow-hidden border border-border-default">
                <div 
                  className={`h-full transition-all duration-300 ${uploadStep === 5 ? "bg-success" : "bg-accent"}`}
                  style={{ width: `${(uploadStep / 5) * 100}%` }}
                />
              </div>
              <p className="text-[12px] text-text-secondary">
                Please do not close this window while the pipeline is running.
              </p>
            </div>
          )}
        </div>
      </Modal>
    </DashboardLayout>
  );
}
