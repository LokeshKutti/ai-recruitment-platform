import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { api, useLoad } from "../api";
import { Badge, Header, label, Loading } from "../ui";
import InterviewPanel from "./InterviewPanel";

const RESULTS = ["shortlisted", "under_review", "not_shortlisted"];
const STATUSES = ["screened", "interview_scheduled", "interview_completed", "selected", "rejected"];

export default function CandidateDetail() {
  const { id } = useParams();
  const { data: c, error, reload } = useLoad(`/candidates/${id}`);
  const [message, setMessage] = useState("");
  const navigate = useNavigate();
  if (!c) return <Loading error={error} />;

  async function update(body) {
    try {
      await api(`/candidates/${id}`, { method: "PATCH", body });
      await reload();
      setMessage("Saved");
    } catch (e) {
      setMessage(e.message);
    }
  }

  async function remove() {
    if (!window.confirm("Delete this candidate and their resume data?")) return;
    await api(`/candidates/${id}`, { method: "DELETE" });
    navigate("/candidates");
  }

  const select = (name, text, options) => (
    <div className="mb-3">
      <label className="form-label small mb-1" htmlFor={name}>{text}</label>
      <select id={name} className="form-select" value={c[name]}
              onChange={(e) => update({ [name]: e.target.value })}>
        {options.map((o) => <option key={o} value={o}>{label(o)}</option>)}
      </select>
    </div>
  );

  const list = (title, items) => (
    <div className="mb-3">
      <h3 className="h6">{title}</h3>
      {items.length
        ? <ul className="mb-0">{items.map((item, i) => <li key={i}>{item}</li>)}</ul>
        : <span className="text-secondary">Not found in the resume</span>}
    </div>
  );

  return (
    <>
      <Header title={c.name} subtitle={[c.job_title, c.email, c.phone].filter(Boolean).join(" · ")}>
        <Badge value={c.screening_result} />
        <Badge value={c.status} />
      </Header>

      <div className="row g-3">
        <div className="col-lg-8">
          <div className="card p-3 mb-3">
            <div className="d-flex justify-content-between">
              <h2 className="h5">Why this score?</h2>
              <span className="h4 text-primary mb-0">{c.score}/100</span>
            </div>
            <table className="table align-middle">
              <tbody>
                {c.score_breakdown.map((p) => (
                  <tr key={p.label}>
                    <td className="fw-semibold">{p.label}</td>
                    <td className="small text-secondary">{p.reason}</td>
                    <td className="text-end text-nowrap">{p.points} / {p.max}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <div className="small text-secondary">
              70 or more with the required degree is shortlisted, 45 or more goes to review.
              Facts were read by: {c.analysed_by}. This is a recommendation; you decide.
            </div>
          </div>

          <InterviewPanel candidate={c} reload={reload} />

          <div className="card p-3">
            <h2 className="h5">Resume details</h2>
            {list("Education", c.education)}
            {list(`Experience (${c.experience_years} years)`, c.experience)}
            <h3 className="h6">Skills</h3>
            <div className="d-flex flex-wrap gap-1 mb-3">
              {c.skills.map((s) => <span key={s} className="badge text-bg-light border">{s}</span>)}
            </div>
            <details>
              <summary>Full text of {c.resume_filename}</summary>
              <pre className="small mt-2 text-wrap" style={{ whiteSpace: "pre-wrap" }}>{c.resume_text}</pre>
            </details>
          </div>
        </div>

        <div className="col-lg-4">
          <div className="card p-3">
            <h2 className="h6">HR review</h2>
            {select("screening_result", "Screening result", RESULTS)}
            {select("status", "Application status", STATUSES)}
            <form onSubmit={(e) => { e.preventDefault(); update({ hr_note: e.target.note.value }); }}>
              <label className="form-label small mb-1" htmlFor="note">Note</label>
              <textarea id="note" name="note" className="form-control mb-2" rows="3" defaultValue={c.hr_note} />
              <button className="btn btn-outline-primary btn-sm">Save note</button>
              <span className="small text-secondary ms-2" role="status">{message}</span>
            </form>
            <hr />
            <button className="btn btn-sm btn-outline-danger" onClick={remove}>Delete candidate</button>
          </div>
        </div>
      </div>
    </>
  );
}
