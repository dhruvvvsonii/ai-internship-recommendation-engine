"""
AI recommendation engine (hybrid content-based ranking).

Pipeline for one student:
  1. Eligibility engine  -> is the student eligible for PMIS at all?
  2. Hard filter         -> drop internships whose minimum qualification the student does not meet
  3. Feature scores      -> for every remaining internship compute
        a) skill match     (normalised skills, required + preferred)
        b) content match   (TF-IDF + cosine similarity between profile text and internship text)
        c) location match  (home district/state, preferred states, willingness to relocate)
        d) sector match    (preferred sectors, interests)
        e) behaviour match (similarity to internships the student already applied to)
  4. Weighted ranking    -> final score 0-100
  5. Explainability      -> human-readable reasons + score breakdown for every result
"""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .eligibility import check_scheme_eligibility, meets_internship_requirements
from .skills import normalize_skills, effective_skills

WEIGHTS = {"skills": 0.40, "content": 0.25, "location": 0.20, "sector": 0.15}
BEHAVIOUR_WEIGHT = 0.10   # used only when the student has applied to something already
READY_THRESHOLD = 0.6     # student is "ready" if they have >= 60% of the required skills


# ---------------------------------------------------------------- text building
def internship_text(i: dict) -> str:
    req = " ".join(i.get("required_skills") or [])
    pref = " ".join(i.get("preferred_skills") or [])
    # required skills repeated so they carry more weight in TF-IDF
    return " ".join([i.get("title", ""), i.get("sector", ""), i.get("description", ""),
                     req, req, pref])


def profile_text(p: dict) -> str:
    skills = " ".join(p.get("skills") or [])
    return " ".join([skills, skills, p.get("interests") or "", p.get("degree") or "",
                     " ".join(p.get("preferred_sectors") or []), p.get("resume_text") or ""])


# ---------------------------------------------------------------- feature scores
def skill_match(student_skills, internship: dict) -> dict:
    have = {s.lower() for s in effective_skills(student_skills)}
    req = normalize_skills(internship.get("required_skills"))
    pref = normalize_skills(internship.get("preferred_skills"))
    m_req = [s for s in req if s.lower() in have]
    x_req = [s for s in req if s.lower() not in have]
    m_pref = [s for s in pref if s.lower() in have]
    x_pref = [s for s in pref if s.lower() not in have]
    total = len(req) + 0.5 * len(pref)
    score = 1.0 if total == 0 else (len(m_req) + 0.5 * len(m_pref)) / total
    coverage = 1.0 if not req else len(m_req) / len(req)
    return {"score": score, "coverage": coverage,
            "matched_required": m_req, "missing_required": x_req,
            "matched_preferred": m_pref, "missing_preferred": x_pref}


def location_score(p: dict, i: dict) -> tuple:
    state = (i.get("state") or "").lower()
    city = (i.get("city") or "").lower()
    preferred = [s.lower() for s in (p.get("preferred_locations") or [])]
    if city and city == (p.get("district") or "").lower():
        return 1.0, f"In your home district ({i.get('city')})"
    if state and state == (p.get("state") or "").lower():
        return 0.9, f"In your home state ({i.get('state')})"
    if state in preferred:
        return 0.8, f"In your preferred location ({i.get('state')})"
    if p.get("willing_to_relocate"):
        return 0.4, None
    return 0.0, None


def sector_score(p: dict, i: dict) -> tuple:
    sector = i.get("sector") or ""
    preferred = [s.lower() for s in (p.get("preferred_sectors") or [])]
    if sector.lower() in preferred:
        return 1.0, f"{sector} is one of your preferred sectors"
    interests = (p.get("interests") or "").lower()
    words = [w for w in sector.lower().replace("&", " ").replace(",", " ").split() if len(w) > 3]
    if any(w in interests for w in words):
        return 0.6, f"Related to your interest in {sector}"
    return 0.0, None


