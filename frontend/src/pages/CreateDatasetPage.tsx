import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { datasetApi, type DatasetPayload } from "../api/endpoints";
import { errorMessage } from "../api/client";
import { useToast } from "../hooks/useToast";
import { ErrorState } from "../components/States";

const TASK_TYPES = [
  ["translation", "Translation"],
  ["pos_tagging", "POS Tagging"],
  ["sentiment_analysis", "Sentiment Analysis"],
  ["text_classification", "Text Classification"],
  ["other", "Other"],
];

export default function CreateDatasetPage() {
  const navigate = useNavigate();
  const { notify } = useToast();
  const [form, setForm] = useState<DatasetPayload>({
    name: "",
    description: "",
    task_type: "translation",
    source_language: "",
    target_language: "",
    visibility: "private",
  });
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const update = (key: keyof DatasetPayload, value: string) =>
    setForm((prev) => ({ ...prev, [key]: value }));

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const dataset = await datasetApi.create(form);
      notify("Dataset created", "success");
      navigate(`/app/datasets/${dataset.id}`);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl">
      <Link to="/app" className="text-sm text-slate-500 hover:underline">
        ← Back to dashboard
      </Link>
      <h1 className="mt-2 font-display text-3xl font-bold text-ink">Create dataset</h1>
      <p className="mt-1 text-sm text-slate-500">
        Define the metadata. You can add columns and rows on the next screen.
      </p>

      <form onSubmit={handleSubmit} className="card mt-6 space-y-5 p-6">
        {error && <ErrorState message={error} />}
        <div>
          <label className="label">Name</label>
          <input
            required
            className="input"
            value={form.name}
            onChange={(e) => update("name", e.target.value)}
            placeholder="Afaan Oromo to Amharic Translation Dataset"
          />
        </div>
        <div>
          <label className="label">Description</label>
          <textarea
            className="input min-h-[90px]"
            value={form.description}
            onChange={(e) => update("description", e.target.value)}
            placeholder="What is this dataset for?"
          />
        </div>
        <div className="grid gap-5 sm:grid-cols-2">
          <div>
            <label className="label">Task type</label>
            <select
              className="input"
              value={form.task_type}
              onChange={(e) => update("task_type", e.target.value)}
            >
              {TASK_TYPES.map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="label">Visibility</label>
            <select
              className="input"
              value={form.visibility}
              onChange={(e) => update("visibility", e.target.value)}
            >
              <option value="private">Private</option>
              <option value="public">Public</option>
            </select>
          </div>
          <div>
            <label className="label">Source language</label>
            <input
              className="input"
              value={form.source_language}
              onChange={(e) => update("source_language", e.target.value)}
              placeholder="Afaan Oromoo"
            />
          </div>
          <div>
            <label className="label">Target language</label>
            <input
              className="input"
              value={form.target_language}
              onChange={(e) => update("target_language", e.target.value)}
              placeholder="Amharic"
            />
          </div>
        </div>
        <div className="flex justify-end gap-3">
          <Link to="/app" className="btn-secondary">
            Cancel
          </Link>
          <button type="submit" className="btn-primary" disabled={submitting}>
            {submitting ? "Creating..." : "Create dataset"}
          </button>
        </div>
      </form>
    </div>
  );
}
