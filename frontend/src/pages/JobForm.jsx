/* Editable job description, used for the AI draft and for editing a saved job. */
import { useState } from "react";

const DEGREES = ["none", "diploma", "bachelors", "masters", "phd"];
const toLines = (list) => (list || []).join("\n");
const toList = (text) => text.split(/\n/).map((s) => s.trim()).filter(Boolean);

export default function JobForm({ job, onSave, saveLabel, busy }) {
  const [form, setForm] = useState({
    ...job,
    required_skills: toLines(job.required_skills),
    preferred_skills: toLines(job.preferred_skills),
    responsibilities: toLines(job.responsibilities),
  });

  const input = (name, text, props = {}, width = "col-md-6") => {
    const Tag = props.rows ? "textarea" : "input";
    return (
      <div className={width}>
        <label className="form-label small mb-1" htmlFor={name}>{text}</label>
        <Tag id={name} className="form-control" value={form[name] ?? ""} {...props}
             onChange={(e) => setForm({ ...form, [name]: e.target.value })} />
      </div>
    );
  };

  function submit(event) {
    event.preventDefault();
    onSave({
      ...form,
      openings: Number(form.openings),
      min_experience: Number(form.min_experience),
      required_skills: toList(form.required_skills),
      preferred_skills: toList(form.preferred_skills),
      responsibilities: toList(form.responsibilities),
    });
  }

  return (
    <form className="row g-3" onSubmit={submit}>
      {input("title", "Job title", { required: true })}
      {input("department", "Department")}
      {input("openings", "Openings", { type: "number", min: 1, required: true }, "col-md-4")}
      <div className="col-md-4">
        <label className="form-label small mb-1" htmlFor="min_degree">Minimum degree</label>
        <select id="min_degree" className="form-select" value={form.min_degree}
                onChange={(e) => setForm({ ...form, min_degree: e.target.value })}>
          {DEGREES.map((d) => <option key={d}>{d}</option>)}
        </select>
      </div>
      {input("min_experience", "Experience (years)", { type: "number", min: 0, step: 0.5, required: true }, "col-md-4")}
      {input("summary", "Summary", { rows: 2 }, "col-12")}
      {input("required_skills", "Required skills (one per line)", { rows: 5 })}
      {input("preferred_skills", "Preferred skills (one per line)", { rows: 5 })}
      {input("responsibilities", "Responsibilities (one per line)", { rows: 4 }, "col-12")}
      <div className="col-md-4">
        <label className="form-label small mb-1" htmlFor="status">Status</label>
        <select id="status" className="form-select" value={form.status || "open"}
                onChange={(e) => setForm({ ...form, status: e.target.value })}>
          <option value="open">open</option>
          <option value="closed">closed</option>
        </select>
      </div>
      <div className="col-12">
        <button className="btn btn-primary" disabled={busy}>{busy ? "Saving…" : saveLabel}</button>
      </div>
    </form>
  );
}
