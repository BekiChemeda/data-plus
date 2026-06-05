import { useState } from "react";
import { rowApi } from "../../api/endpoints";
import { errorMessage } from "../../api/client";
import { useToast } from "../../hooks/useToast";
import type { BulkUploadResult, DatasetColumn } from "../../types";

export function BulkUploadPanel({
  datasetId,
  columns,
  onDone,
}: {
  datasetId: number;
  columns: DatasetColumn[];
  onDone: () => void;
}) {
  const { notify } = useToast();
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState<BulkUploadResult | null>(null);

  const handleUpload = async () => {
    if (!file) return;
    setUploading(true);
    setResult(null);
    try {
      const res = await rowApi.bulkUpload(datasetId, file);
      setResult(res);
      notify(`${res.valid_rows} valid rows imported`, res.invalid_rows ? "info" : "success");
      if (res.valid_rows > 0) onDone();
    } catch (err) {
      notify(errorMessage(err), "error");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="card space-y-4 p-5">
      <div>
        <h3 className="font-display font-semibold text-ink">Bulk upload (CSV)</h3>
        <p className="mt-1 text-sm text-slate-500">
          CSV headers must match these column names:{" "}
          <span className="font-mono text-xs text-slate-700">
            {columns.map((c) => c.name).join(", ")}
          </span>
        </p>
      </div>
      <div className="flex flex-wrap items-center gap-3">
        <input
          type="file"
          accept=".csv"
          onChange={(e) => setFile(e.target.files?.[0] ?? null)}
          className="text-sm"
        />
        <button onClick={handleUpload} className="btn-primary" disabled={!file || uploading}>
          {uploading ? "Uploading..." : "Upload"}
        </button>
      </div>

      {result && (
        <div className="rounded-lg bg-slate-50 p-4 text-sm">
          <div className="flex gap-6">
            <span>
              Total: <strong>{result.total_rows}</strong>
            </span>
            <span className="text-brand-700">
              Valid: <strong>{result.valid_rows}</strong>
            </span>
            <span className="text-red-600">
              Invalid: <strong>{result.invalid_rows}</strong>
            </span>
          </div>
          {result.errors.length > 0 && (
            <div className="mt-3 max-h-40 overflow-y-auto">
              <p className="mb-1 font-semibold text-slate-700">Errors:</p>
              <ul className="space-y-1 text-xs text-red-600">
                {result.errors.map((e, i) => (
                  <li key={i}>
                    Row {e.row}: {e.errors.map((x) => `${x.field} — ${x.message}`).join("; ")}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
