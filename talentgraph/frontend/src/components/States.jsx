export function Loading({ label = "Loading" }) {
  return (
    <div className="state-block">
      <div className="spinner" />
      <p style={{ marginTop: 10 }}>{label}...</p>
    </div>
  );
}

export function EmptyState({ title, hint }) {
  return (
    <div className="state-block">
      <div className="glyph">○</div>
      <h3>{title}</h3>
      {hint && <p>{hint}</p>}
    </div>
  );
}

export function ErrorState({ message, onRetry }) {
  return (
    <div className="state-block">
      <div className="glyph" style={{ color: "var(--danger)" }}>!</div>
      <h3>Something went wrong</h3>
      <p>{message}</p>
      {onRetry && (
        <button className="btn" style={{ marginTop: 12 }} onClick={onRetry}>
          Try again
        </button>
      )}
    </div>
  );
}
