import { useState } from "react";
import type { DatasetColumn, ValidationErrorItem } from "../types";

export function DynamicRowForm({
  columns,
  initial,
  submitting,
  serverErrors,
  submitLabel,
  onSubmit,
  onCancel,
}: {
  columns: DatasetColumn[];
  initial?: Record<string, unknown>;
  submitting: boolean;
  serverErrors?: ValidationErrorItem[];
  submitLabel: string;
  onSubmit: (values: Record<string, unknown>) => void;
  onCancel?: () => void;
}) {
  const [values, setValues] = useState<Record<string, string>>(() => {
    const init: Record<string, string> = {};
    columns.forEach((c) => {
      const v = initial?.[c.name];
      init[c.name] = v == null ? "" : String(v);
    });
    return init;
  });
  const [clientErrors, setClientErrors] = useState<Record<string, string>>({});

  const setField = (name: string, value: string) =>
    setValues((prev) => ({ ...prev, [name]: value }));

  const validateClient = (): boolean => {
    const errs: Record<string, string> = {};
    for (const col of columns) {
      const raw = values[col.name] ?? "";
      const trimmed = raw.trim();
      if (!trimmed) {
        if (col.is_required) errs[col.name] = "This field is required";
        continue;
      }
      if (col.data_type === "number" && isNaN(Number(trimmed))) {
        errs[col.name] = "Must be a number";
      }
      if (
        (col.data_type === "text" || col.data_type === "category") &&
        col.min_length != null &&
        trimmed.length < col.min_length
      ) {
        errs[col.name] = `Minimum length is ${col.min_length} characters`;
      }
      if (
        (col.data_type === "text" || col.data_type === "category") &&
        col.max_length != null &&
        trimmed.length > col.max_length
      ) {
        errs[col.name] = `Maximum length is ${col.max_length} characters`;
      }
    }
    setClientErrors(errs);
    return Object.keys(errs).length === 0;
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!validateClient()) return;
    const payload: Record<string, unknown> = {};
    for (const col of columns) {
      const raw = (values[col.name] ?? "").trim();
      if (!raw) continue;
      if (col.data_type === "number") payload[col.name] = Number(raw);
      else if (col.data_type === "boolean") payload[col.name] = raw === "true";
      else payload[col.name] = raw;
    }
    onSubmit(payload);
  };

  const serverErrorFor = (name: string) =>
    serverErrors?.find((e) => e.field === name)?.message;

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {columns.map((col) => {
        const error = clientErrors[col.name] || serverErrorFor(col.name);
        return (
          <div key={col.id}>
            <label className="label">
              {col.display_name}
              {col.is_required && <span className="ml-1 text-red-500">*</span>}
            </label>
            {col.data_type === "boolean" ? (
              <select
                className="input"
                value={values[col.name] ?? ""}
                onChange={(e) => setField(col.name, e.target.value)}
              >
                <option value="">—</option>
                <option value="true">true</option>
                <option value="false">false</option>
              </select>
            ) : col.data_type === "category" && col.allowed_values ? (
              <select
                className="input"
                value={values[col.name] ?? ""}
                onChange={(e) => setField(col.name, e.target.value)}
              >
                <option value="">—</option>
                {col.allowed_values.map((v) => (
                  <option key={v} value={v}>
                    {v}
                  </option>
                ))}
              </select>
            ) : col.data_type === "number" ? (
              <input
                type="number"
                className="input"
                value={values[col.name] ?? ""}
                onChange={(e) => setField(col.name, e.target.value)}
              />
            ) : (
              <textarea
                className="input min-h-[60px]"
                value={values[col.name] ?? ""}
                onChange={(e) => setField(col.name, e.target.value)}
              />
            )}
            {error && <p className="mt-1 text-xs text-red-600">{error}</p>}
          </div>
        );
      })}
      <div className="flex gap-2">
        <button type="submit" className="btn-primary" disabled={submitting}>
          {submitting ? "Saving..." : submitLabel}
        </button>
        {onCancel && (
          <button type="button" onClick={onCancel} className="btn-secondary">
            Cancel
          </button>
        )}
      </div>
    </form>
  );
}
