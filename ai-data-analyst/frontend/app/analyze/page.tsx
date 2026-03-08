"use client";

import { Suspense } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { useState } from "react";
import { Brain, LayoutDashboard, Database, ArrowLeft, ChevronRight } from "lucide-react";
import ChatInterface from "@/components/ChatInterface";
import Dashboard from "@/components/Dashboard";

type Tab = "chat" | "dashboard";

function AnalyzeContent() {
    const params = useSearchParams();
    const router = useRouter();
    const fileId = params.get("file_id") || "";
    const filename = params.get("name") || "Dataset";
    const [tab, setTab] = useState<Tab>("chat");

    if (!fileId) {
        router.push("/");
        return null;
    }

    return (
        <div className="flex flex-col h-screen" style={{ background: "var(--background)" }}>
            {/* Top nav */}
            <header className="border-b border-[var(--border)] px-4 py-3 flex items-center gap-4">
                <button
                    onClick={() => router.push("/")}
                    className="flex items-center gap-1.5 text-sm text-[var(--text-muted)] hover:text-[var(--text-primary)] transition-colors"
                >
                    <ArrowLeft className="w-4 h-4" />
                    Back
                </button>

                {/* Breadcrumb */}
                <div className="flex items-center gap-1.5 text-sm text-[var(--text-muted)]">
                    <Brain className="w-4 h-4 text-blue-400" />
                    <span className="text-[var(--text-secondary)] font-medium">AI Data Analyst</span>
                    <ChevronRight className="w-3.5 h-3.5" />
                    <span className="flex items-center gap-1.5">
                        <Database className="w-3.5 h-3.5 text-[var(--text-muted)]" />
                        {filename}
                    </span>
                </div>

                {/* Tabs */}
                <div className="ml-auto flex items-center gap-1 p-1 rounded-lg bg-[var(--surface-elevated)] border border-[var(--border)]">
                    {([
                        { key: "chat", label: "Chat", icon: Brain },
                        { key: "dashboard", label: "Dashboard", icon: LayoutDashboard },
                    ] as { key: Tab; label: string; icon: React.ElementType }[]).map(({ key, label, icon: Icon }) => (
                        <button
                            key={key}
                            onClick={() => setTab(key)}
                            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-sm font-medium transition-all ${tab === key
                                    ? "bg-blue-600 text-white shadow-sm"
                                    : "text-[var(--text-muted)] hover:text-[var(--text-primary)]"
                                }`}
                        >
                            <Icon className="w-3.5 h-3.5" />
                            {label}
                        </button>
                    ))}
                </div>
            </header>

            {/* Content */}
            <div className="flex-1 overflow-hidden">
                {tab === "chat" ? (
                    <ChatInterface fileId={fileId} />
                ) : (
                    <div className="h-full overflow-y-auto">
                        <Dashboard fileId={fileId} />
                    </div>
                )}
            </div>
        </div>
    );
}

export default function AnalyzePage() {
    return (
        <Suspense>
            <AnalyzeContent />
        </Suspense>
    );
}
