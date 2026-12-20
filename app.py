import io
import re
import time
from flask import Flask, jsonify, render_template, request
from matcher import DEFAULT, ENGINES, analyze, compare, jd_skills
from skills import CATS, SKILLS

app = Flask(__name__)
_SPLIT = re.compile(r"(good to have|nice to have|preferred|bonus|is a plus|plus points)", re.I)


def read_upload(f):
    data = f.read()
    if f.filename.lower().endswith(".pdf"):
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(data))
        return "\n".join((p.extract_text() or "") for p in reader.pages)
    return data.decode("utf-8", errors="ignore")


@app.route("/")
def home():
    return render_template("index.html")


@app.post("/api/analyze")
def api_analyze():
    jd = request.form.get("jd", "")
    resumes = []
    for f in request.files.getlist("resumes"):
        if f.filename:
            resumes.append((f.filename, read_upload(f)))
    for i, t in enumerate(request.form.getlist("resume_text")):
        # one pasted box can hold several resumes separated by a line of ---
        for j, part in enumerate(p for p in re.split(r"\n\s*-{3,}\s*\n", t) if p.strip()):
            resumes.append(("pasted-%d.txt" % (len(resumes) + 1), part))
    if not jd.strip() or not resumes:
        return jsonify(error="Please give a job description and at least one resume."), 400
    engine = request.form.get("engine", DEFAULT)
    if engine not in ENGINES:
        engine = DEFAULT
    jd_found = jd_skills(jd, engine)
    split = _SPLIT.search(jd)
    head, tail = (jd[:split.start()], jd[split.start():]) if split else (jd, "")
    req = jd_skills(head, engine)
    pref = [s for s in jd_skills(tail, engine) if s not in req] if tail else []
    jd_part = {"found": jd_found, "required": req, "preferred": pref}
    out = []
    t0 = time.perf_counter()
    for name, text in resumes:
        r = analyze(text, req, pref, engine)
        r["name"] = name
        out.append(r)
    out.sort(key=lambda r: -r["score"])
    for i, r in enumerate(out):
        r["rank"] = i + 1
    return jsonify({"jd": jd_part, "engine": engine,
                    "elapsed_ms": round((time.perf_counter() - t0) * 1000, 2), "results": out})


@app.post("/api/compare")
def api_compare():
    text = (request.get_json(silent=True) or {}).get("text", "")[:6000]
    if not text.strip():
        return jsonify(error="No text given."), 400
    return jsonify(compare(text))


@app.get("/api/skills")
def api_skills():
    return jsonify([{"skill": s, "category": CATS[s]} for s in SKILLS])


if __name__ == "__main__":
    app.run(debug=True)
