import { useCallback, useEffect, useState } from "react";
import axios from "axios";
import { rowApi } from "../../api/endpoints";
import { errorMessage } from "../../api/client";
import { useToast } from "../../hooks/useToast";
import type { DatasetColumn, DatasetRow, ReviewStatus, ValidationErrorItem } from "../../types";
import { Spinner, EmptyState, ErrorState } from "../../components/States";
import { StatusBadge } from "../../components/StatusBadge";
import { DynamicRowForm } from "../../components/DynamicRowForm";
import { BulkUploadPanel } from "./BulkUploadPanel";

const STATUS_FILTERS: (ReviewStatus | "all")[] = ["all", "pending", "approved", "rejected"];

export function RowsTab({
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
  const [statusFilter, setStatusFilter] = useState<ReviewStatus | "all">("all");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [total, setTotal] = useState(0);

  const [showForm, setShowForm] = useState(false);
  const [showBulk, setShowBulk] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [serverErrors, setServerErrors] = useState<ValidationErrorItem[]>([]);

  const load = useCallback(() => {
    setLoading(true);
    rowApi
      .list(datasetId, {
        review_status: statusFilter === "all" ? undefined : statusFilter,
        search: search || undefined,
        page,
        page_size: 10,
      })
      .then((res) => {
        setRows(res.items);
        setTotalPages(res.total_pages || 1);
        setTotal(res.total);
      })
      .catch((err) => setError(errorMessage(err)))
      .finally(() => setLoading(false));
  }, [datasetId, statusFilter, search, page]);

  useEffect(() => {
    load();
  }, [load]);

  const handleCreate = async (values: Record<string, unknown>) => {
    setSubmitting(true);
    setServerErrors([]);
    try {
      await rowApi.create(datasetId, values);
      notify("Row submitted", "success");
      setShowForm(false);
      setPage(1);
      load();
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.data?.detail?.errors) {
        setServerErrors(err.response.data.detail.errors);
      } else {
        notify(errorMessage(err), "error");
      }
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (rowId: number) => {
    if (!confirm("Delete this row?")) return;
    try {
      await rowApi.remove(datasetId, rowId);
      notify("Row deleted", "success");
      load();
    } catch (err) {
      notify(errorMessage(err), "error");
    }
  };

  if (columns.length === 0) {
    return (
      <EmptyState
        title="Define columns first"
        description="You need at least one column before you can collect rows."
      />
    );
  }

  return (
    <div className="space-y-5">
      {/* Toolbar */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2">
          <div className="flex rounded-lg border border-slate-300 bg-white p-0.5">
            {STATUS_FILTERS.map((s) => (
              <button
                key={s}
                onClick={() => {
                  setStatusFilter(s);
                  setPage(1);
                }}
                className={`rounded-md px-3 py-1 text-sm font-medium capitalize transition ${
                  statusFilter === s ? "bg-brand-600 text-white" : "text-slate-600 hover:bg-slate-100"
                }`}
              >
                {s}
              </button>
            ))}
          </div>
          <input
            className="input w-56"
            placeholder="Search rows..."
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setPage(1);
            }}
          />
        </div>
        <div className="flex gap-2">
          <button onClick={() => setShowBulk((v) => !v)} className="btn-secondary">
            Bulk upload
          </button>
          <button onClick={() => setShowForm((v) => !v)} className="btn-primary">
            {showForm ? "Close" : "+ Add row"}
          </button>
        </div>
      </div>

      {showBulk && (
        <BulkUploadPanel
          datasetId={datasetId}
          columns={columns}
          onDone={() => {
            setShowBulk(false);
            load();
          }}
        />
      )}

      {showForm && (
        <div className="card p-5">
          <h3 className="mb-4 font-display font-semibold text-ink">Submit a new row</h3>
          <DynamicRowForm
            columns={columns}
            submitting={submitting}
            serverErrors={serverErrors}
            submitLabel="Submit row"
            onSubmit={handleCreate}
            onCancel={() => setShowForm(false)}
          />
        </div>
      )}

      {/* Table */}
      {loading ? (
        <Spinner label="Loading rows..." />
      ) : error ? (
        <ErrorState message={error} />
      ) : rows.length === 0 ? (
        <EmptyState title="No rows found" description="Try adjusting filters or add a new row." />
      ) : (
        <div className="card overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-left text-xs uppercase tracking-wide text-slate-500">
                {columns.map((c) => (
                  <th key={c.id} className="px-4 py-3 font-semibold">
                    {c.display_name}
                  </th>
                ))}
                <th className="px-4 py-3 font-semibold">Status</th>
                <th className="px-4 py-3" />
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.id} className="border-b border-slate-100 last:border-0">
                  {columns.map((c) => (
                    <td key={c.id} className="max-w-xs truncate px-4 py-3 text-slate-700">
                      {row.values_json[c.name] != null
                        ? String(row.values_json[c.name])
                        : "—"}
                    </td>
                  ))}
                  <td className="px-4 py-3">
                    <StatusBadge status={row.review_status} />
                    {row.review_status === "rejected" && row.rejection_reason && (
                      <p className="mt-1 max-w-[180px] text-xs text-red-500">
                        {row.rejection_reason}
                      </p>
                    )}
                  </td>
                  <td className="px-4 py-3 text-right">
                    <button
                      onClick={() => handleDelete(row.id)}
                      className="text-xs text-red-600 hover:underline"
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Pagination */}
      <div className="flex items-center justify-between text-sm text-slate-500">
        <span>{total} rows total</span>
        <div className="flex items-center gap-2">
          <button
            className="btn-secondary px-3 py-1"
            disabled={page <= 1}
            onClick={() => setPage((p) => p - 1)}
          >
            Prev
          </button>
          <span>
            Page {page} of {totalPages}
          </span>
          <button
            className="btn-secondary px-3 py-1"
            disabled={page >= totalPages}
            onClick={() => setPage((p) => p + 1)}
          >
            Next
          </button>
        </div>
      </div>
    </div>
  );
}
