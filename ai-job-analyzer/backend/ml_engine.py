import io
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.cluster import KMeans

from skills import SKILLS

CV_HINTS = [
    "experience", "education", "skills", "summary", "objective", "projects", "references",
    "curriculum vitae", "resume", "certification", "university", "work history", "languages",
]


# ---------- file reading ----------
def extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        import pdfplumber
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            return "\n".join((p.extract_text() or "") for p in pdf.pages)
    if name.endswith(".docx"):
        import docx
        d = docx.Document(io.BytesIO(data))
        return "\n".join(p.text for p in d.paragraphs)
    if name.endswith(".txt"):
        return data.decode("utf-8", errors="ignore")
    raise ValueError("Unsupported file type. Upload PDF, DOCX or TXT.")


# ---------- CV validation ----------
def is_cv(text: str) -> bool:
    low = text.lower()
    if len(low.split()) < 60:
        return False
    hits = sum(1 for h in CV_HINTS if re.search(r"\b" + re.escape(h) + r"\b", low))
    has_contact = bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", low)) or bool(re.search(r"\+?\d[\d\s-]{8,}", low))
    return hits >= 3 or (hits >= 2 and has_contact)


# ---------- skills ----------
def extract_skills(text: str) -> list:
    low = text.lower()
    found = []
    for s in SKILLS:
        if re.search(r"(?<![a-z0-9])" + re.escape(s) + r"(?![a-z0-9])", low):
            found.append(s)
    return found


# ---------- recommendation (unsupervised) ----------
def _job_doc(j: dict) -> str:
    return f"{j['title']} {j['description']} {' '.join(j.get('skills', []))}"


def recommend(cv_text: str, cv_skills: list, jobs: list, top_n: int = 5) -> list:
    if not jobs:
        return []
    docs = [_job_doc(j) for j in jobs]
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    mat = vec.fit_transform(docs + [cv_text])
    job_mat, cv_vec = mat[:-1], mat[-1]

    sims = cosine_similarity(cv_vec, job_mat).ravel()

    # Unsupervised: cluster jobs with KMeans, find the cluster the CV belongs to
    labels = np.zeros(len(jobs), dtype=int)
    cv_cluster = 0
    cluster_names = {0: "General"}
    k = min(4, len(jobs))
    if k >= 2:
        km = KMeans(n_clusters=k, n_init=10, random_state=42).fit(job_mat)
        labels = km.labels_
        cv_cluster = int(km.predict(cv_vec)[0])
        terms = np.array(vec.get_feature_names_out())
        cluster_names = {}
        for c in range(k):
            top = km.cluster_centers_[c].argsort()[::-1][:2]
            cluster_names[c] = " / ".join(terms[top]).title()

    cv_set = set(cv_skills)
    results = []
    for i, j in enumerate(jobs):
        req = set(j.get("skills", []))
        matched = sorted(cv_set & req)
        missing = sorted(req - cv_set)
        overlap = len(matched) / len(req) if req else 0
        score = 0.5 * sims[i] * 3 + 0.5 * overlap          # tf-idf sims are small, scale up
        if labels[i] == cv_cluster:
            score += 0.05
        results.append({
            **j,
            "match": int(round(min(score, 1.0) * 100)),
            "matched_skills": matched,
            "missing_skills": missing,
            "category": cluster_names.get(int(labels[i]), "General"),
        })
    results.sort(key=lambda r: r["match"], reverse=True)
    return results[:top_n]


# ---------- chatbot ----------
def chat_reply(message: str, cv: dict | None, recs: list | None) -> str:
    m = message.lower()
    if cv is None:
        return "Please upload your CV first so I can analyze it and recommend jobs."
    skills = cv.get("skills", [])
    if any(w in m for w in ["skill", "ችሎታ"]):
        return "Skills I found in your CV: " + (", ".join(skills) if skills else "none detected. Try adding a Skills section.")
    if any(w in m for w in ["improve", "missing", "learn", "gap"]):
        if recs:
            top = recs[0]
            return f"For {top['title']}, learn: " + (", ".join(top["missing_skills"]) or "you already match all skills!")
        return "No recommendations yet."
    if any(w in m for w in ["job", "recommend", "best", "work"]):
        if recs:
            lines = [f"{i+1}. {r['title']} at {r['company']} ({r['match']}% match)" for i, r in enumerate(recs[:3])]
            return "Top matches for you:\n" + "\n".join(lines)
        return "No matching jobs found yet."
    return "I can help with: 'my skills', 'recommend jobs', or 'what should I learn'."
