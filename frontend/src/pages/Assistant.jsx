import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";

import { api } from "../api";
import { Empty, Header } from "../ui";
import JobForm from "./JobForm";

const EXAMPLE =
  "We need 2 Assistant Professors in Computer Science with a Master's degree and 2 years of teaching experience.";

export default function Assistant() {
  const [messages, setMessages] = useState([
    { from: "bot", text: "Hello! Tell me who you want to hire and I will draft the job description." },
  ]);
  const [text, setText] = useState("");
  const [draft, setDraft] = useState(null);
  const [version, setVersion] = useState(0); // resets the form when the AI sends a new draft
  const [busy, setBusy] = useState(false);
  const chat = useRef(null);
  const navigate = useNavigate();

  useEffect(() => { chat.current.scrollTop = chat.current.scrollHeight; }, [messages, busy]);

  const say = (from, message) => setMessages((all) => [...all, { from, text: message }]);

  async function send(message) {
    if (message.trim().length < 3 || busy) return;
    say("me", message);
    setText("");
    setBusy(true);
    try {
      const data = await api("/assistant", { method: "POST", body: { message, draft } });
      say("bot", data.reply);
      if (data.draft) {
        setDraft(data.draft);
        setVersion((v) => v + 1);
      }
    } catch (e) {
      say("bot", e.message);
    }
    setBusy(false);
  }

  async function save(job) {
    setBusy(true);
    try {
      const saved = await api("/jobs", { method: "POST", body: job });
      navigate(`/jobs/${saved.id}`);
    } catch (e) {
      say("bot", e.message);
      setBusy(false);
    }
  }

  return (
    <>
      <Header kicker="Just ask." title="AI HR Assistant" subtitle="Describe the hire in plain English, then check the draft" />
      <div className="row g-3">
        <div className="col-lg-5">
          <div className="card p-3">
            <div className="chat mb-3" ref={chat}>
              {messages.map((m, i) => <div key={i} className={`bubble ${m.from}`}>{m.text}</div>)}
              {busy && <div className="bubble bot">Thinking…</div>}
            </div>
            {!draft && (
              <button className="btn btn-sm btn-outline-primary mb-2 text-start" onClick={() => send(EXAMPLE)}>
                Try: “{EXAMPLE}”
              </button>
            )}
            <form className="d-flex gap-2" onSubmit={(e) => { e.preventDefault(); send(text); }}>
              <input className="form-control" value={text} onChange={(e) => setText(e.target.value)}
                     aria-label="Message" placeholder={draft ? "Ask for a change…" : "We need…"} />
              <button className="btn btn-primary" disabled={busy} aria-label="Send">
                <i className="bi bi-send" />
              </button>
            </form>
          </div>
        </div>
        <div className="col-lg-7">
          <div className="card p-3">
            <h2 className="h6">Job description draft</h2>
            {draft
              ? <JobForm key={version} job={draft} onSave={save} saveLabel="Save job" busy={busy} />
              : <Empty icon="file-earmark-text">The draft will appear here.</Empty>}
          </div>
        </div>
      </div>
    </>
  );
}
