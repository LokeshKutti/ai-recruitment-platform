/* Small pieces shared by several pages. */
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

/** The saved choice, otherwise the computer's own light/dark setting. */
export function currentTheme() {
  return localStorage.getItem("theme")
    || (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
}

/** Round light/dark button, fixed in the bottom-right corner of every page. */
export function ThemeToggle() {
  const [theme, setTheme] = useState(currentTheme);
  useEffect(() => { document.documentElement.dataset.bsTheme = theme; }, [theme]);
  const next = theme === "dark" ? "light" : "dark";
  return (
    <button type="button" className="theme-toggle" title={`Switch to ${next} mode`}
            aria-label={`Switch to ${next} mode`}
            onClick={() => { localStorage.setItem("theme", next); setTheme(next); }}>
      <i className={`bi bi-${next === "dark" ? "moon-stars" : "sun"}`} />
    </button>
  );
}

/** Atomic-age four-point sparkle. */
export function Sparkle({ className = "" }) {
  return (
    <svg className={`sparkle ${className}`} viewBox="0 0 24 24" aria-hidden="true">
      <path d="M12 0C13 8 16 11 24 12C16 13 13 16 12 24C11 16 8 13 0 12C8 11 11 8 12 0Z" />
    </svg>
  );
}

const BADGES = {
  shortlisted: "success", under_review: "warning", not_shortlisted: "danger",
  screened: "secondary", interview_scheduled: "info", interview_completed: "primary",
  selected: "success", rejected: "danger",
  scheduled: "info", completed: "primary", pending: "warning", approved: "success",
  advance: "success", hold: "warning", do_not_advance: "danger",
  open: "success", closed: "secondary",
};

export const label = (value) =>
  value.replaceAll("_", " ").replace(/^./, (c) => c.toUpperCase());

export function Badge({ value }) {
  const tone = BADGES[value] || "secondary";
  return <span className={`badge rounded-pill bg-${tone}-subtle text-${tone}-emphasis`}>{label(value)}</span>;
}

export function Header({ kicker, title, subtitle, children }) {
  return (
    <div className="d-flex flex-wrap justify-content-between align-items-end gap-3 mb-4">
      <div>
        {kicker && <div className="kicker">{kicker}</div>}
        <h1 className="h3 mb-1">{title}</h1>
        {subtitle && <p className="text-secondary mb-0">{subtitle}</p>}
      </div>
      <div className="d-flex gap-2 flex-wrap">{children}</div>
    </div>
  );
}

export function Loading({ error }) {
  if (error) return <div className="alert alert-danger">{error}</div>;
  return <div className="text-center py-5"><div className="spinner-border text-primary" role="status" /></div>;
}

export function Empty({ icon, children }) {
  return (
    <div className="text-center text-secondary py-5">
      <i className={`bi bi-${icon} fs-1 d-block mb-2`} />
      {children}
    </div>
  );
}

export function Score({ value }) {
  const tone = value >= 70 ? "success" : value >= 45 ? "warning" : "danger";
  return (
    <div className="d-flex align-items-center gap-2 score">
      <div className="progress flex-grow-1" role="progressbar" aria-valuenow={value} aria-valuemin="0" aria-valuemax="100">
        <div className={`progress-bar bg-${tone}`} style={{ width: `${value}%` }} />
      </div>
      <strong>{value}</strong>
    </div>
  );
}

export function CandidateTable({ candidates, showJob = true }) {
  if (!candidates.length) return <Empty icon="people">No candidates yet. Upload resumes on a job page.</Empty>;
  return (
    <div className="table-responsive">
      <table className="table table-hover align-middle mb-0">
        <thead>
          <tr>
            <th>Candidate</th>
            {showJob && <th>Job</th>}
            <th>Match score</th><th>Screening</th><th>Status</th>
          </tr>
        </thead>
        <tbody>
          {candidates.map((c) => (
            <tr key={c.id}>
              <td>
                <Link to={`/candidates/${c.id}`} className="fw-semibold">{c.name}</Link>
                <div className="small text-secondary">{c.email || c.resume_filename}</div>
              </td>
              {showJob && <td>{c.job_title}</td>}
              <td><Score value={c.score} /></td>
              <td><Badge value={c.screening_result} /></td>
              <td><Badge value={c.status} /></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
