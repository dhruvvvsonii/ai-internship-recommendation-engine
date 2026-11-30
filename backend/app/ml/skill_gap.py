"""
Skill-gap analysis and skill-gap-based recommendations.

Three questions this module answers:
  1. For ONE internship: which required skills am I missing, and how long will they take?
  2. Across the internships that suit me: which skills should I learn FIRST?
       -> ranked by how many extra internships each skill would make me "ready" for
          (unlock impact), then by how often the skill is demanded.
  3. "Stretch" recommendations: internships I am only 1-2 skills away from,
     together with exactly what to learn to qualify.
Plus a what-if simulator: "If I learn X and Y, how do my recommendations change?"
"""
from .recommender import score_internships, skill_match, READY_THRESHOLD
from .skills import normalize_skills, effective_skills, skill_info, learning_resources

POOL_SIZE = 25        # number of most relevant internships used for the overall analysis
MAX_STRETCH_GAP = 2   # "stretch" = missing at most 2 required skills


def _weeks(n):
    return f"{n} week" if n == 1 else f"{n} weeks"


def _skill_card(skill, have_lower):
    info = skill_info(skill)
    return {
        "skill": skill,
        "category": info["category"],
        "weeks": info["weeks"],
        "missing_prerequisites": [s for s in info["prereqs"] if s.lower() not in have_lower],
        "resources": learning_resources(skill),
    }


def internship_gap(profile: dict, internship: dict) -> dict:
    have = normalize_skills(profile.get("skills"))
    have_lower = {s.lower() for s in effective_skills(have)}
    sm = skill_match(have, internship)
    missing = [_skill_card(s, have_lower) for s in sm["missing_required"]]
    weeks = sum(m["weeks"] for m in missing)
    coverage = round(sm["coverage"] * 100)
    if not sm["missing_required"]:
        verdict = "You have all the required skills. You are ready to apply."
    elif sm["coverage"] >= READY_THRESHOLD:
        verdict = "You are ready to apply. Learning the missing skills will make your application stronger."
    else:
        verdict = (f"Learn {len(sm['missing_required'])} more skill(s) "
                   f"(about {_weeks(weeks)}) to become ready for this internship.")
    return {
        "internship_id": internship["id"],
        "title": internship.get("title"),
        "company": internship.get("company"),
        "readiness": coverage,
        "is_ready": sm["coverage"] >= READY_THRESHOLD,
        "matched_required": sm["matched_required"],
        "matched_preferred": sm["matched_preferred"],
        "missing_required": missing,
        "missing_preferred": [_skill_card(s, have_lower) for s in sm["missing_preferred"]],
        "estimated_weeks": weeks,
        "verdict": verdict,
    }


def _relevance_pool(profile, internships, applied_ids):
    """Internships the student actually WANTS, judged WITHOUT skills (sector, interests,
    content, location). The skill gap is then measured against these roles."""
    scored = score_internships(profile, internships, applied_ids)
    for r in scored:
        b = r["breakdown"]
        r["_relevance"] = 0.50 * b["content"] + 0.35 * b["sector"] + 0.15 * b["location"]
    scored.sort(key=lambda r: -r["_relevance"])
    # keep roles in a preferred sector or with a strong content match
    wanted = [r for r in scored if r["breakdown"]["sector"] > 0 or r["breakdown"]["content"] >= 60]
    if len(wanted) < 10:           # too few -> top up with the next most relevant roles
        ids = {r["id"] for r in wanted}
        wanted += [r for r in scored if r["id"] not in ids][:10 - len(wanted)]
    return wanted[:POOL_SIZE]


def _ordered_learning_path(skills, have_lower):
    """Put prerequisites before the skills that need them (simple topological order)."""
    path, added = [], set()

    def add(s, depth=0):
        if s.lower() in added or s.lower() in have_lower or depth > 4:
            return
        for pre in skill_info(s)["prereqs"]:
            add(pre, depth + 1)
        added.add(s.lower())
        path.append(s)

    for s in skills:
        add(s)
    week = 0
    out = []
    for step, s in enumerate(path, 1):
        info = skill_info(s)
        out.append({"step": step, "skill": s, "weeks": info["weeks"],
                    "start_week": week + 1, "end_week": week + info["weeks"],
                    "is_prerequisite": s not in skills,
                    "resources": learning_resources(s)})
        week += info["weeks"]
    return out, week


