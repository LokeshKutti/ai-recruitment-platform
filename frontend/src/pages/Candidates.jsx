import { useState } from "react";

import { useLoad } from "../api";
import { CandidateTable, Header, label, Loading } from "../ui";

const FILTERS = ["all", "shortlisted", "under_review", "not_shortlisted"];

export default function Candidates() {
  const { data, error } = useLoad("/candidates");
  const [filter, setFilter] = useState("all");
  const [search, setSearch] = useState("");
  if (!data) return <Loading error={error} />;

  const shown = data.filter(
    (c) =>
      (filter === "all" || c.screening_result === filter) &&
      `${c.name} ${c.job_title} ${c.skills.join(" ")}`.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <>
      <Header kicker="Meet the people." title="Candidates" subtitle="Everyone who has been screened" />
      <div className="card p-3">
        <div className="d-flex flex-wrap gap-2 mb-3">
          {FILTERS.map((f) => (
            <button key={f} onClick={() => setFilter(f)}
                    className={`btn btn-sm ${filter === f ? "btn-primary" : "btn-outline-primary"}`}>
              {label(f)} ({f === "all" ? data.length : data.filter((c) => c.screening_result === f).length})
            </button>
          ))}
          <input className="form-control form-control-sm ms-auto" style={{ maxWidth: 260 }}
                 placeholder="Search name, job or skill" aria-label="Search candidates"
                 value={search} onChange={(e) => setSearch(e.target.value)} />
        </div>
        <CandidateTable candidates={shown} />
      </div>
    </>
  );
}
