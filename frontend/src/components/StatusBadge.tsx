import type { ReviewStatus, DatasetStatus } from "../types";

const reviewStyles: Record<ReviewStatus, string> = {
  pending: "bg-amber-100 text-amber-800",
  approved: "bg-brand-100 text-brand-800",
  rejected: "bg-red-100 text-red-700",
};

const datasetStyles: Record<DatasetStatus, string> = {
  draft: "bg-slate-200 text-slate-700",
  active: "bg-brand-100 text-brand-800",
  archived: "bg-slate-300 text-slate-600",
};

export function StatusBadge({ status }: { status: ReviewStatus }) {
  return <span className={`badge ${reviewStyles[status]}`}>{status}</span>;
}

export function DatasetStatusBadge({ status }: { status: DatasetStatus }) {
  return <span className={`badge ${datasetStyles[status]}`}>{status}</span>;
}
