"use client";

import { useCallback, useEffect, useState } from "react";
import {
    LayoutDashboard, TrendingUp, TrendingDown, Minus, RefreshCw, AlertCircle
} from "lucide-react";
import type { DashboardResponse, MetricCard } from "@/lib/api";
import { getDashboard } from "@/lib/api";
import ChartRenderer from "./ChartRenderer";

interface DashboardProps {
    fileId: string;
}

function MetricCardView({ card }: { card: MetricCard }) {
    const trend = card.max && card.min ? ((card.value - card.min) / (card.max - card.min)) : null;
    const TrendIcon = trend === null ? Minus : trend > 0.7 ? TrendingUp : trend < 0.3 ? TrendingDown : Minus;
    const trendColor = trend === null ? "text-gray-400" : trend > 0.7 ? "text-emerald-400" : trend < 0.3 ? "text-red-400" : "text-yellow-400";

    return (
        <div className="metric-card space-y-2">
            <p className="text-xs text-[var(--text-muted)] uppercase tracking-wider font-medium">{card.label}</p>
            <p className="text-2xl font-bold text-[var(--text-primary)]">
                {typeof card.value === "number" ? card.value.toLocaleString(undefined, { maximumFractionDigits: 2 }) : card.value}
            </p>
            <div className="flex items-center gap-2 text-xs">
                <TrendIcon className={`w-3.5 h-3.5 ${trendColor}`} />
                <span className="text-[var(--text-muted)]">
                    {card.min !== undefined && card.max !== undefined
                        ? `Range: ${card.min.toLocaleString(undefined, { maximumFractionDigits: 1 })} – ${card.max.toLocaleString(undefined, { maximumFractionDigits: 1 })}`
                        : card.type}
                </span>
            </div>
        </div>
    );
}

export default function Dashboard({ fileId }: DashboardProps) {
    const [data, setData] = useState<DashboardResponse | null>(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    const load = useCallback(async () => {
        setLoading(true);
        setError(null);
        try {
            const res = await getDashboard(fileId);
            setData(res);
        } catch (err: unknown) {
            setError(err instanceof Error ? err.message : "Failed to load dashboard");
        } finally {
            setLoading(false);
        }
    }, [fileId]);

    useEffect(() => { load(); }, [load]);

    if (loading) {
        return (
            <div className="flex flex-col items-center justify-center h-64 gap-4">
                <div className="w-10 h-10 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
                <p className="text-[var(--text-muted)] text-sm">Generating executive dashboard…</p>
            </div>
        );
    }

    if (error) {
        return (
            <div className="flex flex-col items-center justify-center h-64 gap-4 text-center">
                <AlertCircle className="w-8 h-8 text-red-400" />
                <p className="text-[var(--text-secondary)] text-sm">{error}</p>
                <button onClick={load} className="btn-primary text-sm px-4 py-2">Retry</button>
            </div>
        );
    }

    if (!data) return null;

    return (
        <div className="space-y-6 p-6">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                    <div className="w-9 h-9 rounded-xl bg-blue-500/10 border border-blue-500/30 flex items-center justify-center">
                        <LayoutDashboard className="w-4 h-4 text-blue-400" />
                    </div>
                    <div>
                        <h2 className="text-lg font-bold text-[var(--text-primary)]">Executive Dashboard</h2>
                        <p className="text-xs text-[var(--text-muted)]">
                            {data.schema.row_count.toLocaleString()} rows · {data.schema.column_count} columns
                        </p>
                    </div>
                </div>
                <button
                    onClick={load}
                    className="flex items-center gap-1.5 text-sm text-[var(--text-muted)] hover:text-[var(--accent)] transition-colors"
                >
                    <RefreshCw className="w-4 h-4" />
                    Refresh
                </button>
            </div>

            {/* AI Summary */}
            {data.summary?.overview && (
                <div className="p-4 rounded-xl bg-gradient-to-r from-blue-500/5 to-indigo-500/5 border border-blue-500/20">
                    <p className="text-sm text-[var(--text-secondary)] leading-relaxed">{data.summary.overview}</p>
                    {data.summary.highlights && data.summary.highlights.length > 0 && (
                        <ul className="mt-3 space-y-1">
                            {(data.summary.highlights as string[]).map((h, i) => (
                                <li key={i} className="flex items-start gap-2 text-sm text-[var(--text-muted)]">
                                    <span className="text-blue-400 mt-0.5">›</span>
                                    {h}
                                </li>
                            ))}
                        </ul>
                    )}
                </div>
            )}

            {/* Metric cards */}
            {data.metric_cards.length > 0 && (
                <div>
                    <h3 className="text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider mb-3">Key Metrics</h3>
                    <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                        {data.metric_cards.map((card, i) => (
                            <MetricCardView key={i} card={card} />
                        ))}
                    </div>
                </div>
            )}

            {/* Charts */}
            {data.charts.length > 0 && (
                <div className="space-y-4">
                    <h3 className="text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">Visualizations</h3>
                    {data.charts.map((chart, i) => (
                        <div key={i} className="glass-card overflow-hidden">
                            <ChartRenderer chartJson={chart.chart_json} height={300} />
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}
