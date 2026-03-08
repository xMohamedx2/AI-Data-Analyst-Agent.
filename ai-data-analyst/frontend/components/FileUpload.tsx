"use client";

import { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import { Upload, FileSpreadsheet, CheckCircle2, AlertCircle, Loader2 } from "lucide-react";
import type { SchemaInfo, UploadResponse } from "@/lib/api";
import { uploadDataset } from "@/lib/api";

interface FileUploadProps {
    onUploadSuccess: (data: UploadResponse) => void;
}

export default function FileUpload({ onUploadSuccess }: FileUploadProps) {
    const [uploading, setUploading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [schema, setSchema] = useState<SchemaInfo | null>(null);

    const onDrop = useCallback(
        async (accepted: File[]) => {
            if (!accepted[0]) return;
            setUploading(true);
            setError(null);

            try {
                const result = await uploadDataset(accepted[0]);
                setSchema(result.schema);
                onUploadSuccess(result);
            } catch (err: unknown) {
                setError(err instanceof Error ? err.message : "Upload failed");
            } finally {
                setUploading(false);
            }
        },
        [onUploadSuccess]
    );

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: {
            "text/csv": [".csv"],
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": [".xlsx"],
            "application/vnd.ms-excel": [".xls"],
        },
        maxFiles: 1,
        disabled: uploading,
    });

    if (schema) {
        return (
            <div className="fade-in space-y-4">
                {/* Success banner */}
                <div className="flex items-center gap-3 p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30">
                    <CheckCircle2 className="w-5 h-5 text-emerald-400 shrink-0" />
                    <div>
                        <p className="font-semibold text-emerald-300">Dataset loaded successfully</p>
                        <p className="text-sm text-emerald-400/70">
                            {schema.row_count.toLocaleString()} rows × {schema.column_count} columns
                        </p>
                    </div>
                </div>

                {/* Schema table */}
                <div className="glass-card overflow-hidden">
                    <div className="p-4 border-b border-[var(--border)]">
                        <p className="text-sm font-semibold text-[var(--text-secondary)] uppercase tracking-wider">
                            Dataset Schema
                        </p>
                    </div>
                    <div className="overflow-x-auto max-h-48 overflow-y-auto">
                        <table className="w-full text-sm">
                            <thead className="sticky top-0 bg-[var(--surface-elevated)]">
                                <tr>
                                    {["Column", "Type", "Nulls", "Unique"].map((h) => (
                                        <th key={h} className="px-4 py-2 text-left text-[var(--text-muted)] font-medium">
                                            {h}
                                        </th>
                                    ))}
                                </tr>
                            </thead>
                            <tbody>
                                {schema.columns.map((col) => (
                                    <tr key={col.name} className="border-t border-[var(--border)] hover:bg-white/2 transition-colors">
                                        <td className="px-4 py-2 font-medium text-[var(--text-primary)]">{col.name}</td>
                                        <td className="px-4 py-2">
                                            <span className="px-2 py-0.5 rounded text-xs bg-blue-500/10 text-blue-300 border border-blue-500/20">
                                                {col.dtype}
                                            </span>
                                        </td>
                                        <td className="px-4 py-2 text-[var(--text-secondary)]">{col.null_count}</td>
                                        <td className="px-4 py-2 text-[var(--text-secondary)]">{col.unique_count}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>

                {/* Reset */}
                <button
                    onClick={() => { setSchema(null); setError(null); }}
                    className="w-full text-sm text-[var(--text-muted)] hover:text-[var(--accent)] transition-colors py-2"
                >
                    Upload a different file
                </button>
            </div>
        );
    }

    return (
        <div className="space-y-3">
            <div
                {...getRootProps()}
                className={`
          relative border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-200
          ${isDragActive
                        ? "border-blue-400 bg-blue-500/10 scale-[1.01]"
                        : "border-[var(--border)] hover:border-[var(--border-bright)] hover:bg-white/[0.02]"
                    }
          ${uploading ? "pointer-events-none opacity-60" : ""}
        `}
            >
                <input {...getInputProps()} />

                <div className="flex flex-col items-center gap-3">
                    {uploading ? (
                        <Loader2 className="w-10 h-10 text-blue-400 animate-spin" />
                    ) : isDragActive ? (
                        <Upload className="w-10 h-10 text-blue-400" />
                    ) : (
                        <div className="relative">
                            <FileSpreadsheet className="w-10 h-10 text-[var(--text-muted)]" />
                            <div className="absolute -bottom-1 -right-1 w-5 h-5 rounded-full bg-blue-500 flex items-center justify-center">
                                <Upload className="w-3 h-3 text-white" />
                            </div>
                        </div>
                    )}

                    <div>
                        {uploading ? (
                            <p className="font-medium text-blue-300">Uploading and analyzing schema...</p>
                        ) : (
                            <>
                                <p className="font-semibold text-[var(--text-primary)]">
                                    {isDragActive ? "Drop your file here" : "Drop your dataset here"}
                                </p>
                                <p className="text-sm text-[var(--text-muted)] mt-1">
                                    CSV or Excel · up to 50 MB
                                </p>
                            </>
                        )}
                    </div>

                    {!uploading && (
                        <span className="text-xs px-3 py-1 rounded-full bg-[var(--surface-elevated)] border border-[var(--border)] text-[var(--text-secondary)]">
                            or click to browse
                        </span>
                    )}
                </div>
            </div>

            {error && (
                <div className="flex items-center gap-2 p-3 rounded-lg bg-red-500/10 border border-red-500/30 text-red-300 text-sm">
                    <AlertCircle className="w-4 h-4 shrink-0" />
                    {error}
                </div>
            )}
        </div>
    );
}
