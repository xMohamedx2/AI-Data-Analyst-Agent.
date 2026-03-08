"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Brain, Upload, BarChart3, Zap, Shield, Github, ArrowRight } from "lucide-react";
import type { UploadResponse } from "@/lib/api";
import FileUpload from "@/components/FileUpload";

const FEATURES = [
  {
    icon: Brain,
    title: "AI-Powered Analysis",
    description: "GPT-4o agent writes and executes pandas/SQL code to answer your questions.",
  },
  {
    icon: BarChart3,
    title: "Auto Visualizations",
    description: "Plotly charts generated dynamically — bar, line, scatter, pie, and more.",
  },
  {
    icon: Zap,
    title: "Instant Insights",
    description: "From upload to insight in seconds. Key findings highlighted in plain English.",
  },
  {
    icon: Shield,
    title: "Safe Execution",
    description: "All generated code runs in a RestrictedPython sandbox — no system access.",
  },
];

export default function HomePage() {
  const router = useRouter();
  const [uploadData, setUploadData] = useState<UploadResponse | null>(null);

  const handleUploadSuccess = (data: UploadResponse) => {
    setUploadData(data);
  };

  const handleStart = () => {
    if (uploadData) {
      router.push(`/analyze?file_id=${uploadData.file_id}&name=${encodeURIComponent(uploadData.filename)}`);
    }
  };

  return (
    <div className="min-h-screen" style={{ background: "var(--gradient-hero)" }}>
      {/* Nav */}
      <nav className="border-b border-[var(--border)] px-6 py-4">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500 to-indigo-500 flex items-center justify-center">
              <Brain className="w-4.5 h-4.5 text-white" style={{ width: 18, height: 18 }} />
            </div>
            <span className="font-bold text-[var(--text-primary)]">AI Data Analyst</span>
          </div>
          <a
            href="https://github.com/xMohamedx2/AI-Data-Analyst-Agent"
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-1.5 text-sm text-[var(--text-muted)] hover:text-[var(--text-primary)] transition-colors"
          >
            <Github className="w-4 h-4" />
            GitHub
          </a>
        </div>
      </nav>

      <main className="max-w-6xl mx-auto px-6 py-16">
        {/* Hero */}
        <div className="text-center mb-16">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-300 text-xs font-medium mb-6">
            <span className="w-1.5 h-1.5 rounded-full bg-blue-400 pulse-ring" />
            Powered by GPT-4o · Built for AI Engineers
          </div>

          <h1 className="text-5xl md:text-6xl font-black leading-tight mb-6">
            <span className="gradient-text">Ask anything</span>
            <br />
            <span className="text-[var(--text-primary)]">about your data.</span>
          </h1>

          <p className="text-lg text-[var(--text-secondary)] max-w-2xl mx-auto leading-relaxed">
            Upload a CSV or Excel file. Ask natural-language questions. Get AI-generated
            analysis, visualizations, and plain-English insights — instantly.
          </p>
        </div>

        {/* Upload card */}
        <div className="max-w-xl mx-auto mb-8">
          <div className="glass-card p-6 space-y-4">
            <div className="flex items-center gap-2 text-sm font-semibold text-[var(--text-secondary)]">
              <Upload className="w-4 h-4 text-blue-400" />
              Upload your dataset to get started
            </div>

            <FileUpload onUploadSuccess={handleUploadSuccess} />

            {uploadData && (
              <button
                onClick={handleStart}
                className="btn-primary w-full flex items-center justify-center gap-2"
              >
                Start Analyzing
                <ArrowRight className="w-4 h-4" />
              </button>
            )}
          </div>

          <p className="text-xs text-center text-[var(--text-muted)] mt-3">
            Try with our{" "}
            <a
              href="https://github.com/xMohamedx2/AI-Data-Analyst-Agent/tree/main/ai-data-analyst/backend/data/samples"
              className="text-blue-400 hover:underline"
              target="_blank"
              rel="noopener noreferrer"
            >
              sample datasets
            </a>{" "}
            · factory_defects.csv, sales_performance.csv, ecommerce_orders.csv
          </p>
        </div>

        {/* Feature grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-16">
          {FEATURES.map((f) => (
            <div key={f.title} className="glass-card p-5 flex gap-4">
              <div className="w-9 h-9 rounded-lg bg-blue-500/10 border border-blue-500/20 flex items-center justify-center shrink-0">
                <f.icon className="w-4 h-4 text-blue-400" />
              </div>
              <div>
                <p className="font-semibold text-[var(--text-primary)] mb-1">{f.title}</p>
                <p className="text-sm text-[var(--text-muted)] leading-relaxed">{f.description}</p>
              </div>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}
