"""
Loads the synthetic TalentGraph dataset into CognoDB.

Usage:
    cd backend
    pip install -r requirements.txt
    cp ../.env.example ../.env   # then fill in BOLT_URI / BOLT_PASSWORD
    python -m scripts.seed

Safe to re-run: every write uses MERGE, so running this twice will not
create duplicate nodes or relationships.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from neo4j import GraphDatabase  # noqa: E402
from dotenv import load_dotenv  # noqa: E402

from scripts.seed_data import build_dataset  # noqa: E402

load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", ".env"))

CONSTRAINTS = [
    "CREATE CONSTRAINT person_id IF NOT EXISTS FOR (p:Person) REQUIRE p.id IS UNIQUE",
    "CREATE CONSTRAINT skill_id IF NOT EXISTS FOR (s:Skill) REQUIRE s.id IS UNIQUE",
    "CREATE CONSTRAINT client_id IF NOT EXISTS FOR (c:Client) REQUIRE c.id IS UNIQUE",
    "CREATE CONSTRAINT project_id IF NOT EXISTS FOR (proj:Project) REQUIRE proj.id IS UNIQUE",
]

MERGE_PEOPLE = """
UNWIND $rows AS row
MERGE (p:Person {id: row.id})
SET p.name = row.name, p.title = row.title, p.location = row.location,
    p.bio = row.bio, p.years_experience = row.years_experience
"""

MERGE_SKILLS = """
UNWIND $rows AS row
MERGE (s:Skill {id: row.id})
SET s.name = row.name, s.category = row.category
"""

MERGE_CLIENTS = """
UNWIND $rows AS row
MERGE (c:Client {id: row.id})
SET c.name = row.name, c.industry = row.industry
"""

MERGE_PROJECTS = """
UNWIND $rows AS row
MERGE (proj:Project {id: row.id})
SET proj.name = row.name, proj.description = row.description,
    proj.status = row.status, proj.budget = row.budget
WITH proj, row
MATCH (c:Client {id: row.client_id})
MERGE (proj)-[:FOR_CLIENT]->(c)
"""

MERGE_HAS_SKILL = """
UNWIND $rows AS row
MATCH (p:Person {id: row.person_id}), (s:Skill {id: row.skill_id})
MERGE (p)-[r:HAS_SKILL]->(s)
SET r.level = row.level, r.years = row.years
"""

MERGE_REQUIRES_SKILL = """
UNWIND $rows AS row
MATCH (proj:Project {id: row.project_id}), (s:Skill {id: row.skill_id})
MERGE (proj)-[r:REQUIRES_SKILL]->(s)
SET r.min_level = row.min_level, r.priority = row.priority
"""

MERGE_WORKED_ON = """
UNWIND $rows AS row
MATCH (p:Person {id: row.person_id}), (proj:Project {id: row.project_id})
MERGE (p)-[r:WORKED_ON]->(proj)
SET r.role = row.role, r.start_date = row.start_date, r.end_date = row.end_date
"""

MERGE_COLLABORATED_WITH = """
UNWIND $rows AS row
MATCH (a:Person {id: row.person_a}), (b:Person {id: row.person_b})
MERGE (a)-[r:COLLABORATED_WITH]-(b)
SET r.projects_together = row.projects_together
"""


def run(driver, cypher, rows=None):
    with driver.session() as session:
        if rows is not None:
            session.run(cypher, rows=rows)
        else:
            session.run(cypher)


def main():
    uri = os.environ.get("BOLT_URI")
    user = os.environ.get("BOLT_USER", "cognodb")
    password = os.environ.get("BOLT_PASSWORD")

    if not uri or not password:
        print("ERROR: BOLT_URI and BOLT_PASSWORD must be set (see .env.example).")
        sys.exit(1)

    print(f"Connecting to {uri} ...")
    driver = GraphDatabase.driver(uri, auth=(user, password))
    driver.verify_connectivity()
    print("Connected.")

    data = build_dataset()

    print("Applying constraints...")
    for stmt in CONSTRAINTS:
        run(driver, stmt)

    steps = [
        ("People", MERGE_PEOPLE, data["people"]),
        ("Skills", MERGE_SKILLS, data["skills"]),
        ("Clients", MERGE_CLIENTS, data["clients"]),
        ("Projects", MERGE_PROJECTS, data["projects"]),
        ("HAS_SKILL", MERGE_HAS_SKILL, data["has_skill"]),
        ("REQUIRES_SKILL", MERGE_REQUIRES_SKILL, data["requires_skill"]),
        ("WORKED_ON", MERGE_WORKED_ON, data["worked_on"]),
        ("COLLABORATED_WITH", MERGE_COLLABORATED_WITH, data["collaborated_with"]),
    ]
    for label, cypher, rows in steps:
        run(driver, cypher, rows)
        print(f"  {label}: {len(rows)} rows loaded")

    driver.close()
    print("Seed complete.")


if __name__ == "__main__":
    main()
