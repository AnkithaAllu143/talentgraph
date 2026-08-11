import { useState } from "react";
import { api } from "../api";
import { useFetch } from "../useFetch";
import { Loading, ErrorState, EmptyState } from "../components/States";
import PathGraph from "../components/PathGraph";

export default function ConnectionFinder() {
  const { data: people, loading: peopleLoading, error: peopleError } = useFetch(api.listPeople, []);
  const [personA, setPersonA] = useState("");
  const [personB, setPersonB] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [searched, setSearched] = useState(false);

  function findPath() {
    if (!personA || !personB || personA === personB) return;
    setLoading(true);
    setError(null);
    setSearched(true);
    api
      .connectionPath(personA, personB)
      .then(setResult)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }

  return (
    <div>
      <div className="page-header">
        <div className="eyebrow">Connection finder</div>
        <h1>How are two freelancers connected?</h1>
        <p className="lede">
          Traces the shortest chain of past collaborations between any two people &mdash;
          a variable-depth path query the graph handles natively, without knowing in
          advance how many hops it'll take.
        </p>
      </div>

      {peopleLoading && <Loading label="Loading people" />}
      {peopleError && <ErrorState message={peopleError} />}

      {!peopleLoading && !peopleError && (
        <div className="card" style={{ display: "flex", gap: 12, alignItems: "center", flexWrap: "wrap" }}>
          <select value={personA} onChange={(e) => setPersonA(e.target.value)}>
            <option value="">Select person A&hellip;</option>
            {people?.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
          </select>
          <span style={{ color: "var(--muted)" }}>&harr;</span>
          <select value={personB} onChange={(e) => setPersonB(e.target.value)}>
            <option value="">Select person B&hellip;</option>
            {people?.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
          </select>
          <button
            className="btn primary"
            onClick={findPath}
            disabled={!personA || !personB || personA === personB}
          >
            Trace path
          </button>
        </div>
      )}

      <div style={{ marginTop: 24 }}>
        {loading && <Loading label="Tracing connection" />}
        {error && <ErrorState message={error} onRetry={findPath} />}

        {!loading && !error && searched && result && !result.connected && (
          <EmptyState
            title="No connection found"
            hint="These two people haven't collaborated, directly or through anyone else, within 6 hops."
          />
        )}

        {!loading && !error && result?.connected && (
          <div className="card">
            <div className="section-title">
              {result.hops} hop{result.hops === 1 ? "" : "s"} apart
            </div>
            <PathGraph nodes={result.nodes} />
          </div>
        )}

        {!loading && !error && !searched && (
          <EmptyState
            title="Pick two people to trace"
            hint="The path is computed live from the collaboration graph in CognoDB."
          />
        )}
      </div>
    </div>
  );
}
