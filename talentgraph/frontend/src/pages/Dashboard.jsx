import { Link } from "react-router-dom";
import { api } from "../api";
import { useFetch } from "../useFetch";
import { Loading, ErrorState } from "../components/States";

export default function Dashboard() {
  const { data: people, loading: pLoading, error: pError } = useFetch(api.listPeople, []);
  const { data: projects, loading: prLoading, error: prError } = useFetch(api.listProjects, []);

  const loading = pLoading || prLoading;
  const error = pError || prError;

  return (
    <div>
      <div className="page-header">
        <div className="eyebrow">Overview</div>
        <h1>Find the right people, through who they actually know.</h1>
        <p className="lede">
          TalentGraph models freelancers, skills, projects and clients as a graph, so
          staffing a project isn't just a skill-tag match &mdash; it accounts for who has
          worked with a client before, and who they're connected to.
        </p>
      </div>

      {loading && <Loading label="Loading overview" />}
      {error && <ErrorState message={error} />}

      {!loading && !error && (
        <div className="grid grid-3" style={{ marginBottom: 28 }}>
          <StatCard label="People" value={people?.length ?? 0} />
          <StatCard label="Active projects" value={projects?.filter(p => p.status === "active").length ?? 0} />
          <StatCard label="Total projects" value={projects?.length ?? 0} />
        </div>
      )}

      {!loading && !error && (
        <>
          <div className="section-title">Recent projects</div>
          <div className="grid grid-2">
            {projects?.slice(0, 6).map((p) => (
              <Link to={`/projects/${p.id}`} key={p.id} className="card">
                <h3>{p.name}</h3>
                <p style={{ color: "var(--muted)", marginTop: 6, fontSize: 13 }}>
                  {p.client_name}
                </p>
                <span className={`pill status-${p.status}`}>{p.status}</span>
              </Link>
            ))}
          </div>
        </>
      )}
    </div>
  );
}

function StatCard({ label, value }) {
  return (
    <div className="card">
      <div className="section-title" style={{ marginBottom: 6 }}>{label}</div>
      <div style={{ fontFamily: "var(--font-body)", fontWeight: 600, fontSize: 26 }}>{value}</div>
    </div>
  );
}
