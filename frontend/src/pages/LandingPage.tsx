import { Link } from "react-router-dom";

const useCases = [
  {
    title: "Translation",
    desc: "Build parallel corpora for low-resource language pairs with paired source/target columns.",
  },
  {
    title: "POS Tagging",
    desc: "Collect token-level part-of-speech annotations with strict category validation.",
  },
  {
    title: "Sentiment Analysis",
    desc: "Gather labelled sentiment data with controlled category vocabularies.",
  },
  {
    title: "Text Classification",
    desc: "Assemble clean, reviewer-approved text/label pairs ready for model training.",
  },
];

const features = [
  ["Custom schemas", "Define your own columns, data types, and validation rules per dataset."],
  ["Contributor workflow", "Crowd-collect rows from contributors with server-side validation."],
  ["Reviewer approval", "Approve or reject submissions with required rejection reasons."],
  ["Clean export", "Export only approved rows as CSV or JSONL, ready for ML pipelines."],
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-slate-50">
      {/* Header */}
      <header className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
        <div className="flex items-center gap-2">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-brand-600 font-display text-xl font-bold text-white">
            D
          </div>
          <span className="font-display text-xl font-bold text-ink">DataPlus</span>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/login" className="btn-secondary">
            Log in
          </Link>
          <Link to="/register" className="btn-primary">
            Get started
          </Link>
        </div>
      </header>

      {/* Hero */}
      <section className="relative overflow-hidden">
        <div
          className="pointer-events-none absolute inset-0 opacity-[0.07]"
          style={{
            backgroundImage:
              "radial-gradient(circle at 1px 1px, #0e1726 1px, transparent 0)",
            backgroundSize: "24px 24px",
          }}
        />
        <div className="relative mx-auto max-w-4xl px-6 py-24 text-center">
          <span className="badge bg-brand-100 text-brand-800">
            Low-resource multilingual datasets
          </span>
          <h1 className="mt-6 font-display text-5xl font-bold leading-tight text-ink sm:text-6xl">
            Build clean, validated datasets for the languages the world forgot.
          </h1>
          <p className="mx-auto mt-6 max-w-2xl text-lg text-slate-600">
            DataPlus is a collaborative platform for collecting, validating, reviewing,
            and exporting machine-learning datasets — with custom schemas and contributor
            workflows built in.
          </p>
          <div className="mt-10 flex items-center justify-center gap-4">
            <Link to="/register" className="btn-primary px-6 py-3 text-base">
              Create your first dataset
            </Link>
            <Link to="/login" className="btn-secondary px-6 py-3 text-base">
              I already have an account
            </Link>
          </div>
        </div>
      </section>

      {/* Use cases */}
      <section className="mx-auto max-w-6xl px-6 py-16">
        <h2 className="font-display text-2xl font-bold text-ink">Built for real ML tasks</h2>
        <div className="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {useCases.map((uc) => (
            <div key={uc.title} className="card p-6">
              <h3 className="font-display text-lg font-semibold text-brand-700">{uc.title}</h3>
              <p className="mt-2 text-sm text-slate-600">{uc.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Features */}
      <section className="mx-auto max-w-6xl px-6 pb-24">
        <div className="grid gap-5 sm:grid-cols-2">
          {features.map(([title, desc]) => (
            <div key={title} className="flex gap-4 rounded-xl bg-white p-6 shadow-card">
              <div className="mt-1 h-2 w-2 shrink-0 rounded-full bg-brand-500" />
              <div>
                <h3 className="font-semibold text-ink">{title}</h3>
                <p className="mt-1 text-sm text-slate-600">{desc}</p>
              </div>
            </div>
          ))}
        </div>
      </section>

      <footer className="border-t border-slate-200 py-8 text-center text-sm text-slate-500">
        DataPlus — open dataset infrastructure for low-resource languages.
      </footer>
    </div>
  );
}
