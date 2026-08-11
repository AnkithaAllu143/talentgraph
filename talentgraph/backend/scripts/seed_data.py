"""
Generates a realistic, reproducible synthetic dataset for TalentGraph:
people, skills, clients, projects, and the relationships between them.

Sized to comfortably fit the CognoDB free (c0) tier: a few hundred nodes,
a few thousand relationships.
"""
import random

random.seed(42)

FIRST_NAMES = [
    "Ava", "Liam", "Maya", "Noah", "Zara", "Ethan", "Priya", "Leo", "Nina",
    "Omar", "Grace", "Kenji", "Sofia", "Marcus", "Elena", "Yusuf", "Ines",
    "Diego", "Amara", "Felix", "Lucia", "Theo", "Mei", "Adrian", "Sana",
    "Jasper", "Clara", "Rohan", "Ingrid", "Malik", "Freya", "Kwame", "Tara",
    "Victor", "Nadia", "Simon", "Aiko", "Hassan", "Ruby", "Emil",
]
LAST_NAMES = [
    "Okafor", "Bergman", "Nakamura", "Silva", "Kowalski", "Haddad", "Novak",
    "Rossi", "Larsen", "Mehta", "Fischer", "Torres", "Andersson", "Kaur",
    "Dubois", "Petrov", "Yamamoto", "Osei", "Reyes", "Lindqvist", "Fadel",
    "Costa", "Ivanov", "Chowdhury", "Meyer", "Santos", "Berg", "Hassan",
    "Moreau", "Weiss",
]
TITLES = [
    "Backend Engineer", "Frontend Engineer", "Full-Stack Developer",
    "Data Engineer", "ML Engineer", "DevOps Engineer", "Product Designer",
    "UX Researcher", "Mobile Engineer", "QA Engineer", "Solutions Architect",
    "Data Scientist", "Security Engineer", "Technical Writer",
]
LOCATIONS = [
    "Berlin, DE", "Lisbon, PT", "Bengaluru, IN", "Austin, US", "Nairobi, KE",
    "Warsaw, PL", "Toronto, CA", "Singapore, SG", "Sao Paulo, BR",
    "Manchester, UK", "Krakow, PL", "Tokyo, JP", "Cape Town, ZA",
]

SKILLS = [
    ("React", "Frontend"), ("Vue", "Frontend"), ("TypeScript", "Frontend"),
    ("CSS/Design Systems", "Frontend"), ("Python", "Backend"),
    ("Node.js", "Backend"), ("Go", "Backend"), ("Java", "Backend"),
    ("PostgreSQL", "Data"), ("Neo4j/Cypher", "Data"), ("Kafka", "Data"),
    ("Spark", "Data"), ("TensorFlow", "ML"), ("PyTorch", "ML"),
    ("NLP", "ML"), ("Computer Vision", "ML"), ("AWS", "Infra"),
    ("Kubernetes", "Infra"), ("Terraform", "Infra"), ("CI/CD", "Infra"),
    ("Figma", "Design"), ("User Research", "Design"),
    ("Accessibility", "Design"), ("Penetration Testing", "Security"),
    ("Threat Modeling", "Security"), ("Swift", "Mobile"),
    ("Kotlin", "Mobile"), ("React Native", "Mobile"), ("GraphQL", "Backend"),
    ("Test Automation", "QA"),
]

CLIENTS = [
    ("Northwind Logistics", "Logistics"), ("Havenwell Health", "Healthcare"),
    ("Pinecrest Bank", "Finance"), ("Fernbridge Retail", "Retail"),
    ("Solara Energy", "Energy"), ("Kestrel Media", "Media"),
    ("Loomis Insurance", "Insurance"), ("Brightpath Education", "Education"),
    ("Tidewater Shipping", "Logistics"), ("Ambervale Biotech", "Biotech"),
]

PROJECT_ADJECTIVES = ["Nova", "Atlas", "Beacon", "Horizon", "Summit", "Orbit",
                       "Cascade", "Meridian", "Vantage", "Ember"]
PROJECT_NOUNS = ["Platform", "Migration", "Redesign", "Rollout", "Portal",
                 "Pipeline", "Dashboard", "Rebuild", "Integration", "Launch"]

STATUSES = ["active", "completed", "planned"]


def _full_name():
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"


def build_dataset(n_people=60, n_projects=24):
    people = []
    for i in range(n_people):
        people.append({
            "id": f"person-{i+1}",
            "name": _full_name(),
            "title": random.choice(TITLES),
            "location": random.choice(LOCATIONS),
            "bio": "Independent contractor available for project-based engagements.",
            "years_experience": random.randint(1, 18),
        })

    skills = [{"id": f"skill-{i+1}", "name": name, "category": cat}
              for i, (name, cat) in enumerate(SKILLS)]

    clients = [{"id": f"client-{i+1}", "name": name, "industry": industry}
               for i, (name, industry) in enumerate(CLIENTS)]

    projects = []
    for i in range(n_projects):
        client = random.choice(clients)
        projects.append({
            "id": f"project-{i+1}",
            "name": f"{random.choice(PROJECT_ADJECTIVES)} {random.choice(PROJECT_NOUNS)}",
            "description": "Client engagement scoped and staffed through TalentGraph.",
            "status": random.choice(STATUSES),
            "budget": random.choice([15000, 25000, 40000, 60000, 90000, 120000]),
            "client_id": client["id"],
        })

    # Each person has 3-7 skills at varying proficiency
    has_skill = []
    for p in people:
        for s in random.sample(skills, k=random.randint(3, 7)):
            has_skill.append({
                "person_id": p["id"],
                "skill_id": s["id"],
                "level": random.randint(2, 5),
                "years": random.randint(1, 10),
            })

    # Each project requires 3-5 skills
    requires_skill = []
    for proj in projects:
        for s in random.sample(skills, k=random.randint(3, 5)):
            requires_skill.append({
                "project_id": proj["id"],
                "skill_id": s["id"],
                "min_level": random.randint(2, 4),
                "priority": random.choice(["must", "nice"]),
            })

    # Each project had 2-5 people work on it historically
    worked_on = []
    project_teams = {}
    for proj in projects:
        team = random.sample(people, k=random.randint(2, 5))
        project_teams[proj["id"]] = team
        for person in team:
            worked_on.append({
                "person_id": person["id"],
                "project_id": proj["id"],
                "role": random.choice(["Lead", "Contributor", "Consultant"]),
                "start_date": "2024-01-01",
                "end_date": "2024-06-01",
            })

    # Derive COLLABORATED_WITH from people who shared a project team
    collab_counts = {}
    for team in project_teams.values():
        for i in range(len(team)):
            for j in range(i + 1, len(team)):
                a, b = sorted([team[i]["id"], team[j]["id"]])
                collab_counts[(a, b)] = collab_counts.get((a, b), 0) + 1
    collaborated_with = [
        {"person_a": a, "person_b": b, "projects_together": count}
        for (a, b), count in collab_counts.items()
    ]

    return {
        "people": people,
        "skills": skills,
        "clients": clients,
        "projects": projects,
        "has_skill": has_skill,
        "requires_skill": requires_skill,
        "worked_on": worked_on,
        "collaborated_with": collaborated_with,
    }
