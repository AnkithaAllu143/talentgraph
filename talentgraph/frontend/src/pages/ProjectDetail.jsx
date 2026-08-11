import { useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../api";
import { useFetch } from "../useFetch";
import { Loading, ErrorState, EmptyState } from "../components/States";

export default function ProjectDetail() {
  const { id } = useParams();
  const { data: project, loading: pLoading, error: pError, refetch: refetchP } =
    useFetch(() => api.getProject(id), [id]);
  const { data: candidates, loading: cLoading, error: cError, refetch: refetchC } =
    useFetch(() => api.matchCandidates(id), [id]);

  const [selected, setSelected] = useState([]);
  const [gaps, setGaps] = useState(null);
  const [gapsLoading, setGapsLoading] = useState(false);
  const [gapsError, setGapsError] = useState(null);

  function toggleSelected(personId) {
    setSelected((prev) =>
      prev.includes(personId) ? prev.filter((x) => x !== personId) : [...prev, personId]
    );
  }

  function checkGaps() {
    setGapsLoading(true);
    setGapsError(null);
    api
      .skillGaps(id, selected)
      .then(setGaps)
      .catch((e) => setGapsError(e.message))
      .finally(() => setGapsLoading(false));
  }

  if (pLoading) return <Loading label="Loading project" />;
  if (pError) return <ErrorState message={pError} onRetry={refetchP} />;
  if (!project) return null;

  return (
    <div>
      <div className="page-header">
        <div className="eyebrow">{project.client_name} &middot; {project.client_industry}</div>
        <h1>{project.name}</h1>
        <p className="lede">{project.description}</p>
        <span className={`pill status-${project.status}`}>{project.status}</span>
      </div>

      <div className="section-title">Required skills</div>
      <div style={{ marginBottom: 26 }}>
        {project.required_skills?.filter(s => s.skill).map((s) => (
          <span key={s.skill} className={`pill ${s.priority === "must" ? "thread" : ""}`}>
            {s.skill} &middot; min level {s.min_level}
          </span>
        ))}
      </div>

      <div className="section-title">
        Best-matched candidates
      </div>
      <p style={{ color: "var(--muted)", fontSize: 13, marginBottom: 14, maxWidth: "62ch" }}>
        Ranked by skill match, then whether they've already worked for {project.client_name}
        directly, then whether they're connected to someone who has &mdash; a single traversal
        across skills, project history and the collaboration network.
      </p>

      {cLoading && <Loading label="Matching candidates" />}
      {cError && <ErrorState message={cError} onRetry={refetchC} />}
      {!cLoading && !cError && candidates?.length === 0 && (
        <EmptyState title="No matching candidates" hint="No one in the network currently meets this project's required skill levels." />
      )}

      {!cLoading && !cError && candidates?.length > 0 && (
        <div className="card" style={{ padding: "4px 20px", marginBottom: 30 }}>
          {candidates.map((c) => (
            <div key={c.person_id} className="list-row">
              <label style={{ display: "flex", alignItems: "center", gap: 10, cursor: "pointer" }}>
                <input
                  type="checkbox"
                  checked={selected.includes(c.person_id)}
                  onChange={() => toggleSelected(c.person_id)}
                />
                <div>
                  <div style={{ fontWeight: 600 }}>{c.name}</div>
                  <div style={{ fontSize: 12, color: "var(--muted)" }}>{c.title}</div>
                </div>
              </label>
              <div style={{ textAlign: "right", fontSize: 12 }}>
                <div style={{ color: "var(--accent)" }}>{c.matched_skills} matched skills</div>
                {c.worked_for_client_directly && (
                  <div style={{ color: "var(--positive)" }}>worked with client before</div>
                )}
                {!c.worked_for_client_directly && c.connected_colleagues_at_client > 0 && (
                  <div style={{ color: "var(--thread)" }}>
                    {c.connected_colleagues_at_client} connection(s) at client
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      <div className="section-title">Team builder &mdash; find remaining gaps</div>
      <p style={{ color: "var(--muted)", fontSize: 13, marginBottom: 14 }}>
        Select candidates above, then check which required skills are still uncovered
        and who&apos;s best placed to fill them, preferring people already connected to your picks.
      </p>
      <button className="btn primary" onClick={checkGaps} disabled={selected.length === 0}>
        Check gaps for {selected.length} selected
      </button>

      {gapsLoading && <Loading label="Checking skill gaps" />}
      {gapsError && <ErrorState message={gapsError} onRetry={checkGaps} />}
      {gaps && !gapsLoading && (
        <div style={{ marginTop: 18 }}>
          {gaps.length === 0 && (
            <div className="card" style={{ color: "var(--positive)" }}>
              Your selected team covers every required skill.
            </div>
          )}
          {gaps.map((g) => (
            <div key={g.skill_id} className="card" style={{ marginBottom: 10 }}>
              <h3>{g.skill_name} <span style={{ color: "var(--muted)", fontWeight: 400 }}>uncovered</span></h3>
              {g.candidates.length === 0 && (
                <p style={{ color: "var(--muted)", fontSize: 13, marginTop: 8 }}>
                  No one in the network meets this requirement yet.
                </p>
              )}
              {g.candidates.map((c) => (
                <div key={c.person_id} className="list-row">
                  <span>{c.name}</span>
                  <span style={{ fontSize: 12, color: "var(--muted)" }}>
                    level {c.level}{c.team_connections > 0 && ` \u00b7 ${c.team_connections} connection(s) to team`}
                  </span>
                </div>
              ))}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
