"use client";

import dynamic from "next/dynamic";
import { useMemo } from "react";

const Plot = dynamic(() => import("react-plotly.js"), { ssr: false });

interface ChartRendererProps {
    chartJson: string;
    height?: number;
}

export default function ChartRenderer({ chartJson, height = 320 }: ChartRendererProps) {
    const { data, layout } = useMemo(() => {
        try {
            const parsed = JSON.parse(chartJson);
            return {
                data: parsed.data || [],
                layout: {
                    ...parsed.layout,
                    paper_bgcolor: "rgba(0,0,0,0)",
                    plot_bgcolor: "rgba(0,0,0,0)",
                    font: { color: "#e2e8f0", family: "Inter, sans-serif" },
                    margin: { l: 50, r: 20, t: 40, b: 50 },
                    height,
                    autosize: true,
                    xaxis: {
                        ...parsed.layout?.xaxis,
                        gridcolor: "#1e2d4f",
                        linecolor: "#2a3f6f",
                    },
                    yaxis: {
                        ...parsed.layout?.yaxis,
                        gridcolor: "#1e2d4f",
                        linecolor: "#2a3f6f",
                    },
                    legend: { ...parsed.layout?.legend, bgcolor: "rgba(0,0,0,0)" },
                },
            };
        } catch {
            return { data: [], layout: {} };
        }
    }, [chartJson, height]);

    if (!data.length) {
        return (
            <p className="text-sm text-[var(--text-muted)] p-4 text-center">
                Unable to render chart.
            </p>
        );
    }

    return (
        <Plot
            data={data}
            layout={layout}
            config={{ responsive: true, displayModeBar: false }}
            style={{ width: "100%", height }}
            className="w-full"
        />
    );
}
