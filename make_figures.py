"""Builds Figure 1 (Aho-Corasick automaton for 'sql' and 'nosql'), Figure 2 (architecture)
and prints Table 7 (step-by-step trace on 'nosnosql'). Needs Graphviz (dot) for the PNGs."""
import os
import shutil
import subprocess

from algos import AhoCorasick

os.makedirs("figures", exist_ok=True)


def automaton_dot(patterns):
    ac = AhoCorasick(patterns)
    # label every node with the character on the edge that leads into it
    lines = ["digraph AC {", "  rankdir=LR;", "  node [shape=circle, fontsize=12];"]
    for s in range(ac.states):
        shape = "doublecircle" if ac.out[s] else "circle"
        lines.append('  %d [shape=%s];' % (s, shape))
    for s in range(ac.states):
        for ch, t in ac.goto[s].items():
            lines.append('  %d -> %d [label="%s"];' % (s, t, ch))
    for s in range(1, ac.states):
        if ac.fail[s] != 0:
            lines.append('  %d -> %d [style=dashed, color=gray40, constraint=false];' % (s, ac.fail[s]))
    lines.append("}")
    return "\n".join(lines)


ARCH = """digraph G {
  rankdir=LR; node [shape=box, style=rounded];
  Browser -> "Flask API (app.py)" [label="JD + resumes"];
  "Flask API (app.py)" -> "read_upload (TXT / PDF)";
  "read_upload (TXT / PDF)" -> "normalize()";
  "normalize()" -> "Engine (Aho-Corasick / KMP / ...)";
  "Skill dictionary (skills.py)" -> "Engine (Aho-Corasick / KMP / ...)";
  "Engine (Aho-Corasick / KMP / ...)" -> "longest()";
  "longest()" -> "score() + rank";
  "score() + rank" -> Browser [label="JSON"];
}"""


def render(name, dot_src):
    with open("figures/%s.dot" % name, "w") as f:
        f.write(dot_src)
    if shutil.which("dot"):
        subprocess.run(["dot", "-Tpng", "-Gdpi=300", "figures/%s.dot" % name, "-o", "figures/%s.png" % name], check=True)
        print("wrote figures/%s.png" % name)
    else:
        print("Graphviz not found: wrote figures/%s.dot only (install graphviz and rerun)" % name)


render("fig1_ac_automaton", automaton_dot(["sql", "nosql"]))
render("fig2_architecture", ARCH)

print("\nTable 7: trace on 'nosnosql'")
print("i  char  state  hops  reported")
ac = AhoCorasick(["sql", "nosql"])
names = ["sql", "nosql"]
for i, (ch, st, hops, out) in enumerate(ac.trace("nosnosql")):
    print(i, " ", ch, "    ", st, "    ", hops, "   ", ", ".join(names[p] for p in out) or "-")
