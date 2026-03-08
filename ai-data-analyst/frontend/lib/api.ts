/**
 * Typed API client for the AI Data Analyst backend.
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// ─── Types ────────────────────────────────────────────────────────────────────

export interface ColumnInfo {
    name: string;
    dtype: string;
    null_count: number;
    unique_count: number;
    min?: number;
    max?: number;
    mean?: number;
}

export interface SchemaInfo {
    file_id: string;
    row_count: number;
    column_count: number;
    columns: ColumnInfo[];
    sample_rows: Record<string, unknown>[];
}

export interface UploadResponse {
    file_id: string;
    filename: string;
    size_bytes: number;
    schema: SchemaInfo;
}

export interface ChatMessage {
    role: "user" | "assistant";
    content: string;
}

export interface ChatResponse {
    text: string;
    code?: string;
    chart_json?: string;
    execution_result?: unknown;
    tool_trace?: object[];
}

export interface MetricCard {
    label: string;
    value: number;
    min?: number;
    max?: number;
    type: string;
}

export interface DashboardResponse {
    file_id: string;
    schema: SchemaInfo;
    metric_cards: MetricCard[];
    charts: { title: string; chart_json: string }[];
    summary: {
        overview?: string;
        highlights?: string[];
        [key: string]: unknown;
    };
}

// ─── API Functions ─────────────────────────────────────────────────────────────

export async function uploadDataset(file: File): Promise<UploadResponse> {
    const formData = new FormData();
    formData.append("file", file);

    const res = await fetch(`${API_BASE}/api/upload`, {
        method: "POST",
        body: formData,
    });

    if (!res.ok) {
        const error = await res.json().catch(() => ({ detail: "Upload failed" }));
        throw new Error(error.detail || "Upload failed");
    }

    return res.json();
}

export async function sendChatMessage(
    fileId: string,
    message: string,
    history: ChatMessage[]
): Promise<ChatResponse> {
    const res = await fetch(`${API_BASE}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ file_id: fileId, message, history }),
    });

    if (!res.ok) {
        const error = await res.json().catch(() => ({ detail: "Chat failed" }));
        throw new Error(error.detail || "Chat failed");
    }

    return res.json();
}

export async function getDashboard(fileId: string): Promise<DashboardResponse> {
    const res = await fetch(`${API_BASE}/api/dashboard/${fileId}`);

    if (!res.ok) {
        const error = await res.json().catch(() => ({ detail: "Dashboard failed" }));
        throw new Error(error.detail || "Dashboard failed");
    }

    return res.json();
}

export async function healthCheck(): Promise<boolean> {
    try {
        const res = await fetch(`${API_BASE}/health`);
        return res.ok;
    } catch {
        return false;
    }
}
