import re
from collections import deque

# ---------- normaliser ----------
_ALLOWED = re.compile(r"[^a-z0-9+#./\- ]")
_DOT = re.compile(r"(?<![a-z0-9])\.|\.(?![a-z0-9])")
_DASH = re.compile(r"(?<![a-z0-9])-|-(?![a-z0-9])")
_SLASH = re.compile(r"(?<![a-z0-9])/|/(?![a-z0-9])")


def normalize(t):
    t = t.lower().replace("\n", " ")
    t = _ALLOWED.sub(" ", t)
    t = _DOT.sub(" ", t)
    t = _DASH.sub(" ", t)
    t = _SLASH.sub(" ", t)
    t = re.sub(r"(?<=[a-z])\+{3,}", "++", t)
    t = re.sub(r"\s+", " ", t).strip()
    return " " + t + " "


def padded(patterns):
    return [" " + p + " " for p in patterns]


# ---------- single pattern engines: each returns (start positions, ops) ----------
def naive(text, pat):
    n, m = len(text), len(pat)
    out, ops = [], 0
    if m == 0 or m > n:
        return out, ops
    for s in range(n - m + 1):
        j = 0
        while j < m:
            ops += 1
            if text[s + j] != pat[j]:
                break
            j += 1
        if j == m:
            out.append(s)
    return out, ops


def rabin_karp(text, pat, d=256, q=1000003):
    n, m = len(text), len(pat)
    out = []
    if m == 0 or m > n:
        return out, 0
    h = pow(d, m - 1, q)
    hp = ht = 0
    for i in range(m):
        hp = (d * hp + ord(pat[i])) % q
        ht = (d * ht + ord(text[i])) % q
    ops = m
    for s in range(n - m + 1):
        if hp == ht:
            ok = True
            for j in range(m):
                ops += 1
                if text[s + j] != pat[j]:
                    ok = False
                    break
            if ok:
                out.append(s)
        if s < n - m:
            ops += 1
            ht = (d * (ht - ord(text[s]) * h) + ord(text[s + m])) % q
    return out, ops


def prefix_function(pat):
    m = len(pat)
    pi = [0] * m
    k = 0
    for i in range(1, m):
        while k and pat[k] != pat[i]:
            k = pi[k - 1]
        if pat[k] == pat[i]:
            k += 1
        pi[i] = k
    return pi


def kmp(text, pat):
    n, m = len(text), len(pat)
    out, ops = [], 0
    if m == 0 or m > n:
        return out, ops
    pi = prefix_function(pat)
    k = 0
    for i in range(n):
        while k:
            ops += 1
            if pat[k] == text[i]:
                break
            k = pi[k - 1]
        if k == 0:
            ops += 1
            if pat[0] != text[i]:
                continue
        k += 1
        if k == m:
            out.append(i - m + 1)
            k = pi[k - 1]
    return out, ops


def build_dfa(pat, alphabet=None):
    # restart state method: row j is a copy of the restart state's row
    m = len(pat)
    alphabet = alphabet or set(pat)
    dfa = [dict.fromkeys(alphabet, 0) for _ in range(m + 1)]
    dfa[0][pat[0]] = 1
    x = 0
    for j in range(1, m + 1):
        dfa[j] = dict(dfa[x])
        if j < m:
            dfa[j][pat[j]] = j + 1
            x = dfa[x][pat[j]]
    return dfa


def dfa_match(text, pat, alphabet=None, dfa=None):
    n, m = len(text), len(pat)
    out, ops = [], 0
    if m == 0 or m > n:
        return out, ops
    dfa = dfa or build_dfa(pat, alphabet)
    q = 0
    for i in range(n):
        ops += 1
        q = dfa[q].get(text[i], 0)
        if q == m:
            out.append(i - m + 1)
    return out, ops


SINGLE = {"Naive": naive, "Rabin-Karp": rabin_karp, "KMP": kmp, "Finite Automaton": dfa_match}


def run_single_algo(name, text, pats):
    # runs one engine once per pattern, hits are (end index, pattern id)
    f = SINGLE[name]
    hits, ops = [], 0
    for pid, p in enumerate(pats):
        pos, o = f(text, p)
        ops += o
        hits.extend((s + len(p) - 1, pid) for s in pos)
    return hits, ops


# ---------- Aho-Corasick ----------
class AhoCorasick:
    def __init__(self, patterns):
        self.goto = [{}]
        self.fail = [0]
        self.out = [set()]
        self.depth = [0]
        for pid, p in enumerate(patterns):
            s = 0
            for ch in p:
                if ch not in self.goto[s]:
                    self.goto.append({})
                    self.fail.append(0)
                    self.out.append(set())
                    self.depth.append(self.depth[s] + 1)
                    self.goto[s][ch] = len(self.goto) - 1
                s = self.goto[s][ch]
            self.out[s].add(pid)
        queue = deque(self.goto[0].values())
        while queue:
            r = queue.popleft()
            for ch, u in self.goto[r].items():
                queue.append(u)
                f = self.fail[r]
                while f and ch not in self.goto[f]:
                    f = self.fail[f]
                self.fail[u] = self.goto[f].get(ch, 0)
                self.out[u] |= self.out[self.fail[u]]
        self.n_states = len(self.goto)

    @property
    def states(self):
        return len(self.goto)

    def search(self, text):
        s, ops, hits = 0, 0, []
        goto, fail, out = self.goto, self.fail, self.out
        for i, ch in enumerate(text):
            while s and ch not in goto[s]:
                s = fail[s]
                ops += 1
            if ch in goto[s]:
                s = goto[s][ch]
                ops += 1
            for pid in out[s]:
                hits.append((i, pid))
        return sorted(hits), ops

    def trace(self, text):
        # (char, state, failure hops, patterns reported) for every step
        s, rows = 0, []
        for ch in text:
            hops = 0
            while s and ch not in self.goto[s]:
                s = self.fail[s]
                hops += 1
            if ch in self.goto[s]:
                s = self.goto[s][ch]
            rows.append((ch, s, hops, sorted(self.out[s])))
        return rows
