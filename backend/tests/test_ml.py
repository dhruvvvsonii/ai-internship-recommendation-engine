"""Tests for the ML engine. Run from the backend folder:  python -m tests.test_ml"""
from datetime import date

from app.ml.skills import normalize_skill, extract_skills
from app.ml.eligibility import check_scheme_eligibility, meets_internship_requirements
from app.ml.recommender import recommend
from app.ml.skill_gap import internship_gap, overall_gap, simulate
from app.seed_data import generate_internships

TODAY = date(2026, 11, 20)
INTERNSHIPS = [dict(r, id=k + 1) for k, r in enumerate(generate_internships())]

STUDENT = {
    "date_of_birth": "2004-05-10", "is_indian_citizen": True, "is_final_year": True,
    "in_full_time_education": True, "in_full_time_employment": False,
    "family_income": 450000, "family_govt_employee": False,
    "highest_qualification": "graduate", "degree": "B.Tech", "institute_type": "regular",
    "professional_qualification": "none", "state": "Madhya Pradesh", "district": "Indore",
    "skills": ["python", "ms-excel", "SQL", "communication skills"],
    "interests": "data analytics and software development",
    "preferred_sectors": ["Information Technology"], "preferred_locations": ["Maharashtra"],
    "willing_to_relocate": True, "resume_text": "",
}


def test_normalize_and_extract():
    assert normalize_skill("ms-excel") == "MS Excel"
    assert normalize_skill("PostgreSQL") == "SQL"
    found = extract_skills("Worked on Advanced Excel and Tally ERP 9; basic Python, HTML5 and C++. Good team player.")
    assert {"MS Excel", "Tally", "Python", "HTML", "C++", "Teamwork"} <= set(found), found


def test_eligibility():
    e = check_scheme_eligibility(STUDENT, TODAY)
    assert e["eligible"] and e["route"] == "final_year_student", e
    rich = dict(STUDENT, family_income=1200000)
    assert not check_scheme_eligibility(rich, TODAY)["eligible"]
    iit = dict(STUDENT, institute_type="iit")
    assert not check_scheme_eligibility(iit, TODAY)["eligible"]
    young_not_final = dict(STUDENT, is_final_year=False, date_of_birth="2006-01-01")
    assert not check_scheme_eligibility(young_not_final, TODAY)["eligible"]
    regular = dict(STUDENT, is_final_year=False, in_full_time_education=False, date_of_birth="2003-01-01")
    assert check_scheme_eligibility(regular, TODAY)["route"] == "regular"
    assert check_scheme_eligibility({}, TODAY)["missing_fields"]


def test_internship_requirements():
    iti_student = dict(STUDENT, highest_qualification="iti")
    grad_job = next(i for i in INTERNSHIPS if i["min_qualification"] == "graduate")
    assert not meets_internship_requirements(iti_student, grad_job)[0]


def test_recommend():
    res = recommend(STUDENT, INTERNSHIPS, today=TODAY)
    recs = res["recommendations"]
    assert len(recs) == 10
    assert recs[0]["match_score"] >= recs[-1]["match_score"]
    assert recs[0]["sector"] == "Information Technology", recs[0]
    assert recs[0]["reasons"]
    for r in recs:
        assert 0 <= r["match_score"] <= 100


def test_skill_gap():
    ml = next(i for i in INTERNSHIPS if i["title"] == "Machine Learning Intern")
    g = internship_gap(STUDENT, ml)
    assert [m["skill"] for m in g["missing_required"]] == ["Machine Learning", "Statistics"]
    o = overall_gap(STUDENT, INTERNSHIPS)
    assert o["skills_to_learn"] and o["learning_path"]
    s = simulate(STUDENT, INTERNSHIPS, ["Data Analysis", "Git"])
    assert s["after"]["ready_count"] >= s["before"]["ready_count"]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("PASS", name)
