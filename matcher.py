import re
from time import perf_counter
from algos import AhoCorasick, normalize, padded, run_single_algo
from skills import SKILLS, CATS, PATTERNS

PAT = [p for p, _ in PATTERNS]
PAT_SKILL = [c for _, c in PATTERNS]
CANON = PAT_SKILL
PADDED = padded(PAT)
AC = AhoCorasick(PADDED)

ENGINES = {
    "Naive": lambda t, pats=PADDED: run_single_algo("Naive", t, pats),
    "Rabin-Karp": lambda t, pats=PADDED: run_single_algo("Rabin-Karp", t, pats),
    "KMP": lambda t, pats=PADDED: run_single_algo("KMP", t, pats),
    "Finite Automaton": lambda t, pats=PADDED: run_single_algo("Finite Automaton", t, pats),
    "Aho-Corasick": lambda t, pats=PADDED: AC.search(t),
}
DEFAULT = "Aho-Corasick"


def longest(matches, pats=PADDED):
    # longest match wins: drop a hit whose span lies inside a longer hit (react inside react native)
    spans = sorted({(e - len(pats[p]) + 1, e, p) for e, p in matches}, key=lambda s: (s[0], -s[1]))
    keep, max_end = [], -1
    for a, b, p in spans:
        if b > max_end:
            keep.append((b, p))
        max_end = max(max_end, b)
    return keep


def extract(text, engine=DEFAULT):
    """Return (set of skills found, ops)."""
    t = normalize(text)
    matches, ops = ENGINES[engine](t)
    return {PAT_SKILL[pid] for _, pid in longest(matches)}, ops


def score(resume_skills, req, pref):
    resume_skills, req, pref = set(resume_skills), set(req), set(pref)
    tot = 2 * len(req) + len(pref)
    hit = 2 * len(req & resume_skills) + len(pref & resume_skills)
    return 100.0 * hit / tot if tot else 0.0


_SPLIT = re.compile(r"(good to have|nice to have|preferred|bonus|is a plus|plus points)", re.I)


def jd_skills(text, engine=DEFAULT):
    return sorted(extract(text, engine)[0])


def jd_split(jd, engine=DEFAULT):
    m = _SPLIT.search(jd)
    head, tail = (jd[:m.start()], jd[m.start():]) if m else (jd, "")
    req = jd_skills(head, engine)
    pref = [s for s in jd_skills(tail, engine) if s not in req] if tail else []
    return req, pref


def analyze(text, req, pref, engine=DEFAULT):
    found, ops = extract(text, engine)
    return {
        "score": round(score(found, req, pref), 1),
        "matched": [s for s in req if s in found],
        "matched_preferred": [s for s in pref if s in found],
        "missing": [s for s in req if s not in found],
        "missing_preferred": [s for s in pref if s not in found],
        "skills": sorted(found),
        "ops": ops,
    }


def compare(text):
    t = normalize(text)
    rows = []
    for name, f in ENGINES.items():
        t0 = perf_counter()
        if name == "Aho-Corasick":
            hits, ops = AhoCorasick(PADDED).search(t)   # build time included
        else:
            hits, ops = f(t)
        ms = (perf_counter() - t0) * 1000
        rows.append({"engine": name, "ops": ops, "ms": round(ms, 3), "hits": len(longest(hits))})
    return {"chars": len(t), "patterns": len(PADDED), "rows": rows}
