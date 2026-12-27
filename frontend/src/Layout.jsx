import { NavLink, Outlet, useNavigate } from "react-router-dom";

import { clearToken, useLoad } from "./api";
import { Sparkle } from "./ui";

const LINKS = [
  ["/", "speedometer2", "Dashboard"],
  ["/assistant", "chat-dots", "AI Assistant"],
  ["/jobs", "briefcase", "Jobs"],
  ["/candidates", "people", "Candidates"],
  ["/interviews", "mic", "Interviews"],
];

export default function Layout() {
  const navigate = useNavigate();
  const { data: health } = useLoad("/health");

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand"><Sparkle /> TalentDesk</div>
        <nav>
          {LINKS.map(([to, icon, text]) => (
            <NavLink key={to} to={to} end={to === "/"}>
              <i className={`bi bi-${icon}`} /> {text}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-foot">
          {health && (
            <div className="small mb-2">
              AI engine: <strong>{health.ai_provider}</strong>
            </div>
          )}
          <button className="btn btn-sm btn-outline-light w-100"
                  onClick={() => { clearToken(); navigate("/login"); }}>
            Log out
          </button>
        </div>
      </aside>
      <main>
        {health?.ai_provider === "offline" && (
          <div className="alert alert-warning">
            <i className="bi bi-exclamation-triangle me-2" />
            No AI key is set, so basic keyword rules are being used. Add <code>GEMINI_API_KEY</code> to
            <code> backend/.env</code> and restart the backend.
          </div>
        )}
        <Outlet />
      </main>
    </div>
  );
}
