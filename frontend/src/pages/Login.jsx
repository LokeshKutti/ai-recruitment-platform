import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { api, setToken } from "../api";
import { Sparkle } from "../ui";

export default function Login() {
  const [form, setForm] = useState({ username: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const navigate = useNavigate();

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const { token } = await api("/login", { method: "POST", body: form });
      setToken(token);
      navigate("/");
    } catch (e) {
      setError(e.message);
      setBusy(false);
    }
  }

  const field = (name, type, text) => (
    <div className="mb-3">
      <label className="form-label" htmlFor={name}>{text}</label>
      <input id={name} type={type} className="form-control" required value={form[name]}
             onChange={(e) => setForm({ ...form, [name]: e.target.value })} />
    </div>
  );

  return (
    <div className="centered">
      <form className="card p-4" style={{ width: 360 }} onSubmit={submit}>
        <div className="text-center mb-3">
          <Sparkle />
          <div className="kicker">Meet TalentDesk.</div>
          <h1 className="h4 mb-1">Your AI Recruiter</h1>
          <p className="eyebrow mb-0">HR sign in</p>
        </div>
        {error && <div className="alert alert-danger py-2">{error}</div>}
        {field("username", "text", "Username")}
        {field("password", "password", "Password")}
        <button className="btn btn-primary" disabled={busy}>{busy ? "Signing in…" : "Sign in"}</button>
      </form>
    </div>
  );
}
