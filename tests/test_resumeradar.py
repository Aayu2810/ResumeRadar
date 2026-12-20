import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from algos import (AhoCorasick, build_dfa, dfa_match, kmp, naive, normalize, padded,
                   prefix_function, rabin_karp, run_single_algo)
from matcher import ENGINES, analyze, extract, score

NAMES = ["Naive", "Rabin-Karp", "Finite Automaton", "KMP"]


def hit_set(engine, text, pats):
    if engine == "ac":
        return set(AhoCorasick(pats).search(text)[0])
    return set(run_single_algo(engine, text, pats)[0])


def test_all_engines_agree_random():
    rng = random.Random(1)
    for _ in range(1000):
        text = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 60)))
        pats = ["".join(rng.choice("abcd") for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(1, 4))]
        ref = hit_set("Naive", text, pats)
        for e in NAMES[1:] + ["ac"]:
            assert hit_set(e, text, pats) == ref


def test_kmp_prefix_function_known_value():
    assert prefix_function("ababaca") == [0, 0, 1, 2, 3, 0, 1]


def test_dfa_final_state_and_overlap():
    assert dfa_match("aaaa", "aa")[0] == [0, 1, 2]
    assert len(build_dfa("ababaca")) == 8


def test_aho_corasick_output_links():
    ac = AhoCorasick(["sql", "nosql"])
    assert ac.states == 9
    hits = {pid for _, pid in ac.search("nosql")[0]}
    assert hits == {0, 1}


def test_word_boundary_java_vs_javascript():
    f, _ = extract("I know JavaScript well.")
    assert "javascript" in f and "java" not in f


def test_substring_trap_sql_in_mysql():
    f, _ = extract("Worked on MySQL databases.")
    assert "mysql" in f and "sql" not in f


def test_longest_match_react_native():
    f, _ = extract("Built apps in React Native.")
    assert "react native" in f and "react" not in f


def test_alias_resolution():
    f, _ = extract("Deployed on k8s with CI/CD, wrote JS.")
    assert {"kubernetes", "ci/cd", "javascript"} <= set(f)


def test_special_character_skills():
    f, _ = extract("Skills: C++, C#, Node.js, Next.js")
    assert {"c++", "c#", "node.js", "next.js"} <= set(f)


def test_sentence_final_period_does_not_hide_skill():
    f, _ = extract("My main language is Python.")
    assert "python" in f


def test_scoring_formula():
    s = score(["a", "b", "w"], ["a", "b", "c"], ["w"])
    assert abs(s - 100 * 5 / 7) < 1e-9
    assert score(["a"], [], []) == 0.0
    assert abs(score(["a", "b", "c", "d"], ["a", "b", "c", "d", "e"], []) - 80.0) < 1e-9


def test_edge_cases():
    for name in NAMES:
        assert run_single_algo(name, "ab", ["abc"])[0] == []
        assert run_single_algo(name, "", ["a"])[0] == []
        assert run_single_algo(name, "xyz", ["q"])[0] == []
    assert AhoCorasick(["abc"]).search("")[0] == []
    assert extract("")[0] == set()


def test_all_five_engines_identical_on_resume():
    text = "Built REST APIs in Python and Django with MySQL, Docker and React Native. Good teamwork."
    ref = extract(text, "Aho-Corasick")[0]
    assert ref
    for e in ENGINES:
        assert extract(text, e)[0] == ref


def test_flask_api():
    from app import app
    c = app.test_client()
    r = c.post("/api/analyze", data={
        "jd": "Required skills: python, docker, git. Good to have: aws.",
        "resume_text": "I use Python and Docker daily, plus AWS.",
    })
    assert r.status_code == 200
    d = r.get_json()
    assert d["results"][0]["score"] > 50
    assert c.post("/api/analyze", data={"jd": ""}).status_code == 400
