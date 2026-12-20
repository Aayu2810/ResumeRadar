"""Runs every experiment of the report and writes results.json (and figures/ if matplotlib exists).
Usage: python evaluate.py          full run (a few minutes in pure Python)
       python evaluate.py --quick  smaller sizes, for a fast check
"""
import json
import os
import random
import sys
from time import perf_counter

from algos import AhoCorasick, normalize, run_single_algo
from gen import make_corpus
from matcher import CANON, ENGINES, PADDED, PAT, extract, jd_split, longest, score

QUICK = "--quick" in sys.argv
ENG = ["Naive", "Rabin-Karp", "KMP", "Finite Automaton", "Aho-Corasick"]


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
    return 1.0 if den == 0 else num / den


def agreement(resumes):
    rng = random.Random(1)
    same = 0
    for _ in range(1000):
        t = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 60)))
        pats = ["".join(rng.choice("abcd") for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(1, 4))]
        sets = [set(run_single_algo(e, t, pats)[0]) for e in ENG[:4]]
        sets.append(set(AhoCorasick(pats).search(t)[0]))
        same += all(s == sets[0] for s in sets)
    same_res = 0
    for r in resumes[:20]:
        outs = [extract(r["text"], e)[0] for e in ENG]
        same_res += all(o == outs[0] for o in outs)
    return {"random_cases": 1000, "random_identical": same, "resumes": 20, "resume_identical": same_res}


def quality(resumes):
    base = {"tp": 0, "fp": 0, "fn": 0}
    ours = {"tp": 0, "fp": 0, "fn": 0}
    fp_words = {}
    for r in resumes:
        truth = set(r["truth"])
        t = normalize(r["text"]).strip()
        sub = {c for p, c in zip(PAT, CANON) if p in t}      # plain substring search
        found = set(extract(r["text"])[0])
        for d, got in ((base, sub), (ours, found)):
            d["tp"] += len(truth & got)
            d["fp"] += len(got - truth)
            d["fn"] += len(truth - got)
        for s in sub - truth:
            fp_words[s] = fp_words.get(s, 0) + 1
    for d in (base, ours):
        p = d["tp"] / (d["tp"] + d["fp"])
        rc = d["tp"] / (d["tp"] + d["fn"])
        d.update(precision=round(p, 4), recall=round(rc, 4), f1=round(2 * p * rc / (p + rc), 4))
    top = sorted(fp_words.items(), key=lambda x: -x[1])[:8]
    return {"substring": base, "boundary_aware": ours, "substring_fp_top": top}


def ranking(resumes, jds):
    rho, overlap, recall = [], [], []
    for jd in jds:
        req, pref = jd_split(jd["text"])
        recall.append(len(set(req) & set(jd["required"])) / len(jd["required"]))
        a = [score(extract(r["text"])[0], req, pref) for r in resumes]
        b = [score(r["truth"], jd["required"], jd["preferred"]) for r in resumes]
        rho.append(spearman(a, b))
        top = lambda s: set(sorted(range(len(s)), key=lambda i: (-s[i], i))[:5])
        overlap.append(len(top(a) & top(b)) / 5)
    n = len(jds)
    return {"mean_spearman": round(sum(rho) / n, 4), "mean_top5_overlap": round(sum(overlap) / n, 2),
            "jd_required_recall": round(sum(recall) / n, 2)}


def corpus_text(resumes, n):
    s = " ".join(normalize(r["text"]).strip() for r in resumes)
    while len(s) < n:
        s += " " + s
    return " " + s[:n] + " "


def timed(name, text, pats):
    t0 = perf_counter()
    if name == "Aho-Corasick":
        ac = AhoCorasick(pats)
        hits, ops = ac.search(text)
    else:
        hits, ops = run_single_algo(name, text, pats)
    return ops, round((perf_counter() - t0) * 1000, 2), len(longest(hits, pats))


def bench_k(resumes):
    n = 5000 if QUICK else 20000
    ks = [50, 100, 200, 404] if QUICK else [50, 100, 200, 300, 404]
    text = corpus_text(resumes, n)
    rng = random.Random(1)
    out = []
    for k in ks:
        pats = [PADDED[i] for i in rng.sample(range(len(PADDED)), k)]
        row = {"k": k}
        for e in ENG:
            ops, ms, _ = timed(e, text, pats)
            row[e] = {"ops": ops, "ms": ms}
        out.append(row)
        print("k =", k, {e: row[e]["ops"] for e in ENG})
    return out


