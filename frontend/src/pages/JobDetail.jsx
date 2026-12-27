import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { api, useLoad } from "../api";
import { CandidateTable, Header, Loading } from "../ui";
import JobForm from "./JobForm";

export default function JobDetail() {
  const { id } = useParams();
  const job = useLoad(`/jobs/${id}`);
  const candidates = useLoad(`/candidates?job_id=${id}`);
  const [progress, setProgress] = useState("");
  const [problems, setProblems] = useState([]);
  const [editing, setEditing] = useState(false);
  const navigate = useNavigate();

  if (!job.data) return <Loading error={job.error} />;

  async function upload(event) {
    const input = event.target;
    const files = [...input.files];
    const failed = [];
    setProblems([]);
    for (const [index, file] of files.entries()) {
      setProgress(`Screening ${index + 1} of ${files.length}: ${file.name}`);
      const body = new FormData();
      body.append("file", file);
      try {
        await api(`/jobs/${id}/resumes`, { method: "POST", body });
      } catch (e) {
        failed.push(`${file.name}: ${e.message}`);
      }
      await candidates.reload();
    }
    input.value = "";
    setProgress("");
    setProblems(failed);
  }

  async function save(body) {
    try {
      job.setData(await api(`/jobs/${id}`, { method: "PUT", body }));
      setEditing(false);
      candidates.reload();
    } catch (e) {
      setProblems([e.message]);
    }
  }

  async function remove() {
    if (!window.confirm("Delete this job and all its candidates?")) return;
    await api(`/jobs/${id}`, { method: "DELETE" });
    navigate("/jobs");
  }

  const j = job.data;
  return (
    <>
      <Header title={j.title} subtitle={`${j.department || "General"} · ${j.openings} opening(s)`}>
        <button className="btn btn-outline-primary" onClick={() => setEditing(!editing)}>
          {editing ? "Close editor" : "Edit job"}
        </button>
        <button className="btn btn-outline-danger" onClick={remove}>Delete</button>
      </Header>

      <div className="card p-3 mb-3">
        {editing ? (
          <JobForm job={j} onSave={save} saveLabel="Save changes" />
        ) : (
          <>
            <p>{j.summary}</p>
            <p className="mb-2"><strong>Minimum:</strong> {j.min_degree} degree, {j.min_experience} year(s)</p>
            <p className="mb-2"><strong>Required:</strong> {j.required_skills.join(", ") || "none"}</p>
            <p className="mb-2"><strong>Preferred:</strong> {j.preferred_skills.join(", ") || "none"}</p>
            <ul className="mb-0">{j.responsibilities.map((r) => <li key={r}>{r}</li>)}</ul>
          </>
        )}
      </div>

      <div className="card p-3">
        <div className="d-flex flex-wrap justify-content-between gap-2 mb-3">
          <div>
            <h2 className="h6 mb-0">Resume screening</h2>
            <div className="small text-secondary">PDF only, up to 5 MB each. Ranked by match score.</div>
          </div>
          <label className={`btn btn-primary ${progress ? "disabled" : ""}`}>
            <i className="bi bi-upload me-1" />Upload resumes
            <input type="file" accept="application/pdf" multiple hidden onChange={upload} disabled={!!progress} />
          </label>
        </div>
        {progress && <div className="alert alert-info py-2">{progress}…</div>}
        {problems.map((p) => <div key={p} className="alert alert-danger py-2">{p}</div>)}
        {candidates.data
          ? <CandidateTable candidates={candidates.data} showJob={false} />
          : <Loading error={candidates.error} />}
      </div>
    </>
  );
}