def _content_scores(p: dict, internships: list, applied: list) -> tuple:
    """TF-IDF vectors -> cosine similarity. Returns (content, behaviour) arrays scaled to 0-1."""
    docs = [internship_text(i) for i in internships]
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    X = vec.fit_transform(docs)
    q = vec.transform([profile_text(p)])
    content = cosine_similarity(q, X).ravel()
    if content.max() > 0:
        content = content / content.max()        # relative to the best match in this batch

    behaviour = None
    idx = [k for k, i in enumerate(internships) if i["id"] in set(applied)]
    if idx:
        centroid = np.asarray(X[idx].mean(axis=0))
        behaviour = cosine_similarity(centroid, X).ravel()
        if behaviour.max() > 0:
            behaviour = behaviour / behaviour.max()
    return content, behaviour


# ---------------------------------------------------------------- main entry point
def score_internships(profile: dict, internships: list, applied_ids=()) -> list:
    """Score every internship the student is qualified for (no eligibility gate, no top-N cut)."""
    p = dict(profile or {})
    p["skills"] = normalize_skills(p.get("skills"))
    qualified, skipped = [], 0
    for i in internships:
        ok, _ = meets_internship_requirements(p, i)
        if ok:
            qualified.append(i)
        else:
            skipped += 1
    if not qualified:
        return []

    content, behaviour = _content_scores(p, qualified, list(applied_ids))
    use_beh = behaviour is not None
    w = dict(WEIGHTS)
    if use_beh:
        w = {k: v * (1 - BEHAVIOUR_WEIGHT) for k, v in w.items()}
        w["behaviour"] = BEHAVIOUR_WEIGHT

    results = []
    for k, i in enumerate(qualified):
        sm = skill_match(p["skills"], i)
        loc, loc_reason = location_score(p, i)
        sec, sec_reason = sector_score(p, i)
        parts = {"skills": sm["score"], "content": float(content[k]), "location": loc, "sector": sec}
        if use_beh:
            parts["behaviour"] = float(behaviour[k])
        final = sum(w[name] * val for name, val in parts.items()) * 100

        reasons = []
        req = i.get("required_skills") or []
        if sm["matched_required"]:
            reasons.append(f"You have {len(sm['matched_required'])} of {len(req)} required skills: "
                           + ", ".join(sm["matched_required"]))
        elif req:
            reasons.append("You do not have the required skills yet - see the skill gap")
        if sm["matched_preferred"]:
            reasons.append("Bonus skills you have: " + ", ".join(sm["matched_preferred"]))
        if loc_reason:
            reasons.append(loc_reason)
        if sec_reason:
            reasons.append(sec_reason)
        if parts["content"] >= 0.6:
            reasons.append("The role description closely matches your profile and interests")
        if use_beh and parts["behaviour"] >= 0.7:
            reasons.append("Similar to internships you have already applied for")

        results.append({
            **i,
            "match_score": round(final, 1),
            "readiness": round(sm["coverage"] * 100),
            "is_ready": sm["coverage"] >= READY_THRESHOLD,
            "breakdown": {name: round(val * 100) for name, val in parts.items()},
            "weights": {name: round(val, 3) for name, val in w.items()},
            "matched_skills": sm["matched_required"] + sm["matched_preferred"],
            "missing_skills": sm["missing_required"],
            "missing_preferred": sm["missing_preferred"],
            "reasons": reasons,
            "already_applied": i["id"] in set(applied_ids),
        })
    results.sort(key=lambda r: (-r["match_score"], -r.get("stipend_monthly", 0)))
    return results


def recommend(profile: dict, internships: list, applied_ids=(), top_n=10, today=None) -> dict:
    eligibility = check_scheme_eligibility(profile, today)
    if not eligibility["eligible"]:
        return {"eligibility": eligibility, "recommendations": [], "total_considered": 0}
    scored = score_internships(profile, internships, applied_ids)
    return {
        "eligibility": eligibility,
        "recommendations": scored[:top_n],
        "total_considered": len(scored),
        "total_internships": len(internships),
    }