def overall_gap(profile: dict, internships: list, applied_ids=(), top_k=8) -> dict:
    have = normalize_skills(profile.get("skills"))
    have_lower = {s.lower() for s in effective_skills(have)}
    pool = _relevance_pool(profile, internships, applied_ids)
    if not pool:
        return {"pool_size": 0, "readiness": 0, "ready_count": 0, "skills_to_learn": [],
                "stretch_recommendations": [], "learning_path": [], "total_weeks": 0}

    def coverage_with(extra):
        cov = []
        for i in pool:
            cov.append(skill_match(have + extra, i)["coverage"])
        return cov

    base_cov = coverage_with([])
    ready_now = sum(c >= READY_THRESHOLD for c in base_cov)

    # demand of every missing skill across the pool
    # (weighted by how relevant each internship is to the student, 0-1)
    rel = [r["_relevance"] / 100 for r in pool]
    demand = {}
    for k, i in enumerate(pool):
        for s in normalize_skills(i.get("required_skills")):
            if s.lower() not in have_lower:
                demand[s] = demand.get(s, 0) + 1.0 * rel[k]
        for s in normalize_skills(i.get("preferred_skills")):
            if s.lower() not in have_lower:
                demand[s] = demand.get(s, 0) + 0.5 * rel[k]

    candidates = []
    for skill, d in demand.items():
        new_cov = coverage_with([skill])
        unlocked_idx = [k for k in range(len(pool)) if base_cov[k] < READY_THRESHOLD <= new_cov[k]]
        unlocked = [pool[k] for k in unlocked_idx]
        unlock_value = sum(rel[k] for k in unlocked_idx)
        gain = sum(new_cov) / len(pool) - sum(base_cov) / len(pool)
        card = _skill_card(skill, have_lower)
        card.update({
            "demand": round(d, 2),
            "_unlock_value": unlock_value,
            "demand_count": sum(1 for i in pool if skill in normalize_skills(
                (i.get("required_skills") or []) + (i.get("preferred_skills") or []))),
            "unlocks": len(unlocked),
            "unlocked_internships": [{"id": u["id"], "title": u["title"], "company": u["company"]}
                                     for u in unlocked[:5]],
            "readiness_gain": round(gain * 100, 1),
        })
        candidates.append(card)
    candidates.sort(key=lambda c: (-c["_unlock_value"], -c["demand"], c["weeks"]))
    for c in candidates:
        c.pop("_unlock_value")
    top_skills = candidates[:top_k]
    for rank, c in enumerate(top_skills, 1):
        c["priority"] = "High" if rank <= 3 else ("Medium" if rank <= 6 else "Low")

    # stretch recommendations: 1-2 skills away
    stretch = []
    for k, i in enumerate(pool):
        sm = skill_match(have, i)
        if base_cov[k] < READY_THRESHOLD and 0 < len(sm["missing_required"]) <= MAX_STRETCH_GAP:
            weeks = sum(skill_info(s)["weeks"] for s in sm["missing_required"])
            stretch.append({
                "id": i["id"], "title": i["title"], "company": i["company"], "sector": i["sector"],
                "city": i.get("city"), "state": i.get("state"), "stipend_monthly": i.get("stipend_monthly"),
                "readiness": round(base_cov[k] * 100),
                "learn": sm["missing_required"], "weeks": weeks,
                "message": f"Learn {' and '.join(sm['missing_required'])} (about {_weeks(weeks)}) to qualify",
            })
    stretch.sort(key=lambda s: (len(s["learn"]), s["weeks"], -s["readiness"]))

    path, total_weeks = _ordered_learning_path([c["skill"] for c in top_skills[:4]], have_lower)
    return {
        "pool_size": len(pool),
        "readiness": round(sum(base_cov) / len(pool) * 100),
        "ready_count": ready_now,
        "your_skills": have,
        "skills_to_learn": top_skills,
        "stretch_recommendations": stretch[:6],
        "learning_path": path,
        "total_weeks": total_weeks,
    }


def simulate(profile: dict, internships: list, add_skills, applied_ids=(), top_n=10) -> dict:
    """What-if: compare recommendations now vs. after learning add_skills."""
    add = normalize_skills(add_skills)
    before = score_internships(profile, internships, applied_ids)
    p2 = dict(profile)
    p2["skills"] = normalize_skills((profile.get("skills") or []) + add)
    after = score_internships(p2, internships, applied_ids)

    def summary(res):
        top = res[:top_n]
        return {
            "ready_count": sum(1 for r in res if r["is_ready"]),
            "avg_top_score": round(sum(r["match_score"] for r in top) / len(top), 1) if top else 0,
            "top_ids": [r["id"] for r in top],
        }

    b, a = summary(before), summary(after)
    new_ids = [x for x in a["top_ids"] if x not in b["top_ids"]]
    new_in_top = [{"id": r["id"], "title": r["title"], "company": r["company"],
                   "match_score": r["match_score"]} for r in after if r["id"] in new_ids]
    return {
        "added_skills": add,
        "before": {k: v for k, v in b.items() if k != "top_ids"},
        "after": {k: v for k, v in a.items() if k != "top_ids"},
        "newly_ready": a["ready_count"] - b["ready_count"],
        "new_in_top": new_in_top,
    }
