import { Link } from "react-router-dom";
import { api } from "../api";
import { useFetch } from "../useFetch";
import { Loading, ErrorState, EmptyState } from "../components/States";

export default function ProjectsList() {
  const { data, loading, error, refetch } = useFetch(api.listProjects, []);

  return (
    <div>
      <div className="page-header">
        <div className="eyebrow">Projects</div>
        <h1>Client engagements</h1>
      </div>

      {loading && <Loading label="Loading projects" />}
      {error && <ErrorState message={error} onRetry={refetch} />}
      {!loading && !error && data?.length === 0 && (
        <EmptyState title="No projects yet" hint="Run the seed script to load sample data." />
      )}

      {!loading && !error && (
        <div className="grid grid-2">
          {data?.map((p) => (
            <Link to={`/projects/${p.id}`} key={p.id} className="card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
                <h3>{p.name}</h3>
                <span className={`pill status-${p.status}`}>{p.status}</span>
              </div>
              <p style={{ color: "var(--muted)", fontSize: 13, marginTop: 8 }}>{p.client_name}</p>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
