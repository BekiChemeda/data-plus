import { useEffect, useState } from "react";
import { datasetApi } from "../../api/endpoints";
import { errorMessage } from "../../api/client";
import type { DatasetStats } from "../../types";
import { Spinner, ErrorState } from "../../components/States";

export function StatsTab({ datasetId }: { datasetId: number }) {
  const [stats, setStats] = useState<DatasetStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    datasetApi
      .stats(datasetId)
      .then(setStats)
      .catch((err) => setError(errorMessage(err)))
      .finally(() => setLoading(false));
  }, [datasetId]);

  if (loading) return <Spinner label="Computing statistics..." />;
  if (error) return <ErrorState message={error} />;
  if (!stats) return null;

  const cards = [
    ["Total rows", stats.total_rows, "bg-slate-100 text-slate-700"],
    ["Pending", stats.pending_rows, "bg-amber-100 text-amber-800"],
    ["Approved", stats.approved_rows, "bg-brand-100 text-brand-800"],
    ["Rejected", stats.rejected_rows, "bg-red-100 text-red-700"],
    ["Contributors", stats.contributors, "bg-slate-100 text-slate-700"],
    ["Columns", stats.columns, "bg-slate-100 text-slate-700"],
  ] as const;

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-6">
        {cards.map(([label, value, cls]) => (
          <div key={label} className="card p-4">
            <span className={`badge ${cls}`}>{label}</span>
            <p className="mt-2 font-display text-2xl font-bold text-ink">{value}</p>
          </div>
        ))}
      </div>

      <div className="card p-6">
        <h3 className="font-display text-lg font-semibold text-ink">Column completeness</h3>
        <p className="mt-1 text-sm text-slate-500">
          Percentage of rows that have a value for each column.
        </p>
        <div className="mt-4 space-y-3">
          {stats.column_completeness.length === 0 && (
            <p className="text-sm text-slate-400">No columns defined.</p>
          )}
          {stats.column_completeness.map((c) => (
            <div key={c.column}>
              <div className="flex justify-between text-sm">
                <span className="font-mono text-slate-600">{c.column}</span>
                <span className="font-medium text-ink">{c.completeness_percent}%</span>
              </div>
              <div className="mt-1 h-2 overflow-hidden rounded-full bg-slate-100">
                <div
                  className="h-full rounded-full bg-brand-500"
                  style={{ width: `${c.completeness_percent}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
