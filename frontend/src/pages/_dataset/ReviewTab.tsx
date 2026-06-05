import { useCallback, useEffect, useState } from "react";
import { rowApi } from "../../api/endpoints";
import { errorMessage } from "../../api/client";
import { useToast } from "../../hooks/useToast";
import type { DatasetColumn, DatasetRow } from "../../types";
import { Spinner, EmptyState, ErrorState } from "../../components/States";

export function ReviewTab({
  datasetId,
  columns,
}: {
  datasetId: number;
  columns: DatasetColumn[];
}) {
  const { notify } = useToast();
  const [rows, setRows] = useState<DatasetRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [rejecting, setRejecting] = useState<number | null>(null);
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState<number | null>(null);

  const load = useCallback(() => {
    setLoading(true);
    rowApi
      .list(datasetId, { review_status: "pending", page: 1, page_size: 50 })
      .then((res) => setRows(res.items))
      .catch((err) => setError(errorMessage(err)))
      .finally(() => setLoading(false));
  }, [datasetId]);

  useEffect(() => {
    load();
  }, [load]);

  const approve = async (rowId: number) => {
    setBusy(rowId);
    try {
      await rowApi.approve(datasetId, rowId);
      notify("Row approved", "success");
      setRows((prev) => prev.filter((r) => r.id !== rowId));
    } catch (err) {
      notify(errorMessage(err), "error");
    } finally {
      setBusy(null);
    }
  };

  const reject = async (rowId: number) => {
    if (!reason.trim()) {
      notify("A rejection reason is required", "error");
      return;
    }
    setBusy(rowId);
    try {
      await rowApi.reject(datasetId, rowId, reason.trim());
      notify("Row rejected", "success");
      setRows((prev) => prev.filter((r) => r.id !== rowId));
      setRejecting(null);
      setReason("");
    } catch (err) {
      notify(errorMessage(err), "error");
    } finally {
      setBusy(null);
    }
  };

  if (loading) return <Spinner label="Loading pending rows..." />;
  if (error) return <ErrorState message={error} />;
  if (rows.length === 0)
    return (
      <EmptyState
        title="Nothing to review"
        description="There are no pending rows for this dataset right now."
      />
    );

  return (
    <div className="space-y-4">
      <p className="text-sm text-slate-500">{rows.length} pending row(s) awaiting review.</p>
      {rows.map((row) => (
        <div key={row.id} className="card p-5">
          <dl className="grid gap-3 sm:grid-cols-2">
            {columns.map((c) => (
              <div key={c.id}>
                <dt className="text-xs uppercase tracking-wide text-slate-400">
                  {c.display_name}
                </dt>
                <dd className="mt-0.5 text-sm text-ink">
                  {row.values_json[c.name] != null ? String(row.values_json[c.name]) : "—"}
                </dd>
              </div>
            ))}
          </dl>

          {rejecting === row.id ? (
            <div className="mt-4 space-y-2">
              <textarea
                className="input"
                placeholder="Reason for rejection (required)"
                value={reason}
                onChange={(e) => setReason(e.target.value)}
              />
              <div className="flex gap-2">
                <button
                  onClick={() => reject(row.id)}
                  className="btn-danger"
                  disabled={busy === row.id}
                >
                  Confirm rejection
                </button>
                <button
                  onClick={() => {
                    setRejecting(null);
                    setReason("");
                  }}
                  className="btn-secondary"
                >
                  Cancel
                </button>
              </div>
            </div>
          ) : (
            <div className="mt-4 flex gap-2">
              <button
                onClick={() => approve(row.id)}
                className="btn-primary"
                disabled={busy === row.id}
              >
                Approve
              </button>
              <button onClick={() => setRejecting(row.id)} className="btn-secondary">
                Reject
              </button>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
