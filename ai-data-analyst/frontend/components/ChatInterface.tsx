"use client";

import { useEffect, useRef, useState } from "react";
import { SendHorizonal, BarChart3, Code2, Lightbulb, Loader2 } from "lucide-react";
import type { ChatMessage, ChatResponse } from "@/lib/api";
import { sendChatMessage } from "@/lib/api";
import ChartRenderer from "./ChartRenderer";

interface Message {
    role: "user" | "assistant";
    content: string;
    code?: string;
    chart_json?: string;
}

const EXAMPLE_PROMPTS = [
    "Show me the top performing regions",
    "Detect anomalies in this dataset",
    "Create a summary dashboard of key metrics",
    "What trends do you see over time?",
];

interface Props {
    fileId: string;
}

export default function ChatInterface({ fileId }: Props) {
    const [messages, setMessages] = useState<Message[]>([
        {
            role: "assistant",
            content:
                "👋 I've loaded your dataset! Ask me anything — I can analyze trends, detect anomalies, compare groups, generate charts, and explain insights in plain English.",
        },
    ]);
    const [input, setInput] = useState("");
    const [loading, setLoading] = useState(false);
    const bottomRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        bottomRef.current?.scrollIntoView({ behavior: "smooth" });
    }, [messages]);

    const handleSend = async (text?: string) => {
        const message = text || input.trim();
        if (!message || loading) return;

        setInput("");
        setMessages((prev) => [...prev, { role: "user", content: message }]);
        setLoading(true);

        try {
            const history: ChatMessage[] = messages
                .filter((m) => m.role === "user" || m.role === "assistant")
                .map((m) => ({ role: m.role, content: m.content }));

            const res: ChatResponse = await sendChatMessage(fileId, message, history);

            setMessages((prev) => [
                ...prev,
                {
                    role: "assistant",
                    content: res.text,
                    code: res.code || undefined,
                    chart_json: res.chart_json || undefined,
                },
            ]);
        } catch (err: unknown) {
            setMessages((prev) => [
                ...prev,
                {
                    role: "assistant",
                    content: `⚠️ Error: ${err instanceof Error ? err.message : "Something went wrong"}`,
                },
            ]);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="flex flex-col h-full">
            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
                {messages.map((msg, i) => (
                    <div key={i} className={`flex fade-in ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
                        <div
                            className={`max-w-[85%] rounded-2xl px-4 py-3 space-y-3 ${msg.role === "user"
                                    ? "bg-gradient-to-br from-blue-600 to-indigo-600 text-white rounded-br-sm"
                                    : "glass-card rounded-bl-sm"
                                }`}
                        >
                            {/* Text */}
                            <p className="text-sm leading-relaxed whitespace-pre-wrap">{msg.content}</p>

                            {/* Code block */}
                            {msg.code && (
                                <div className="space-y-1">
                                    <div className="flex items-center gap-1.5 text-xs text-[var(--text-muted)]">
                                        <Code2 className="w-3.5 h-3.5" />
                                        <span>Generated code</span>
                                    </div>
                                    <pre className="code-block text-xs overflow-x-auto">{msg.code}</pre>
                                </div>
                            )}

                            {/* Chart */}
                            {msg.chart_json && (
                                <div className="rounded-xl overflow-hidden bg-[var(--surface)] border border-[var(--border)]">
                                    <div className="flex items-center gap-1.5 px-3 py-2 text-xs text-[var(--text-muted)] border-b border-[var(--border)]">
                                        <BarChart3 className="w-3.5 h-3.5" />
                                        <span>Chart</span>
                                    </div>
                                    <ChartRenderer chartJson={msg.chart_json} />
                                </div>
                            )}
                        </div>
                    </div>
                ))}

                {/* Typing indicator */}
                {loading && (
                    <div className="flex justify-start fade-in">
                        <div className="glass-card rounded-2xl rounded-bl-sm px-4 py-3">
                            <div className="flex items-center gap-1.5">
                                <span className="typing-dot" />
                                <span className="typing-dot" />
                                <span className="typing-dot" />
                            </div>
                        </div>
                    </div>
                )}
                <div ref={bottomRef} />
            </div>

            {/* Suggested prompts — only show at start */}
            {messages.length <= 1 && (
                <div className="px-4 pb-3">
                    <p className="text-xs text-[var(--text-muted)] mb-2 flex items-center gap-1">
                        <Lightbulb className="w-3.5 h-3.5" /> Try asking:
                    </p>
                    <div className="flex flex-wrap gap-2">
                        {EXAMPLE_PROMPTS.map((p) => (
                            <button
                                key={p}
                                onClick={() => handleSend(p)}
                                className="text-xs px-3 py-1.5 rounded-full border border-[var(--border)] text-[var(--text-secondary)] hover:border-[var(--accent)] hover:text-[var(--accent)] transition-all"
                            >
                                {p}
                            </button>
                        ))}
                    </div>
                </div>
            )}

            {/* Input */}
            <div className="p-4 border-t border-[var(--border)]">
                <div className="flex gap-2 items-end">
                    <textarea
                        className="flex-1 bg-[var(--surface-elevated)] border border-[var(--border)] rounded-xl px-4 py-3 text-sm text-[var(--text-primary)] placeholder-[var(--text-muted)] resize-none focus:outline-none focus:border-[var(--accent)] transition-colors min-h-[44px] max-h-32"
                        placeholder="Ask anything about your data…"
                        value={input}
                        rows={1}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyDown={(e) => {
                            if (e.key === "Enter" && !e.shiftKey) {
                                e.preventDefault();
                                handleSend();
                            }
                        }}
                    />
                    <button
                        onClick={() => handleSend()}
                        disabled={!input.trim() || loading}
                        className="btn-primary h-11 w-11 flex items-center justify-center shrink-0 rounded-xl p-0"
                    >
                        {loading ? (
                            <Loader2 className="w-4 h-4 animate-spin" />
                        ) : (
                            <SendHorizonal className="w-4 h-4" />
                        )}
                    </button>
                </div>
            </div>
        </div>
    );
}
