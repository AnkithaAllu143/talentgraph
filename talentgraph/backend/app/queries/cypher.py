"""
Every Cypher query used by the app lives here, fully parameterised.
No string concatenation of user input into Cypher, ever.
"""

# ---------------------------------------------------------------------------
# Basic browsing queries (support the "explore" UI for non-technical users)
# ---------------------------------------------------------------------------

LIST_PEOPLE = """
MATCH (p:Person)
OPTIONAL MATCH (p)-[:HAS_SKILL]->(s:Skill)
RETURN p.id AS id, p.name AS name, p.title AS title, p.location AS location,
       p.years_experience AS years_experience,
       collect(DISTINCT s.name)[0..6] AS top_skills
ORDER BY p.name
"""

LIST_PROJECTS = """
MATCH (proj:Project)-[:FOR_CLIENT]->(c:Client)
RETURN proj.id AS id, proj.name AS name, proj.description AS description,
       proj.status AS status, c.name AS client_name
ORDER BY proj.name
"""

LIST_SKILLS = """
MATCH (s:Skill)
OPTIONAL MATCH (p:Person)-[:HAS_SKILL]->(s)
RETURN s.id AS id, s.name AS name, s.category AS category, count(p) AS people_count
ORDER BY s.category, s.name
"""

GET_PERSON = """
MATCH (p:Person {id: $person_id})
OPTIONAL MATCH (p)-[hs:HAS_SKILL]->(s:Skill)
OPTIONAL MATCH (p)-[wo:WORKED_ON]->(proj:Project)-[:FOR_CLIENT]->(c:Client)
RETURN p.id AS id, p.name AS name, p.title AS title, p.location AS location,
       p.bio AS bio, p.years_experience AS years_experience,
       collect(DISTINCT {skill: s.name, level: hs.level, years: hs.years}) AS skills,
       collect(DISTINCT {project: proj.name, role: wo.role, client: c.name}) AS history
"""

GET_PROJECT = """
MATCH (proj:Project {id: $project_id})-[:FOR_CLIENT]->(c:Client)
OPTIONAL MATCH (proj)-[rs:REQUIRES_SKILL]->(s:Skill)
RETURN proj.id AS id, proj.name AS name, proj.description AS description,
       proj.status AS status, proj.budget AS budget,
       c.id AS client_id, c.name AS client_name, c.industry AS client_industry,
       collect(DISTINCT {skill: s.name, skill_id: s.id, min_level: rs.min_level,
                          priority: rs.priority}) AS required_skills
"""

# ---------------------------------------------------------------------------
# Flagship query 1: candidate matching (multi-hop, ranked)
#
# Why this is awkward in SQL: it combines (a) a set-overlap match between a
# person's skills and a project's required skills, weighted by proficiency,
# with (b) a *variable-depth trust signal* -- has this person worked for the
# client directly (2 hops: Person->Project->Client), or do they know someone
# who has (4 hops, through a COLLABORATED_WITH edge)? Expressing "prefer
# direct experience, fall back to a friend-of-a-friend signal" as one ranked
# query needs recursive CTEs and several LEFT JOINs in SQL; here it is a
# single pattern-matching query.
# ---------------------------------------------------------------------------
MATCH_CANDIDATES_FOR_PROJECT = """
MATCH (proj:Project {id: $project_id})-[:FOR_CLIENT]->(client:Client)
MATCH (proj)-[req:REQUIRES_SKILL]->(skill:Skill)
MATCH (person:Person)-[has:HAS_SKILL]->(skill)
WHERE has.level >= req.min_level
WITH proj, client, person,
     count(DISTINCT skill) AS matched_skills,
     sum(has.level) AS skill_strength,
     collect(DISTINCT skill.name) AS matched_skill_names
OPTIONAL MATCH (person)-[:WORKED_ON]->(:Project)-[:FOR_CLIENT]->(client)
WITH proj, client, person, matched_skills, skill_strength, matched_skill_names,
     count(*) > 0 AS worked_for_client_directly
OPTIONAL MATCH (person)-[:COLLABORATED_WITH]-(colleague:Person)
              -[:WORKED_ON]->(:Project)-[:FOR_CLIENT]->(client)
WITH proj, client, person, matched_skills, skill_strength, matched_skill_names,
     worked_for_client_directly,
     count(DISTINCT colleague) AS connected_colleagues_at_client
RETURN person.id AS person_id, person.name AS name, person.title AS title,
       matched_skills, matched_skill_names, skill_strength,
       worked_for_client_directly, connected_colleagues_at_client
ORDER BY matched_skills DESC, worked_for_client_directly DESC,
         connected_colleagues_at_client DESC, skill_strength DESC
LIMIT 15
"""

# ---------------------------------------------------------------------------
# Flagship query 2: shortest connection path between two people
#
# Why this is awkward in SQL: an unbounded-depth "how are these two rows
# connected through a self-referencing join table" query needs a recursive
# CTE with cycle detection in SQL. In Cypher it's a native shortestPath()
# over a variable-length pattern.
# ---------------------------------------------------------------------------
FIND_CONNECTION_PATH = """
MATCH (a:Person {id: $person_a_id}), (b:Person {id: $person_b_id})
MATCH path = shortestPath((a)-[:COLLABORATED_WITH*1..6]-(b))
RETURN [n IN nodes(path) | {id: n.id, name: n.name, title: n.title}] AS nodes,
       length(path) AS hops
"""

# ---------------------------------------------------------------------------
# Flagship query 3: skill-gap completion for a partially staffed project
#
# Given a project and a set of already-selected people, find which required
# skills are still uncovered, then rank candidates for those gaps by how
# well-connected they already are to the selected team (2-hop
# COLLABORATED_WITH), so the team stays a cohesive, trusted group.
# ---------------------------------------------------------------------------
FIND_SKILL_GAPS = """
MATCH (proj:Project {id: $project_id})-[req:REQUIRES_SKILL]->(skill:Skill)
WHERE NOT EXISTS {
  MATCH (selected:Person)-[has:HAS_SKILL]->(skill)
  WHERE selected.id IN $selected_person_ids AND has.level >= req.min_level
}
RETURN skill.id AS skill_id, skill.name AS skill_name, req.min_level AS min_level,
       req.priority AS priority
"""

FIND_CANDIDATES_FOR_SKILL_GAP = """
MATCH (skill:Skill {id: $skill_id})
MATCH (candidate:Person)-[has:HAS_SKILL]->(skill)
WHERE has.level >= $min_level AND NOT candidate.id IN $selected_person_ids
OPTIONAL MATCH (candidate)-[:COLLABORATED_WITH]-(teammate:Person)
WHERE teammate.id IN $selected_person_ids
WITH candidate, has.level AS level, count(DISTINCT teammate) AS team_connections
RETURN candidate.id AS person_id, candidate.name AS name, candidate.title AS title,
       level, team_connections
ORDER BY team_connections DESC, level DESC
LIMIT 10
"""

# ---------------------------------------------------------------------------
# Small graph-shape query used to render the SVG connection visual on the
# frontend (nodes + edges around a person, 2 hops out).
# ---------------------------------------------------------------------------
GET_PERSON_NEIGHBORHOOD = """
MATCH (p:Person {id: $person_id})
OPTIONAL MATCH (p)-[:COLLABORATED_WITH]-(colleague:Person)
OPTIONAL MATCH (p)-[:HAS_SKILL]->(skill:Skill)
RETURN p.id AS center_id, p.name AS center_name,
       collect(DISTINCT {id: colleague.id, name: colleague.name}) AS colleagues,
       collect(DISTINCT {id: skill.id, name: skill.name}) AS skills
"""
