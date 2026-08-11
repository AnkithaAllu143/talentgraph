import { Link } from "react-router-dom";
import { api } from "../api";
import { useFetch } from "../useFetch";
import { Loading, ErrorState, EmptyState } from "../components/States";

export default function PeopleList() {
  const { data, loading, error, refetch } = useFetch(api.listPeople, []);

  return (
    <div>
      <div className="page-header">
        <div className="eyebrow">People</div>
        <h1>Freelancers in the network</h1>
      </div>

      {loading && <Loading label="Loading people" />}
      {error && <ErrorState message={error} onRetry={refetch} />}
      {!loading && !error && data?.length === 0 && (
        <EmptyState title="No people yet" hint="Run the seed script to load sample data." />
      )}

      {!loading && !error && data?.length > 0 && (
        <div className="card" style={{ padding: "4px 20px" }}>
          {data.map((p) => (
            <Link to={`/people/${p.id}`} key={p.id} className="list-row">
              <div>
                <div style={{ fontWeight: 600 }}>{p.name}</div>
                <div style={{ fontSize: 13, color: "var(--muted)" }}>
                  {p.title} &middot; {p.location}
                </div>
              </div>
              <div style={{ textAlign: "right" }}>
                {p.top_skills?.slice(0, 3).map((s) => (
                  <span className="pill" key={s}>{s}</span>
                ))}
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
