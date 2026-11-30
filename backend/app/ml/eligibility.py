"""
Eligibility engine for the PM Internship Scheme (PMIS).

Stage 1 of the pipeline: before recommending anything, check whether the student
is eligible for the scheme at all, and then whether they meet each internship's
own minimum qualification.

Rules are kept in one dictionary (RULES) so they can be updated when the
Ministry of Corporate Affairs changes the guidelines. Always confirm the
current rules on the official portal: https://pminternship.mca.gov.in
"""
from datetime import date

RULES = {
    "min_age": 21,
    "max_age": 24,
    # April 2026 revision: final-year students aged 18-25 may also apply.
    "final_year_min_age": 18,
    "final_year_max_age": 25,
    "max_family_income": 800000,  # Rs per year
    "excluded_institutes": {"iit", "iim", "nlu", "iiser", "nid", "iiit"},
    "excluded_professional": {"ca", "cma", "cs", "mbbs", "bds", "mba"},
}

QUALIFICATION_LEVELS = {
    "class_10": 1,
    "class_12": 2,
    "iti": 2,
    "diploma": 3,
    "graduate": 4,
    "postgraduate": 5,
}

QUALIFICATION_LABELS = {
    "class_10": "Class 10",
    "class_12": "Class 12",
    "iti": "ITI",
    "diploma": "Polytechnic Diploma",
    "graduate": "Graduate (BA, BSc, BCom, BCA, BBA, B.Pharma, B.Tech, etc.)",
    "postgraduate": "Postgraduate / Master's",
}

INSTITUTE_LABELS = {
    "regular": "Other college / university / ITI / polytechnic",
    "iit": "IIT", "iim": "IIM", "nlu": "National Law University",
    "iiser": "IISER", "nid": "NID", "iiit": "IIIT",
}

PROFESSIONAL_LABELS = {
    "none": "None", "ca": "CA", "cma": "CMA", "cs": "CS",
    "mbbs": "MBBS", "bds": "BDS", "mba": "MBA",
}


def calculate_age(dob, today=None) -> int:
    if dob is None:
        return None
    if isinstance(dob, str):
        dob = date.fromisoformat(dob)
    today = today or date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def _check(rule, passed, message):
    return {"rule": rule, "passed": bool(passed), "message": message}


def check_scheme_eligibility(profile: dict, today=None) -> dict:
    """
    profile: dict with keys date_of_birth, is_indian_citizen, is_final_year,
             in_full_time_education, in_full_time_employment, family_income,
             family_govt_employee, highest_qualification, institute_type,
             professional_qualification
    Returns {"eligible": bool, "route": str|None, "checks": [...], "missing_fields": [...]}
    """
    p = profile or {}
    checks, missing = [], []

    required = ["date_of_birth", "highest_qualification", "family_income"]
    for f in required:
        if p.get(f) in (None, ""):
            missing.append(f)
    if missing:
        return {
            "eligible": False, "route": None, "checks": [],
            "missing_fields": missing,
            "summary": "Complete your profile (date of birth, qualification and family income) to check eligibility.",
        }

    # 1. Citizenship
    checks.append(_check("Indian citizen", p.get("is_indian_citizen", True),
                         "Only Indian citizens can apply."))

    # 2. Age (two routes)
    age = calculate_age(p["date_of_birth"], today)
    final_year = bool(p.get("is_final_year"))
    regular_age_ok = RULES["min_age"] <= age <= RULES["max_age"]
    final_year_age_ok = final_year and RULES["final_year_min_age"] <= age <= RULES["final_year_max_age"]
    in_edu = bool(p.get("in_full_time_education"))
    if regular_age_ok and not in_edu:
        route = "regular"
    elif final_year_age_ok:
        route = "final_year_student"
    else:
        route = None
    checks.append(_check(
        "Age", regular_age_ok or final_year_age_ok,
        f"You are {age} years old. Allowed: {RULES['min_age']}-{RULES['max_age']} years, "
        f"or {RULES['final_year_min_age']}-{RULES['final_year_max_age']} years for final-year students."))

    # 3. Full-time education (allowed only for the final-year route)
    edu_ok = (not in_edu) or route == "final_year_student"
    checks.append(_check(
        "Not in full-time education", edu_ok,
        "Final-year students may apply." if (in_edu and edu_ok) else
        ("You must not be in full-time education (online/distance courses are allowed)." if in_edu
         else "Not in full-time education.")))

    # 4. Employment
    checks.append(_check("Not in full-time employment", not p.get("in_full_time_employment"),
                         "Candidates in full-time jobs cannot apply."))

    # 5. Family income
    income = int(p.get("family_income") or 0)
    checks.append(_check(
        "Family income", income <= RULES["max_family_income"],
        f"Family income Rs {income:,} per year. Limit: Rs {RULES['max_family_income']:,}."))

    # 6. Government employee in family
    checks.append(_check("No permanent government employee in family", not p.get("family_govt_employee"),
                         "Family means self, parents and spouse."))

    # 7. Excluded institutes
    inst = (p.get("institute_type") or "regular").lower()
    checks.append(_check(
        "Institute", inst not in RULES["excluded_institutes"],
        f"Graduates of {INSTITUTE_LABELS.get(inst, inst)} are not eligible." if inst in RULES["excluded_institutes"]
        else "Institute is allowed."))

    # 8. Excluded qualifications
    prof = (p.get("professional_qualification") or "none").lower()
    hq = p.get("highest_qualification")
    qual_ok = prof not in RULES["excluded_professional"] and hq != "postgraduate"
    checks.append(_check(
        "Qualification", qual_ok and hq in QUALIFICATION_LEVELS,
        "CA, CMA, CS, MBBS, BDS, MBA or a master's degree make a candidate ineligible."
        if not qual_ok else f"Highest qualification: {QUALIFICATION_LABELS.get(hq, hq)}."))

    eligible = all(c["passed"] for c in checks)
    failed = [c["rule"] for c in checks if not c["passed"]]
    return {
        "eligible": eligible,
        "route": route if eligible else None,
        "age": age,
        "checks": checks,
        "missing_fields": [],
        "summary": ("You are eligible for the PM Internship Scheme"
                    + (" (final-year student route)." if route == "final_year_student" else "."))
        if eligible else "Not eligible: " + ", ".join(failed) + ".",
    }


def meets_internship_requirements(profile: dict, internship: dict) -> tuple:
    """Per-internship check: minimum qualification and (optional) list of allowed degrees."""
    level = QUALIFICATION_LEVELS.get(profile.get("highest_qualification"), 0)
    need = QUALIFICATION_LEVELS.get(internship.get("min_qualification") or "class_10", 1)
    if level < need:
        return False, f"Needs at least {QUALIFICATION_LABELS[internship['min_qualification']]}"
    allowed = [d.lower() for d in (internship.get("eligible_degrees") or [])]
    degree = (profile.get("degree") or "").lower()
    if allowed and level >= QUALIFICATION_LEVELS["graduate"] and degree and degree not in allowed:
        return False, "Open only to: " + ", ".join(internship["eligible_degrees"])
    return True, "Meets qualification requirement"
