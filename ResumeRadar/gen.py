import random
from skills import SKILLS, CATS, PATTERNS, S

ROLES = {
    "Backend Developer": ["Programming Languages", "Databases", "Cloud and DevOps", "More Technologies", "Computer Science Core"],
    "Data Scientist": ["Programming Languages", "Data Science and AI", "Databases", "Computer Science Core"],
    "DevOps Engineer": ["Cloud and DevOps", "Tools and Practices", "Programming Languages", "Security"],
    "Frontend Developer": ["Web and Frontend", "Programming Languages", "Testing and QA", "Tools and Practices"],
    "Embedded Engineer": ["Mobile and Embedded", "Programming Languages", "Computer Science Core", "Tools and Practices"],
    "Security Analyst": ["Security", "Cloud and DevOps", "Computer Science Core", "Programming Languages"],
    "ML Engineer": ["Data Science and AI", "Programming Languages", "Cloud and DevOps", "Computer Science Core"],
    "QA Engineer": ["Testing and QA", "Programming Languages", "Tools and Practices", "Web and Frontend"],
}

FORMS = {}
for p, c in PATTERNS:
    FORMS.setdefault(c, []).append(p)

TEMPLATES = [
    "Worked with {} during internships and projects.",
    "Strong knowledge of {}.",
    "Built several applications using {}.",
    "Comfortable using {} on real tasks.",
    "Familiar with {} from coursework.",
    "Used {} while collaborating with a small group.",
    "Skilled in {}.",
    "Completed lab work that involved {}.",
]

# near-miss sentences; second item is the skill (if any) that is genuinely written in it
FILLERS = [
    ("Fluent in JavaScript and MySQL for everyday work.", ["javascript", "mysql"]),
    ("Active on GitHub with open source contributions.", ["github"]),
    ("Earned the trust of my peers through steady results.", []),
    ("Rusty on older tools but learning quickly.", []),
    ("Prefers a reactive approach to bug reports.", []),
    ("A go-getter who takes initiative in group projects.", []),
    ("Always comfortable with deadlines.", []),
    ("Handled express delivery logistics for a college fest.", []),   # homonym trap
]


def surface(rng, skill):
    s = rng.choice(FORMS[skill])
    return rng.choice([s, s.title(), s.upper(), s])


def make_resume(rng):
    role = rng.choice(list(ROLES))
    pool = [s for c in ROLES[role] for s in S[c]]
    pool = [e.split("|")[0] for e in pool]
    picked = set(rng.sample(pool, min(len(pool), rng.randint(8, 24))))
    picked |= set(rng.sample(SKILLS, rng.randint(1, 4)))
    lines = ["Engineering student looking for a role to grow and contribute.", "Final year student at a reputed college."]
    for s in picked:
        lines.append(rng.choice(TEMPLATES).format(surface(rng, s)))
    for _ in range(rng.randint(1, 3)):
        sent, extra = rng.choice(FILLERS)
        lines.append(sent)
        picked |= set(extra)
    rng.shuffle(lines)
    return {"role": role, "text": " ".join(lines), "truth": sorted(picked)}


def make_jd(rng):
    role = rng.choice(list(ROLES))
    pool = [e.split("|")[0] for c in ROLES[role] for e in S[c]]
    chosen = rng.sample(pool, rng.randint(9, 15))
    nreq = rng.randint(6, 9)
    req, pref = chosen[:nreq], chosen[nreq:nreq + rng.randint(3, 6)]
    text = "We are hiring for an engineering position. Required skills: %s. Good to have: %s." % (
        ", ".join(req), ", ".join(pref))
    return {"role": role, "text": text, "required": sorted(req), "preferred": sorted(pref)}


def make_corpus(seed=7, n_resumes=200, n_jds=20):
    rng = random.Random(seed)
    return [make_resume(rng) for _ in range(n_resumes)], [make_jd(rng) for _ in range(n_jds)]
