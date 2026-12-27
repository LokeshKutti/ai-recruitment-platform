/* The candidate's page. Opened with a private link, no login. */
import { useState } from "react";
import { useParams } from "react-router-dom";

import { api, useLoad } from "../api";
import { Loading } from "../ui";

export default function Interview() {
  const { token } = useParams();
  const { data, error } = useLoad(`/interview/${token}`);
  const [answers, setAnswers] = useState({});
  const [consent, setConsent] = useState(false);
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState("");
  const [problem, setProblem] = useState("");

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setProblem("");
    try {
      const reply = await api(`/interview/${token}`, {
        method: "POST",
        body: { consent, answers: data.questions.map((_, i) => answers[i] || "") },
      });
      setDone(reply.message);
    } catch (e) {
      setProblem(e.message);
    }
    setBusy(false);
  }

  return (
    <div className="centered">
      <div className="card p-4 w-100" style={{ maxWidth: 720 }}>
        {!data ? <Loading error={error} /> : done || data.completed ? (
          <div className="text-center py-4">
            <i className="bi bi-check-circle text-success fs-1" />
            <p className="mt-2 mb-0">{done || "This interview has already been submitted."}</p>
          </div>
        ) : (
          <form onSubmit={submit}>
            <h1 className="h4">Interview for {data.job_title}</h1>
            <p className="text-secondary">
              Hello {data.candidate_name}. Answer each question in your own words.
              {data.scheduled_at && ` Scheduled for ${new Date(data.scheduled_at).toLocaleString()}.`}
            </p>
            {data.questions.map((question, i) => (
              <div className="mb-3" key={question}>
                <label className="form-label fw-semibold" htmlFor={`q${i}`}>{i + 1}. {question}</label>
                <textarea id={`q${i}`} className="form-control" rows="4" maxLength="4000" required
                          value={answers[i] || ""}
                          onChange={(e) => setAnswers({ ...answers, [i]: e.target.value })} />
              </div>
            ))}
            <div className="form-check mb-3">
              <input id="consent" type="checkbox" className="form-check-input" required
                     checked={consent} onChange={(e) => setConsent(e.target.checked)} />
              <label className="form-check-label" htmlFor="consent">
                I agree that my typed answers are saved and analysed by an AI system to help HR.
                A person makes the final decision. Nothing is recorded by camera or microphone.
              </label>
            </div>
            {problem && <div className="alert alert-danger py-2">{problem}</div>}
            <button className="btn btn-primary" disabled={busy}>
              {busy ? "Submitting…" : "Submit interview"}
            </button>
          </form>
        )}
      </div>
    </div>
  );
}
