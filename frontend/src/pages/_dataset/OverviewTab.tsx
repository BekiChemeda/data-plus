import type { Dataset, DatasetColumn } from "../../types";
import { formatDate, taskTypeLabel } from "../../utils/format";

export function OverviewTab({
  dataset,
  columns,
}: {
  dataset: Dataset;
  columns: DatasetColumn[];
}) {
  const meta = [
    ["Task type", taskTypeLabel(dataset.task_type)],
    ["Source language", dataset.source_language || "—"],
    ["Target language", dataset.target_language || "—"],
    ["Visibility", dataset.visibility],
    ["Status", dataset.status],
    ["Columns", String(columns.length)],
    ["Created", formatDate(dataset.created_at)],
    ["Last updated", formatDate(dataset.updated_at)],
  ];

  return (
    <div className="space-y-6">
      <div className="card p-6">
        <h3 className="font-display text-lg font-semibold text-ink">Description</h3>
        <p className="mt-2 text-sm text-slate-600">
          {dataset.description || "No description provided."}
        </p>
      </div>

      <div className="card p-6">
        <h3 className="font-display text-lg font-semibold text-ink">Metadata</h3>
        <dl className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-4">
          {meta.map(([label, value]) => (
            <div key={label}>
              <dt className="text-xs uppercase tracking-wide text-slate-400">{label}</dt>
              <dd className="mt-1 text-sm font-medium text-ink">{value}</dd>
            </div>
          ))}
        </dl>
      </div>
    </div>
  );
}
