/**
 * Signature visual for TalentGraph: draws the actual path returned by
 * Cypher's shortestPath() as a plain line of nodes -- the one thing a
 * relational result table can't show directly. Kept deliberately flat:
 * a straight connecting line, small circles, no ornament.
 */
export default function PathGraph({ nodes }) {
  if (!nodes || nodes.length === 0) return null;

  const width = 720;
  const r = 5;
  const y = 30;
  const gap = nodes.length > 1 ? (width - 40) / (nodes.length - 1) : 0;
  const positions = nodes.map((_, i) => ({ x: 20 + i * gap, y }));

  return (
    <svg viewBox={`0 0 ${width} 62`} width="100%" height="auto" role="img"
      aria-label="Connection path between people">
      <line
        x1={positions[0].x} y1={y}
        x2={positions[positions.length - 1].x} y2={y}
        stroke="var(--border)"
        strokeWidth="1.5"
      />

      {positions.map((pos, i) => {
        const isEndpoint = i === 0 || i === positions.length - 1;
        return (
          <g key={i} transform={`translate(${pos.x}, ${pos.y})`}>
            <circle
              r={isEndpoint ? r + 2 : r}
              fill={isEndpoint ? "var(--accent)" : "var(--surface)"}
              stroke={isEndpoint ? "var(--accent)" : "var(--border)"}
              strokeWidth="1.5"
            />
            <text
              y="20"
              textAnchor="middle"
              fontFamily="var(--font-body)"
              fontSize="11.5"
              fontWeight={isEndpoint ? "600" : "400"}
              fill={isEndpoint ? "var(--ink)" : "var(--muted)"}
            >
              {nodes[i].name}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
