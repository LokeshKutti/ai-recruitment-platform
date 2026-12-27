/* HR's view of one candidate's interview: scheduling, link, report and decision. */
import { useState } from "react";

import { api } from "../api";
import { Badge } from "../ui";

export default function InterviewPanel({ candidate, reload }) {
  const interview = candidate.interview;
  const [when, setWhen] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(false);

  async function send(path, body) {
    setBusy(true);
    setError("");
    try {
      await api(path, { method: "POST", body });
      await reload();
    } catch (e) {
      setError(e.message);
    }
    setBusy(false);
  }

  const schedule = () =>
    send(`/candidates/${candidate.id}/interview`, {
      scheduled_at: when ? new Date(when).toISOString() : null,
    });

  const link = interview && `${window.location.origin}/interview/${interview.token}`;
  const report = interview?.report;

  return (
    <div className="card p-3 mb-3">
      <div className="d-flex justify-content-between">
        <h2 className="h5">AI interview</h2>
        {interview && <span><Badge value={interview.status} /></span>}
      </div>
      {error && <div className="alert alert-danger py-2">{error}</div>}

      {interview?.status !== "completed" && (
        <div className="d-flex flex-wrap gap-2 align-items-end mb-3">
          <div>
            <label className="form-label small mb-1" htmlFor="when">Date and time (optional)</label>
            <input id="when" type="datetime-local" className="form-control" value={when}
                   onChange={(e) => setWhen(e.target.value)} />
          </div>
          <button className="btn btn-primary" onClick={schedule} disabled={busy}>
            {busy ? "Working…" : interview ? "Change time" : "Schedule interview"}
          </button>
        </div>
      )}

      {interview && interview.status === "scheduled" && (
        <>
          {interview.scheduled_at && (
            <p className="mb-2">Scheduled for {new Date(interview.scheduled_at).toLocaleString()}</p>
          )}
          <label className="form-label small mb-1" htmlFor="link">Send this private link to the candidate</label>
          <div className="input-group mb-3">
            <input id="link" className="form-control" readOnly value={link} />
            <button className="btn btn-outline-primary"
                    onClick={() => navigator.clipboard.writeText(link).then(() => setCopied(true))}>
              {copied ? "Copied" : "Copy"}
            </button>
            <a className="btn btn-outline-primary" href={link} target="_blank" rel="noreferrer">Open</a>
          </div>
          <h3 className="h6">Questions from the job description</h3>
          <ol className="mb-0">{interview.questions.map((q) => <li key={q.question}>{q.question}</li>)}</ol>
        </>
      )}

      {report && (
        <>
          <div className="d-flex flex-wrap gap-3 align-items-center mb-2">
            <span className="h4 text-primary mb-0">{report.overall_score}/100</span>
            <span>AI recommendation: <Badge value={report.recommendation} /></span>
          </div>
          <p>{report.summary}</p>
          <div className="row">
            {[["Strengths", report.strengths], ["Gaps", report.gaps]].map(([title, items]) => (
              <div className="col-md-6" key={title}>
                <h3 className="h6">{title}</h3>
                <ul>{items.map((item) => <li key={item}>{item}</li>)}</ul>
              </div>
            ))}
          </div>
          {interview.questions.map((q, i) => (
            <details key={q.question} className="border rounded p-2 mb-2">
              <summary><strong>{report.answers[i].score}/10</strong> · {q.question}</summary>
              <p className="mt-2 mb-1" style={{ whiteSpace: "pre-wrap" }}>{interview.answers[i]}</p>
              <p className="small text-secondary mb-0">{report.answers[i].feedback}</p>
            </details>
          ))}
          <p className="small text-secondary">
            Evaluated by {report.evaluated_by}. Consent given on {new Date(interview.consent_at).toLocaleString()}.
          </p>

          <div className="border-top pt-3">
            {interview.hr_decision === "pending" ? (
              <div className="d-flex flex-wrap gap-2 align-items-center">
                <strong>Your decision on the AI recommendation:</strong>
                <button className="btn btn-success btn-sm" disabled={busy}
                        onClick={() => send(`/interviews/${interview.id}/decision`, { decision: "approved" })}>
                  Approve
                </button>
                <button className="btn btn-outline-danger btn-sm" disabled={busy}
                        onClick={() => send(`/interviews/${interview.id}/decision`, { decision: "rejected" })}>
                  Reject
                </button>
              </div>
            ) : (
              <span>You <Badge value={interview.hr_decision} /> this recommendation.</span>
            )}
          </div>
        </>
      )}
    </div>
  );
}
