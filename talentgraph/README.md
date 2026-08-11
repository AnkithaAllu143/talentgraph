# TalentGraph

Find the right freelancer for a project — not just by matching skill tags,
but by tracing who has actually worked with a client before, and who they're
connected to. Built on **CognoDB** (openCypher over Bolt) as the graph data
layer, with a FastAPI backend and a React frontend.

## Use case

Staffing agencies and project leads don't just need "someone who knows
Python" — they need to know: *has this person (or someone they trust) worked
with this client before?* That's a network question, not a lookup, and it's
exactly what a graph database is built for.

TalentGraph models:

- **People** — freelancers, with skills and experience
- **Skills** — tagged by category (Frontend, Backend, ML, Infra, …)
- **Projects** — client engagements with required skills
- **Clients** — companies commissioning the work
- and the **relationships** between all of them: who has which skill, who
  worked on what, which project is for which client, and who has previously
  collaborated with whom.

### Why a graph database?

A relational schema can model this data fine — the problem shows up the
moment you ask a *relationship* question:

- **"Who's qualified for this project, and has a trust connection to this
  client?"** In SQL this means a self-join on collaboration history plus a
  join through project history to the client, expressed as several LEFT
  JOINs or a recursive CTE, re-derived for every new question shape. In
  Cypher it's one readable pattern: `(person)-[:HAS_SKILL]->(skill)`,
  `(person)-[:WORKED_ON]->(:Project)-[:FOR_CLIENT]->(client)`, and
  `(person)-[:COLLABORATED_WITH]-(colleague)-[:WORKED_ON]->(:Project)-[:FOR_CLIENT]->(client)`
  — three patterns, matched in a single query, at any depth.
- **"How are these two freelancers connected?"** The path length isn't known
  in advance — it might be 1 hop or 5. SQL needs a recursive CTE with
  cycle-detection to avoid infinite loops on a cyclic collaboration graph.
  Cypher has `shortestPath((a)-[:COLLABORATED_WITH*1..6]-(b))` natively.
- **Traversal cost stays flat as the network grows.** A graph database
  follows relationship pointers directly; a relational database re-joins
  full tables (or maintains expensive indexes) as the join depth increases.

The tradeoff: a graph database isn't the right choice if the dominant
workload is aggregate reporting over flat records (e.g. "total spend per
client last quarter") — that's still a job for rows and `GROUP BY`. TalentGraph
uses CognoDB specifically because its core value proposition — staffing
recommendations — *is* a relationship-traversal problem.

## Data model

```mermaid
graph LR
    Person -->|HAS_SKILL level, years| Skill
    Person -->|WORKED_ON role, start_date, end_date| Project
    Project -->|REQUIRES_SKILL min_level, priority| Skill
    Project -->|FOR_CLIENT| Client
    Person -->|COLLABORATED_WITH projects_together| Person
```

| Node | Key properties |
|---|---|
| `Person` | id, name, title, location, bio, years_experience |
| `Skill` | id, name, category |
| `Project` | id, name, description, status, budget |
| `Client` | id, name, industry |

| Relationship | Properties | Meaning |
|---|---|---|
| `(Person)-[:HAS_SKILL]->(Skill)` | level (1–5), years | proficiency |
| `(Project)-[:REQUIRES_SKILL]->(Skill)` | min_level, priority | staffing requirement |
| `(Person)-[:WORKED_ON]->(Project)` | role, start_date, end_date | project history |
| `(Project)-[:FOR_CLIENT]->(Client)` | — | ownership |
| `(Person)-[:COLLABORATED_WITH]-(Person)` | projects_together | derived from shared project teams |

## Repository structure

```
talentgraph/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI entrypoint, CORS, error handler
│   │   ├── config.py          # env-var configuration (no secrets in code)
│   │   ├── db.py              # Neo4j driver + graceful error wrapping
│   │   ├── queries/cypher.py  # every Cypher query used by the app
│   │   └── routers/           # people / projects / skills / health endpoints
│   ├── scripts/
│   │   ├── seed_data.py       # synthetic dataset generator
│   │   └── seed.py            # idempotent loader (MERGE-based)
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── pages/              # Dashboard, People, Projects, Connection finder
│       ├── components/         # Nav, PathGraph (signature viz), loading/empty/error states
│       └── api.js              # typed fetch client
├── .env.example
└── README.md
```

## The three flagship queries

All queries are parameterised and live in `backend/app/queries/cypher.py`.

**1. Candidate matching (`MATCH_CANDIDATES_FOR_PROJECT`)** — 3+ hop.
Matches people's skills against a project's requirements, then layers on a
trust signal: has this person worked for the client directly (2 hops), or do
they know someone who has (4 hops through `COLLABORATED_WITH`)? Ranked in one
pass. Powers the candidate list on the project page.

**2. Connection finder (`FIND_CONNECTION_PATH`)** — variable-length,
unbounded-depth. `shortestPath((a)-[:COLLABORATED_WITH*1..6]-(b))` finds how
two freelancers are linked through the collaboration network, however many
hops it takes. Powers the Connection Finder page, visualised as a literal
node-and-thread path.

**3. Skill-gap team completion (`FIND_SKILL_GAPS` +
`FIND_CANDIDATES_FOR_SKILL_GAP`)** — given a partially selected team, finds
which required skills are still uncovered, then ranks candidates for each gap
by how many of the already-selected teammates they've previously
collaborated with, keeping the team cohesive. Powers the "team builder"
section of the project page.

## Setup

### 1. Create a CognoDB instance

1. Sign up at [console.cognodb.com/signup](https://console.cognodb.com/signup) (no card needed).
2. Create a free `c0` instance, pick a region.
3. Copy the `bolt+s://…` URI and the generated password for user `cognodb` —
   it's shown once.

### 2. Configure environment variables

```bash
cp .env.example .env
# edit .env with your BOLT_URI and BOLT_PASSWORD
```

### 3. Backend

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# load the seed data (safe to re-run)
python -m scripts.seed

# run the API
uvicorn app.main:app --reload --port 8000
```

Visit `http://localhost:8000/docs` for interactive API docs.

### 4. Frontend

```bash
cd frontend
cp .env.example .env   # VITE_API_URL, defaults to localhost:8000
npm install
npm run dev
```

Visit `http://localhost:5173`.

### 5. Verify

- `GET /api/health` returns `{"database_connected": true}` once CognoDB is
  reachable.
- If the backend can't reach CognoDB (wrong credentials, instance paused),
  every endpoint returns a `503` with a clear message instead of a stack
  trace, and the frontend renders an in-app error state with a retry button.

## Deployment

- **Backend**: any Python host (Render, Railway, Fly.io). Set `BOLT_URI`,
  `BOLT_USER`, `BOLT_PASSWORD`, `CORS_ORIGINS` as environment variables in
  the host's dashboard — never commit them.
- **Frontend**: any static host (Vercel, Netlify, Render static site). Set
  `VITE_API_URL` to the deployed backend URL.

## Screenshots

_Add screenshots of the Dashboard, Project detail (candidate matching), and
Connection Finder pages here once deployed._

## Demo

_Add the hosted demo link and a short screen recording link here before
submitting._
