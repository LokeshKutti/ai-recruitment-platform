import { Link } from "react-router-dom";

import { useLoad } from "../api";
import { CandidateTable, Header, Loading } from "../ui";

const STEPS = [
  ["/assistant", "chat-dots", "Describe the job", "The AI drafts it"],
  ["/jobs", "file-earmark-pdf", "Upload resumes", "Ranked with reasons"],
  ["/interviews", "mic", "Interview and decide", "You have the final say"],
];

export default function Dashboard() {
  const { data, error } = useLoad("/dashboard");
  if (!data) return <Loading error={error} />;

  const stats = [
    ["briefcase", "Open jobs", data.open_jobs, "/jobs"],
    ["people", "Applicants", data.applicants, "/candidates"],
    ["person-check", "Shortlisted", data.screening.shortlisted, "/candidates"],
    ["hourglass-split", "Under review", data.screening.under_review, "/candidates"],
    ["calendar-event", "Interviews scheduled", data.interviews.scheduled, "/interviews"],
    ["clipboard-check", "Reports awaiting your review", data.awaiting_review, "/interviews"],
  ];

  return (
    <>
      <Header kicker="Good to see you." title="Dashboard" subtitle="Jobs, applicants and interviews at a glance">
        <Link to="/assistant" className="btn btn-primary"><i className="bi bi-plus-lg me-1" />New job</Link>
      </Header>
      <ol className="steps card mb-4">
        {STEPS.map(([to, icon, text, hint], i) => (
          <li key={text}>
            <Link to={to}>
              <span className="medallion"><i className={`bi bi-${icon}`} /><b>{i + 1}</b></span>
              <strong>{text}</strong>
              <small>{hint}</small>
            </Link>
          </li>
        ))}
      </ol>
      <div className="row g-3 mb-4">
        {stats.map(([icon, text, value, to]) => (
          <div className="col-6 col-xl-4" key={text}>
            <Link to={to} className="card p-3 stat text-reset text-decoration-none h-100">
              <i className={`bi bi-${icon}`} />
              <div className="value">{value}</div>
              <div className="text-secondary small">{text}</div>
            </Link>
          </div>
        ))}
      </div>
      <div className="card p-3">
        <h2 className="h6">Latest applicants</h2>
        <CandidateTable candidates={data.recent} />
      </div>
    </>
  );
}
