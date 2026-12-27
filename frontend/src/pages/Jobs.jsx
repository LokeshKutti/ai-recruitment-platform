import { Link } from "react-router-dom";

import { useLoad } from "../api";
import { Badge, Empty, Header, Loading } from "../ui";

export default function Jobs() {
  const { data, error } = useLoad("/jobs");
  if (!data) return <Loading error={error} />;

  return (
    <>
      <Header kicker="Now hiring." title="Jobs" subtitle="Open a job to upload resumes">
        <Link to="/assistant" className="btn btn-primary"><i className="bi bi-plus-lg me-1" />New job</Link>
      </Header>
      {!data.length && <Empty icon="briefcase">No jobs yet. Create one with the AI Assistant.</Empty>}
      <div className="row g-3">
        {data.map((job) => (
          <div className="col-md-6 col-xl-4" key={job.id}>
            <Link to={`/jobs/${job.id}`} className="card p-3 h-100 text-reset text-decoration-none">
              <div className="d-flex justify-content-between gap-2">
                <h2 className="h6 mb-1">{job.title}</h2>
                <span><Badge value={job.status} /></span>
              </div>
              <div className="small text-secondary mb-2">
                {job.department || "General"} · {job.openings} opening(s)
              </div>
              <div className="small">{job.required_skills.slice(0, 4).join(" · ")}</div>
              <div className="small text-primary mt-auto pt-2">{job.applicants} applicant(s)</div>
            </Link>
          </div>
        ))}
      </div>
    </>
  );
}