def bench_n(resumes):
    sizes = [1000, 2000, 4000] if QUICK else [5000, 10000, 20000, 30000, 40000]
    out = []
    for n in sizes:
        text = corpus_text(resumes, n)
        row = {"n": n}
        for e in ENG:
            ops, ms, _ = timed(e, text, PADDED)
            row[e] = {"ops": ops, "ms": ms}
        out.append(row)
        print("n =", n, {e: row[e]["ms"] for e in ENG})
    return out


def per_resume(resumes):
    rows = {}
    for e in ENG:
        ops = ms = 0
        for r in resumes[:20]:
            t0 = perf_counter()
            _, o = extract(r["text"], e)
            ms += (perf_counter() - t0) * 1000
            ops += o
        rows[e] = {"ops": round(ops / 20), "ms": round(ms / 20, 3)}
    return rows


def figures(res):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    os.makedirs("figures", exist_ok=True)
    for key, xk, yk, fn, title in (("bench_k", "k", "ops", "fig4_ops_vs_k.png", "Character operations vs number of patterns"),
                                   ("bench_n", "n", "ms", "fig5_time_vs_n.png", "Time (ms) vs text length"),
                                   ("bench_k", "k", "ms", "fig9_time_vs_k.png", "Time (ms) vs number of patterns"),
                                   ("bench_n", "n", "ops", "fig10_ops_vs_n.png", "Character operations vs text length")):
        plt.figure(figsize=(6, 4))
        for e in ENG:
            plt.plot([r[xk] for r in res[key]], [r[e][yk] for r in res[key]], marker="o", label=e)
        plt.yscale("log"); plt.xlabel(xk); plt.title(title); plt.legend(); plt.tight_layout()
        plt.savefig("figures/" + fn, dpi=300); plt.close()
    q = res["quality"]
    plt.figure(figsize=(5, 4))
    for i, (lab, d) in enumerate((("substring", q["substring"]), ("boundary-aware", q["boundary_aware"]))):
        plt.bar([x + i * 0.35 for x in range(3)], [d["precision"], d["recall"], d["f1"]], 0.35, label=lab)
    plt.xticks([0.17, 1.17, 2.17], ["precision", "recall", "F1"]); plt.ylim(0.7, 1.02); plt.legend(); plt.tight_layout()
    plt.savefig("figures/fig6_quality.png", dpi=300); plt.close()
    plt.figure(figsize=(6, 3.5))
    plt.barh(ENG, [res["per_resume"][e]["ms"] for e in ENG]); plt.xscale("log"); plt.xlabel("ms per resume"); plt.tight_layout()
    plt.savefig("figures/fig7_per_resume.png", dpi=300); plt.close()


def main():
    resumes, jds = make_corpus()
    res = {"dictionary": {"skills": len(set(CANON)), "patterns": len(PAT), "ac_states": AhoCorasick(PADDED).states}}
    t0 = perf_counter(); AhoCorasick(PADDED); res["ac_build_ms"] = round((perf_counter() - t0) * 1000, 2)
    res["corpus"] = {"resumes": len(resumes), "avg_words": round(sum(len(r["text"].split()) for r in resumes) / len(resumes), 1),
                     "avg_truth_skills": round(sum(len(r["truth"]) for r in resumes) / len(resumes), 2),
                     "true_mentions": sum(len(r["truth"]) for r in resumes)}
    res["agreement"] = agreement(resumes)
    res["quality"] = quality(resumes)
    res["ranking"] = ranking(resumes, jds)
    res["per_resume"] = per_resume(resumes)
    res["bench_k"] = bench_k(resumes)
    res["bench_n"] = bench_n(resumes)
    with open("results.json", "w") as f:
        json.dump(res, f, indent=2)
    figures(res)
    print(json.dumps({k: res[k] for k in ("dictionary", "corpus", "agreement", "quality", "ranking", "per_resume")}, indent=1))
    print("saved results.json")


if __name__ == "__main__":
    main()
