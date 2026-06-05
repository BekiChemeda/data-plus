import { useEffect, useState, useCallback } from "react";
import { useParams, Link } from "react-router-dom";
import { datasetApi, columnApi } from "../api/endpoints";
import { errorMessage } from "../api/client";
import type { Dataset, DatasetColumn } from "../types";
import { Spinner, ErrorState } from "../components/States";
import { DatasetStatusBadge } from "../components/StatusBadge";
import { taskTypeLabel } from "../utils/format";
import { OverviewTab } from "./_dataset/OverviewTab";
import { ColumnsTab } from "./_dataset/ColumnsTab";
import { RowsTab } from "./_dataset/RowsTab";
import { ReviewTab } from "./_dataset/ReviewTab";
import { StatsTab } from "./_dataset/StatsTab";
import { ExportTab } from "./_dataset/ExportTab";
import { SettingsTab } from "./_dataset/SettingsTab";

const TABS = [
  "Overview",
  "Columns",
  "Rows",
  "Review",
  "Stats",
  "Export",
  "Settings",
] as const;
type Tab = (typeof TABS)[number];

export default function DatasetDetailPage() {
  const { id } = useParams<{ id: string }>();
  const datasetId = Number(id);
  const [dataset, setDataset] = useState<Dataset | null>(null);
  const [columns, setColumns] = useState<DatasetColumn[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [tab, setTab] = useState<Tab>("Overview");

  const loadDataset = useCallback(() => {
    return datasetApi.get(datasetId).then(setDataset);
  }, [datasetId]);

  const loadColumns = useCallback(() => {
    return columnApi.list(datasetId).then(setColumns);
  }, [datasetId]);

  useEffect(() => {
    setLoading(true);
    Promise.all([loadDataset(), loadColumns()])
      .catch((err) => setError(errorMessage(err)))
      .finally(() => setLoading(false));
  }, [loadDataset, loadColumns]);

  if (loading) return <Spinner label="Loading dataset..." />;
  if (error) return <ErrorState message={error} />;
  if (!dataset) return <ErrorState message="Dataset not found." />;

  return (
    <div>
      <Link to="/app" className="text-sm text-slate-500 hover:underline">
        ← Back to dashboard
      </Link>
      <div className="mt-2 flex flex-wrap items-start justify-between gap-3">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="font-display text-3xl font-bold text-ink">{dataset.name}</h1>
            <DatasetStatusBadge status={dataset.status} />
          </div>
          <div className="mt-2 flex flex-wrap gap-2 text-xs">
            <span className="badge bg-slate-100 text-slate-600">
              {taskTypeLabel(dataset.task_type)}
            </span>
            <span className="badge bg-slate-100 text-slate-600">{dataset.visibility}</span>
            {dataset.source_language && (
              <span className="badge bg-brand-50 text-brand-700">
                {dataset.source_language}
                {dataset.target_language ? ` → ${dataset.target_language}` : ""}
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="mt-6 border-b border-slate-200">
        <nav className="-mb-px flex gap-1 overflow-x-auto">
          {TABS.map((t) => (
            <button
              key={t}
              onClick={() => setTab(t)}
              className={`whitespace-nowrap border-b-2 px-4 py-2.5 text-sm font-medium transition ${
                tab === t
                  ? "border-brand-600 text-brand-700"
                  : "border-transparent text-slate-500 hover:text-ink"
              }`}
            >
              {t}
            </button>
          ))}
        </nav>
      </div>

      <div className="mt-6">
        {tab === "Overview" && <OverviewTab dataset={dataset} columns={columns} />}
        {tab === "Columns" && (
          <ColumnsTab datasetId={datasetId} columns={columns} onChange={loadColumns} />
        )}
        {tab === "Rows" && <RowsTab datasetId={datasetId} columns={columns} />}
        {tab === "Review" && <ReviewTab datasetId={datasetId} columns={columns} />}
        {tab === "Stats" && <StatsTab datasetId={datasetId} />}
        {tab === "Export" && <ExportTab dataset={dataset} />}
        {tab === "Settings" && (
          <SettingsTab dataset={dataset} onUpdated={loadDataset} />
        )}
      </div>
    </div>
  );
}
