import { useState } from "react";
import { columnApi, type ColumnPayload } from "../../api/endpoints";
import { errorMessage } from "../../api/client";
import { useToast } from "../../hooks/useToast";
import type { DatasetColumn, DataType } from "../../types";
import { EmptyState } from "../../components/States";

const DATA_TYPES: DataType[] = ["text", "number", "boolean", "category"];

const emptyForm: ColumnPayload = {
  name: "",
  display_name: "",
  data_type: "text",
  is_required: true,
  min_length: null,
  max_length: null,
  regex_rule: null,
  allowed_values: null,
  order_index: 0,
};

export function ColumnsTab({
  datasetId,
  columns,
  onChange,
}: {
  datasetId: number;
  columns: DatasetColumn[];
  onChange: () => Promise<void>;
}) {
  const { notify } = useToast();
  const [form, setForm] = useState<ColumnPayload>(emptyForm);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [allowedRaw, setAllowedRaw] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const resetForm = () => {
    setForm({ ...emptyForm, order_index: columns.length });
    setAllowedRaw("");
    setEditingId(null);
  };

  const startEdit = (col: DatasetColumn) => {
    setEditingId(col.id);
    setForm({
      name: col.name,
      display_name: col.display_name,
      data_type: col.data_type,
      is_required: col.is_required,
      min_length: col.min_length,
      max_length: col.max_length,
      regex_rule: col.regex_rule,
      allowed_values: col.allowed_values,
      order_index: col.order_index,
    });
    setAllowedRaw((col.allowed_values || []).join(", "));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    const payload: ColumnPayload = {
      ...form,
      allowed_values:
        form.data_type === "category" && allowedRaw.trim()
          ? allowedRaw.split(",").map((s) => s.trim()).filter(Boolean)
          : null,
      min_length: form.min_length || null,
      max_length: form.max_length || null,
      regex_rule: form.regex_rule || null,
    };
    try {
      if (editingId) {
        const { name: _name, ...rest } = payload;
        await columnApi.update(datasetId, editingId, rest);
        notify("Column updated", "success");
      } else {
        await columnApi.create(datasetId, payload);
        notify("Column added", "success");
      }
      await onChange();
      resetForm();
    } catch (err) {
      notify(errorMessage(err), "error");
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (col: DatasetColumn) => {
    if (!confirm(`Delete column "${col.display_name}"?`)) return;
    try {
      await columnApi.remove(datasetId, col.id);
      notify("Column deleted", "success");
      await onChange();
      if (editingId === col.id) resetForm();
    } catch (err) {
      notify(errorMessage(err), "error");
    }
  };

  return (
    <div className="grid gap-6 lg:grid-cols-[1fr_360px]">
      {/* Column list */}
      <div>
        {columns.length === 0 ? (
          <EmptyState
            title="No columns defined"
            description="Add columns to define this dataset's schema and validation rules."
          />
        ) : (
          <div className="space-y-3">
            {columns.map((col) => (
              <div key={col.id} className="card p-4">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-semibold text-ink">{col.display_name}</span>
                      <span className="badge bg-slate-100 text-slate-600">{col.data_type}</span>
                      {col.is_required && (
                        <span className="badge bg-amber-100 text-amber-800">required</span>
                      )}
                    </div>
                    <p className="mt-0.5 font-mono text-xs text-slate-400">{col.name}</p>
                    <div className="mt-2 flex flex-wrap gap-1.5 text-xs text-slate-500">
                      {col.min_length != null && (
                        <span className="rounded bg-slate-100 px-1.5 py-0.5">
                          min {col.min_length}
                        </span>
                      )}
                      {col.max_length != null && (
                        <span className="rounded bg-slate-100 px-1.5 py-0.5">
                          max {col.max_length}
                        </span>
                      )}
                      {col.regex_rule && (
                        <span className="rounded bg-slate-100 px-1.5 py-0.5 font-mono">
                          /{col.regex_rule}/
                        </span>
                      )}
                      {col.allowed_values && (
                        <span className="rounded bg-slate-100 px-1.5 py-0.5">
                          {col.allowed_values.join(" | ")}
                        </span>
                      )}
                    </div>
                  </div>
                  <div className="flex gap-2">
                    <button onClick={() => startEdit(col)} className="text-sm text-brand-700 hover:underline">
                      Edit
                    </button>
                    <button onClick={() => handleDelete(col)} className="text-sm text-red-600 hover:underline">
                      Delete
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Add / edit form */}
      <form onSubmit={handleSubmit} className="card h-fit space-y-4 p-5">
        <h3 className="font-display font-semibold text-ink">
          {editingId ? "Edit column" : "Add column"}
        </h3>
        <div>
          <label className="label">Name (machine)</label>
          <input
            required
            disabled={!!editingId}
            className="input font-mono disabled:bg-slate-100"
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            placeholder="afaan_oromo_text"
          />
        </div>
        <div>
          <label className="label">Display name</label>
          <input
            required
            className="input"
            value={form.display_name}
            onChange={(e) => setForm({ ...form, display_name: e.target.value })}
            placeholder="Afaan Oromo Text"
          />
        </div>
        <div>
          <label className="label">Data type</label>
          <select
            className="input"
            value={form.data_type}
            onChange={(e) => setForm({ ...form, data_type: e.target.value })}
          >
            {DATA_TYPES.map((t) => (
              <option key={t} value={t}>
                {t}
              </option>
            ))}
          </select>
        </div>
        <label className="flex items-center gap-2 text-sm text-slate-700">
          <input
            type="checkbox"
            checked={form.is_required}
            onChange={(e) => setForm({ ...form, is_required: e.target.checked })}
          />
          Required field
        </label>
        {(form.data_type === "text" || form.data_type === "category") && (
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="label">Min length</label>
              <input
                type="number"
                min={0}
                className="input"
                value={form.min_length ?? ""}
                onChange={(e) =>
                  setForm({ ...form, min_length: e.target.value ? Number(e.target.value) : null })
                }
              />
            </div>
            <div>
              <label className="label">Max length</label>
              <input
                type="number"
                min={1}
                className="input"
                value={form.max_length ?? ""}
                onChange={(e) =>
                  setForm({ ...form, max_length: e.target.value ? Number(e.target.value) : null })
                }
              />
            </div>
          </div>
        )}
        {form.data_type === "text" && (
          <div>
            <label className="label">Regex rule (optional)</label>
            <input
              className="input font-mono"
              value={form.regex_rule ?? ""}
              onChange={(e) => setForm({ ...form, regex_rule: e.target.value })}
              placeholder="[A-Za-z ]+"
            />
          </div>
        )}
        {form.data_type === "category" && (
          <div>
            <label className="label">Allowed values (comma-separated)</label>
            <input
              className="input"
              value={allowedRaw}
              onChange={(e) => setAllowedRaw(e.target.value)}
              placeholder="positive, negative, neutral"
            />
          </div>
        )}
        <div className="flex gap-2 pt-1">
          <button type="submit" className="btn-primary flex-1" disabled={submitting}>
            {submitting ? "Saving..." : editingId ? "Save changes" : "Add column"}
          </button>
          {editingId && (
            <button type="button" onClick={resetForm} className="btn-secondary">
              Cancel
            </button>
          )}
        </div>
      </form>
    </div>
  );
}
