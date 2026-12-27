import { Link } from "react-router-dom";

import { useLoad } from "../api";
import { Badge, Empty, Header, Loading } from "../ui";

export default function Interviews() {
  const { data, error } = useLoad("/interviews");
  if (!data) return <Loading error={error} />;

  return (
    <>
      <Header kicker="Let's talk." title="Interviews" subtitle="Track status and review AI reports" />
      <div className="card p-3">
        {!data.length ? (
          <Empty icon="mic">No interviews yet. Schedule one from a candidate page.</Empty>
        ) : (
          <div className="table-responsive">
            <table className="table table-hover align-middle mb-0">
              <thead>
                <tr><th>Candidate</th><th>Job</th><th>When</th><th>Status</th><th>AI advice</th><th>HR decision</th></tr>
              </thead>
              <tbody>
                {data.map((i) => (
                  <tr key={i.id}>
                    <td><Link to={`/candidates/${i.candidate_id}`} className="fw-semibold">{i.candidate_name}</Link></td>
                    <td>{i.job_title}</td>
                    <td>{i.scheduled_at ? new Date(i.scheduled_at).toLocaleString() : "Any time"}</td>
                    <td><Badge value={i.status} /></td>
                    <td>
                      {i.report
                        ? <><Badge value={i.report.recommendation} /> <small>{i.report.overall_score}/100</small></>
                        : "-"}
                    </td>
                    <td>{i.report ? <Badge value={i.hr_decision} /> : "-"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </>
  );
}
