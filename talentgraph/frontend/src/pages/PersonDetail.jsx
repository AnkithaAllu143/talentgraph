import { useParams } from "react-router-dom";
import { api } from "../api";
import { useFetch } from "../useFetch";
import { Loading, ErrorState } from "../components/States";

export default function PersonDetail() {
  const { id } = useParams();
  const { data, loading, error, refetch } = useFetch(() => api.getPerson(id), [id]);

  if (loading) return <Loading label="Loading profile" />;
  if (error) return <ErrorState message={error} onRetry={refetch} />;
  if (!data) return null;

  return (
    <div>
      <div className="page-header">
        <div className="eyebrow">{data.title}</div>
        <h1>{data.name}</h1>
        <p className="lede">{data.location} &middot; {data.years_experience} years experience</p>
      </div>

      <div className="grid grid-2">
        <div className="card">
          <div className="section-title">Skills</div>
          {data.skills?.filter(s => s.skill).map((s) => (
            <div key={s.skill} className="list-row">
              <span>{s.skill}</span>
              <span style={{ fontFamily: "var(--font-mono)", fontSize: 12, color: "var(--node)" }}>
                level {s.level} &middot; {s.years}y
              </span>
            </div>
          ))}
        </div>

        <div className="card">
          <div className="section-title">Project history</div>
          {data.history?.filter(h => h.project).length === 0 && (
            <p style={{ color: "var(--muted)" }}>No past projects on record.</p>
          )}
          {data.history?.filter(h => h.project).map((h, i) => (
            <div key={i} className="list-row">
              <span>{h.project}</span>
              <span style={{ fontSize: 12, color: "var(--muted)" }}>{h.role} &middot; {h.client}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
