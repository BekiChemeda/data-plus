import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { datasetApi } from "../api/endpoints";
import { errorMessage } from "../api/client";
import type { Dataset } from "../types";
import { Spinner, EmptyState, ErrorState } from "../components/States";
import { DatasetStatusBadge } from "../components/StatusBadge";
import { formatDate, taskTypeLabel } from "../utils/format";

export default function DashboardPage() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    datasetApi
      .list()
      .then(setDatasets)
      .catch((err) => setError(errorMessage(err)))
      .finally(() => setLoading(false));
  }, []);

  const summary = {
    total: datasets.length,
    active: datasets.filter((d) => d.status === "active").length,
    draft: datasets.filter((d) => d.status === "draft").length,
    archived: datasets.filter((d) => d.status === "archived").length,
  };

  return (
    <div>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display text-3xl font-bold text-ink">Datasets</h1>
          <p className="mt-1 text-sm text-slate-500">
            Datasets you own, are a member of, or that are public.
          </p>
        </div>
        <Link to="/app/datasets/new" className="btn-primary">
          + Create dataset
        </Link>
      </div>

      {/* Summary cards */}
      <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-4">
        {[
          ["Total", summary.total],
          ["Active", summary.active],
          ["Draft", summary.draft],
          ["Archived", summary.archived],
        ].map(([label, value]) => (
          <div key={label} className="card p-4">
            <p className="text-sm text-slate-500">{label}</p>
            <p className="mt-1 font-display text-2xl font-bold text-ink">{value}</p>
          </div>
        ))}
      </div>

      <div className="mt-8">
        {loading ? (
          <Spinner label="Loading datasets..." />
        ) : error ? (
          <ErrorState message={error} />
        ) : datasets.length === 0 ? (
          <EmptyState
            title="No datasets yet"
            description="Create your first dataset to start collecting and validating data."
            action={
              <Link to="/app/datasets/new" className="btn-primary">
                Create dataset
              </Link>
            }
          />
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {datasets.map((d) => (
              <Link
                key={d.id}
                to={`/app/datasets/${d.id}`}
                className="card group p-5 transition hover:border-brand-300 hover:shadow-md"
              >
                <div className="flex items-start justify-between gap-2">
                  <h3 className="font-display font-semibold text-ink group-hover:text-brand-700">
                    {d.name}
                  </h3>
                  <DatasetStatusBadge status={d.status} />
                </div>
                <p className="mt-2 line-clamp-2 text-sm text-slate-500">
                  {d.description || "No description."}
                </p>
                <div className="mt-4 flex flex-wrap gap-2 text-xs">
                  <span className="badge bg-slate-100 text-slate-600">
                    {taskTypeLabel(d.task_type)}
                  </span>
                  <span className="badge bg-slate-100 text-slate-600">{d.visibility}</span>
                  {d.source_language && (
                    <span className="badge bg-brand-50 text-brand-700">
                      {d.source_language}
                      {d.target_language ? ` → ${d.target_language}` : ""}
                    </span>
                  )}
                </div>
                <p className="mt-3 text-xs text-slate-400">
                  Created {formatDate(d.created_at)}
                </p>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
