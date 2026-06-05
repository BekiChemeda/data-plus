import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";

const nav = [
  { to: "/app", label: "Dashboard", end: true },
  { to: "/app/datasets/new", label: "Create Dataset", end: false },
];

export function Sidebar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <aside className="flex w-64 flex-col border-r border-slate-200 bg-white">
      <div className="flex h-16 items-center gap-2 border-b border-slate-200 px-6">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-600 font-display text-lg font-bold text-white">
          D
        </div>
        <span className="font-display text-lg font-bold text-ink">DataPlus</span>
      </div>

      <nav className="flex-1 space-y-1 px-3 py-4">
        {nav.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.end}
            className={({ isActive }) =>
              `block rounded-lg px-3 py-2 text-sm font-medium transition ${
                isActive
                  ? "bg-brand-50 text-brand-700"
                  : "text-slate-600 hover:bg-slate-100"
              }`
            }
          >
            {item.label}
          </NavLink>
        ))}
      </nav>

      <div className="border-t border-slate-200 p-4">
        <div className="mb-3">
          <p className="truncate text-sm font-semibold text-ink">{user?.full_name}</p>
          <p className="truncate text-xs text-slate-500">{user?.email}</p>
          <span className="badge mt-1 bg-slate-100 text-slate-600">
            {user?.global_role}
          </span>
        </div>
        <button onClick={handleLogout} className="btn-secondary w-full">
          Sign out
        </button>
      </div>
    </aside>
  );
}
