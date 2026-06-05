import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { datasetApi } from "../../api/endpoints";
import { errorMessage } from "../../api/client";
import { useToast } from "../../hooks/useToast";
import type { Dataset } from "../../types";

export function SettingsTab({
  dataset,
  onUpdated,
}: {
  dataset: Dataset;
  onUpdated: () => Promise<void>;
}) {
  const { notify } = useToast();
  const navigate = useNavigate();
  const [status, setStatus] = useState(dataset.status);
  const [visibility, setVisibility] = useState(dataset.visibility);
  const [name, setName] = useState(dataset.name);
  const [description, setDescription] = useState(dataset.description ?? "");
  const [saving, setSaving] = useState(false);

  const save = async () => {
    setSaving(true);
    try {
      await datasetApi.update(dataset.id, { name, description, status, visibility });
      await onUpdated();
      notify("Settings saved", "success");
    } catch (err) {
      notify(errorMessage(err), "error");
    } finally {
      setSaving(false);
    }
  };

  const remove = async () => {
    if (!confirm(`Permanently delete "${dataset.name}" and all its data?`)) return;
    try {
      await datasetApi.remove(dataset.id);
      notify("Dataset deleted", "success");
      navigate("/app");
    } catch (err) {
      notify(errorMessage(err), "error");
    }
  };

  return (
    <div className="max-w-2xl space-y-6">
      <div className="card space-y-4 p-6">
        <h3 className="font-display text-lg font-semibold text-ink">General</h3>
        <div>
          <label className="label">Name</label>
          <input className="input" value={name} onChange={(e) => setName(e.target.value)} />
        </div>
        <div>
          <label className="label">Description</label>
          <textarea
            className="input min-h-[80px]"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
        </div>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="label">Status</label>
            <select
              className="input"
              value={status}
              onChange={(e) => setStatus(e.target.value as Dataset["status"])}
            >
              <option value="draft">Draft</option>
              <option value="active">Active</option>
              <option value="archived">Archived</option>
            </select>
          </div>
          <div>
            <label className="label">Visibility</label>
            <select
              className="input"
              value={visibility}
              onChange={(e) => setVisibility(e.target.value as Dataset["visibility"])}
            >
              <option value="private">Private</option>
              <option value="public">Public</option>
            </select>
          </div>
        </div>
        <button onClick={save} className="btn-primary" disabled={saving}>
          {saving ? "Saving..." : "Save changes"}
        </button>
      </div>

      <div className="card border-red-200 p-6">
        <h3 className="font-display text-lg font-semibold text-red-700">Danger zone</h3>
        <p className="mt-1 text-sm text-slate-500">
          Deleting a dataset removes all its columns, rows, and history. This cannot be undone.
        </p>
        <button onClick={remove} className="btn-danger mt-4">
          Delete dataset
        </button>
      </div>
    </div>
  );
}
