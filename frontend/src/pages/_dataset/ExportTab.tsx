import { useState } from "react";
import { exportApi } from "../../api/endpoints";
import { errorMessage } from "../../api/client";
import { useToast } from "../../hooks/useToast";
import type { Dataset } from "../../types";
import { downloadBlob } from "../../utils/format";

export function ExportTab({ dataset }: { dataset: Dataset }) {
  const { notify } = useToast();
  const [busy, setBusy] = useState<"csv" | "jsonl" | null>(null);

  const slug = dataset.name.replace(/[^a-z0-9]+/gi, "_").toLowerCase();

  const handleExport = async (format: "csv" | "jsonl") => {
    setBusy(format);
    try {
      const blob = await exportApi.download(dataset.id, format);
      downloadBlob(blob, `${slug}_approved.${format}`);
      notify(`Exported approved rows as ${format.toUpperCase()}`, "success");
    } catch (err) {
      notify(errorMessage(err), "error");
    } finally {
      setBusy(null);
    }
  };

  const formats = [
    {
      key: "csv" as const,
      title: "CSV",
      desc: "Comma-separated values with a header row. Ideal for spreadsheets and pandas.",
    },
    {
      key: "jsonl" as const,
      title: "JSONL",
      desc: "One JSON object per line. Ideal for ML training pipelines and streaming.",
    },
  ];

  return (
    <div className="space-y-5">
      <div className="rounded-lg border border-brand-200 bg-brand-50 px-4 py-3 text-sm text-brand-800">
        Only <strong>approved</strong> rows are included in exports.
      </div>
      <div className="grid gap-4 sm:grid-cols-2">
        {formats.map((f) => (
          <div key={f.key} className="card flex flex-col p-6">
            <h3 className="font-display text-lg font-semibold text-ink">{f.title}</h3>
            <p className="mt-1 flex-1 text-sm text-slate-500">{f.desc}</p>
            <button
              onClick={() => handleExport(f.key)}
              className="btn-primary mt-4"
              disabled={busy !== null}
            >
              {busy === f.key ? "Preparing..." : `Download ${f.title}`}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
