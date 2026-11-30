"""
Skill taxonomy + lightweight NLP helpers.

Every skill has:
  - a canonical name   (what we store and show)
  - synonyms           (other ways people write the same skill)
  - category           (used for grouping in the UI)
  - weeks              (rough time to learn the basics, used in the learning path)
  - prereqs            (skills that should be learned first)

normalize_skill()  -> maps "ms-excel", "Excel", "advanced excel" to "MS Excel"
extract_skills()   -> finds skills inside free text such as a resume (rule-based NLP)
"""
import re

SKILL_TAXONOMY = {
    # ---------- Digital / IT ----------
    "Python": {"cat": "Programming", "syn": ["python3", "python programming"], "weeks": 6, "pre": []},
    "Java": {"cat": "Programming", "syn": ["core java", "java programming"], "weeks": 8, "pre": []},
    "C++": {"cat": "Programming", "syn": ["cpp", "c plus plus"], "weeks": 8, "pre": []},
    "JavaScript": {"cat": "Web", "syn": ["js", "javascript es6", "es6"], "weeks": 5, "pre": ["HTML", "CSS"]},
    "HTML": {"cat": "Web", "syn": ["html5"], "weeks": 2, "pre": []},
    "CSS": {"cat": "Web", "syn": ["css3"], "weeks": 2, "pre": ["HTML"]},
    "React": {"cat": "Web", "syn": ["react.js", "reactjs"], "weeks": 5, "pre": ["JavaScript"]},
    "SQL": {"cat": "Data", "syn": ["mysql", "postgresql", "postgres", "structured query language", "sql queries"], "weeks": 4, "pre": []},
    "Data Analysis": {"cat": "Data", "syn": ["data analytics", "analysing data", "analyzing data", "eda", "exploratory data analysis"], "weeks": 6, "pre": ["MS Excel"]},
    "Machine Learning": {"cat": "Data", "syn": ["ml", "scikit-learn", "sklearn", "predictive modelling", "predictive modeling"], "weeks": 10, "pre": ["Python", "Statistics"]},
    "Statistics": {"cat": "Data", "syn": ["statistical analysis", "probability and statistics"], "weeks": 5, "pre": []},
    "Power BI": {"cat": "Data", "syn": ["powerbi", "power-bi"], "weeks": 3, "pre": ["MS Excel"]},
    "Tableau": {"cat": "Data", "syn": [], "weeks": 3, "pre": []},
    "Cloud Computing": {"cat": "IT Infrastructure", "syn": ["aws", "azure", "google cloud", "gcp", "cloud platforms"], "weeks": 6, "pre": ["Computer Networking"]},
    "Computer Networking": {"cat": "IT Infrastructure", "syn": ["networking", "tcp/ip", "lan", "network administration"], "weeks": 5, "pre": []},
    "Cyber Security": {"cat": "IT Infrastructure", "syn": ["cybersecurity", "information security", "network security"], "weeks": 8, "pre": ["Computer Networking"]},
    "Linux": {"cat": "IT Infrastructure", "syn": ["unix", "shell scripting", "bash"], "weeks": 3, "pre": []},
    "Software Testing": {"cat": "Programming", "syn": ["manual testing", "qa testing", "quality assurance testing", "selenium"], "weeks": 4, "pre": []},
    "Git": {"cat": "Programming", "syn": ["github", "version control"], "weeks": 1, "pre": []},
    "Hardware Troubleshooting": {"cat": "IT Infrastructure", "syn": ["computer hardware", "desktop support", "hardware repair"], "weeks": 3, "pre": []},

    # ---------- Office / business ----------
    "MS Excel": {"cat": "Office", "syn": ["excel", "ms-excel", "microsoft excel", "advanced excel", "spreadsheets"], "weeks": 3, "pre": []},
    "MS Word": {"cat": "Office", "syn": ["microsoft word", "ms-word"], "weeks": 1, "pre": []},
    "MS PowerPoint": {"cat": "Office", "syn": ["powerpoint", "ppt", "microsoft powerpoint", "presentations"], "weeks": 1, "pre": []},
    "Computer Basics": {"cat": "Office", "syn": ["basic computer", "computer literacy", "computer knowledge", "ms office", "microsoft office"], "weeks": 2, "pre": []},
    "Data Entry": {"cat": "Office", "syn": ["typing", "data entry operator"], "weeks": 1, "pre": ["Computer Basics"]},
    "Communication": {"cat": "Soft Skills", "syn": ["communication skills", "verbal communication", "written communication", "spoken english"], "weeks": 4, "pre": []},
    "Teamwork": {"cat": "Soft Skills", "syn": ["team work", "collaboration", "team player"], "weeks": 2, "pre": []},
    "Problem Solving": {"cat": "Soft Skills", "syn": ["analytical thinking", "critical thinking"], "weeks": 3, "pre": []},
    "Customer Service": {"cat": "Business", "syn": ["customer support", "customer handling", "client handling", "customer care"], "weeks": 2, "pre": ["Communication"]},
    "Sales": {"cat": "Business", "syn": ["field sales", "selling", "business development", "lead generation"], "weeks": 3, "pre": ["Communication"]},
    "Marketing": {"cat": "Business", "syn": ["marketing management"], "weeks": 4, "pre": []},
    "Digital Marketing": {"cat": "Business", "syn": ["seo", "social media marketing", "online marketing", "google ads"], "weeks": 5, "pre": ["Marketing"]},
    "Content Writing": {"cat": "Media", "syn": ["copywriting", "blog writing", "content creation"], "weeks": 3, "pre": ["Communication"]},
    "Graphic Design": {"cat": "Media", "syn": ["canva", "photoshop", "adobe photoshop", "illustrator"], "weeks": 5, "pre": []},
    "Video Editing": {"cat": "Media", "syn": ["premiere pro", "video production"], "weeks": 4, "pre": []},
    "Retail Operations": {"cat": "Business", "syn": ["store operations", "merchandising", "visual merchandising"], "weeks": 3, "pre": []},
    "Inventory Management": {"cat": "Operations", "syn": ["stock management", "warehouse management", "inventory control"], "weeks": 3, "pre": ["MS Excel"]},
    "Supply Chain Management": {"cat": "Operations", "syn": ["supply chain", "logistics management", "scm"], "weeks": 5, "pre": ["Inventory Management"]},
    "Human Resources": {"cat": "Business", "syn": ["hr", "recruitment", "talent acquisition", "hr operations"], "weeks": 4, "pre": ["Communication"]},
    "Project Management": {"cat": "Business", "syn": ["project planning", "project coordination"], "weeks": 4, "pre": []},

    # ---------- Finance ----------
    "Accounting": {"cat": "Finance", "syn": ["accounts", "bookkeeping", "book keeping", "financial accounting"], "weeks": 6, "pre": []},
    "Tally": {"cat": "Finance", "syn": ["tally erp", "tally prime", "tally erp 9"], "weeks": 3, "pre": ["Accounting"]},
    "GST": {"cat": "Finance", "syn": ["goods and services tax", "gst filing", "taxation"], "weeks": 3, "pre": ["Accounting"]},
    "Banking Operations": {"cat": "Finance", "syn": ["banking", "branch banking", "bank operations"], "weeks": 4, "pre": []},
    "Financial Analysis": {"cat": "Finance", "syn": ["financial analytics", "financial modelling", "financial modeling"], "weeks": 6, "pre": ["MS Excel", "Accounting"]},
    "Insurance": {"cat": "Finance", "syn": ["insurance sales", "insurance operations"], "weeks": 3, "pre": []},

    # ---------- Engineering / technical ----------
    "AutoCAD": {"cat": "Engineering", "syn": ["auto cad", "cad", "computer aided design"], "weeks": 5, "pre": []},
    "Mechanical Maintenance": {"cat": "Engineering", "syn": ["machine maintenance", "preventive maintenance", "plant maintenance"], "weeks": 6, "pre": []},
    "Electrical Wiring": {"cat": "Engineering", "syn": ["electrician", "wiring", "electrical installation"], "weeks": 6, "pre": []},
    "Electrical Systems": {"cat": "Engineering", "syn": ["electrical engineering", "power systems", "switchgear"], "weeks": 8, "pre": ["Electrical Wiring"]},
    "Welding": {"cat": "Engineering", "syn": ["arc welding", "fabrication"], "weeks": 6, "pre": []},
    "CNC Operation": {"cat": "Engineering", "syn": ["cnc", "cnc machining", "lathe operation", "machining"], "weeks": 6, "pre": []},
    "Quality Control": {"cat": "Engineering", "syn": ["quality inspection", "qc", "quality assurance"], "weeks": 4, "pre": []},
    "Workplace Safety": {"cat": "Engineering", "syn": ["ehs", "hse", "occupational safety", "industrial safety"], "weeks": 2, "pre": []},
    "Automobile Servicing": {"cat": "Engineering", "syn": ["vehicle servicing", "automobile repair", "motor mechanic", "auto mechanic"], "weeks": 6, "pre": []},
    "Lean Manufacturing": {"cat": "Engineering", "syn": ["5s", "kaizen", "six sigma", "lean principles"], "weeks": 3, "pre": []},
    "Solar PV Installation": {"cat": "Engineering", "syn": ["solar installation", "solar pv", "solar energy", "renewable energy"], "weeks": 4, "pre": ["Electrical Wiring"]},
    "Civil Site Supervision": {"cat": "Engineering", "syn": ["site supervision", "construction supervision", "site engineer"], "weeks": 6, "pre": []},
    "Surveying": {"cat": "Engineering", "syn": ["land surveying", "total station"], "weeks": 4, "pre": []},
    "Telecom Networks": {"cat": "Engineering", "syn": ["telecom", "4g", "5g", "optical fiber", "fibre optics", "tower installation"], "weeks": 6, "pre": ["Computer Networking"]},

    # ---------- Healthcare / pharma ----------
    "Patient Care": {"cat": "Healthcare", "syn": ["nursing", "patient handling", "patient management"], "weeks": 6, "pre": []},
    "Pharmacy Operations": {"cat": "Healthcare", "syn": ["pharmacy", "dispensing", "drug store"], "weeks": 4, "pre": []},
    "Medical Lab Techniques": {"cat": "Healthcare", "syn": ["lab technician", "laboratory testing", "pathology lab", "dmlt"], "weeks": 8, "pre": []},
    "Good Manufacturing Practices": {"cat": "Healthcare", "syn": ["gmp", "cgmp"], "weeks": 2, "pre": []},
    "Medical Records": {"cat": "Healthcare", "syn": ["medical coding", "health records", "hospital records"], "weeks": 3, "pre": ["Computer Basics"]},

    # ---------- Agriculture / food ----------
    "Agronomy": {"cat": "Agriculture", "syn": ["crop production", "crop management", "agricultural practices"], "weeks": 6, "pre": []},
    "Food Processing": {"cat": "Agriculture", "syn": ["food technology", "food production"], "weeks": 4, "pre": []},
    "Food Safety": {"cat": "Agriculture", "syn": ["fssai", "haccp", "food hygiene"], "weeks": 2, "pre": []},

    # ---------- Hospitality / travel ----------
    "Front Office Operations": {"cat": "Hospitality", "syn": ["front office", "front desk", "reception"], "weeks": 3, "pre": ["Communication"]},
    "Food & Beverage Service": {"cat": "Hospitality", "syn": ["f&b service", "food and beverage", "restaurant service"], "weeks": 3, "pre": []},
    "Travel Ticketing": {"cat": "Hospitality", "syn": ["ticketing", "travel booking", "reservations"], "weeks": 3, "pre": ["Computer Basics"]},

    # ---------- Languages ----------
    "English": {"cat": "Language", "syn": ["english language", "english speaking"], "weeks": 8, "pre": []},
    "Hindi": {"cat": "Language", "syn": ["hindi language"], "weeks": 8, "pre": []},
    "Regional Language": {"cat": "Language", "syn": ["marathi", "tamil", "telugu", "kannada", "bengali", "gujarati", "malayalam", "punjabi", "odia"], "weeks": 8, "pre": []},
}

# Free, government or well-known learning platforms (base URLs only).
LEARNING_PLATFORMS = {
    "skill_india": ("Skill India Digital Hub", "https://www.skillindiadigital.gov.in"),
    "swayam": ("SWAYAM", "https://swayam.gov.in"),
    "nptel": ("NPTEL", "https://nptel.ac.in"),
    "freecodecamp": ("freeCodeCamp", "https://www.freecodecamp.org"),
    "w3schools": ("W3Schools", "https://www.w3schools.com"),
    "khan": ("Khan Academy", "https://www.khanacademy.org"),
}

_CATEGORY_PLATFORMS = {
    "Programming": ["freecodecamp", "nptel", "swayam"],
    "Web": ["freecodecamp", "w3schools"],
    "Data": ["nptel", "swayam", "freecodecamp"],
    "IT Infrastructure": ["nptel", "skill_india"],
    "Office": ["skill_india", "swayam"],
    "Soft Skills": ["skill_india", "swayam"],
    "Business": ["swayam", "skill_india"],
    "Media": ["skill_india", "swayam"],
    "Operations": ["swayam", "skill_india"],
    "Finance": ["swayam", "skill_india", "khan"],
    "Engineering": ["skill_india", "nptel"],
    "Healthcare": ["skill_india", "swayam"],
    "Agriculture": ["swayam", "skill_india"],
    "Hospitality": ["skill_india"],
    "Language": ["swayam", "skill_india"],
}

# ----- lookup tables built once -----
_LOOKUP = {}
for _name, _info in SKILL_TAXONOMY.items():
    _LOOKUP[_name.lower()] = _name
    for _s in _info["syn"]:
        _LOOKUP[_s.lower()] = _name

# longest phrases first so "advanced excel" wins over "excel"
_PHRASES = sorted(_LOOKUP.keys(), key=len, reverse=True)


def _clean(text: str) -> str:
    text = text.lower().replace("-", " ").replace("_", " ")
    return re.sub(r"\s+", " ", text).strip()


def normalize_skill(raw: str) -> str:
    """Return the canonical skill name, or a title-cased version for unknown skills."""
    if not raw:
        return ""
    key = raw.strip().lower()
    if key in _LOOKUP:
        return _LOOKUP[key]
    key2 = _clean(raw)
    if key2 in _LOOKUP:
        return _LOOKUP[key2]
    return raw.strip()


def normalize_skills(skills) -> list:
    """Normalize a list and remove duplicates while keeping order."""
    seen, out = set(), []
    for s in skills or []:
        n = normalize_skill(s)
        if n and n.lower() not in seen:
            seen.add(n.lower())
            out.append(n)
    return out


def extract_skills(text: str) -> list:
    """
    Rule-based NLP skill extraction.
    Scans the text for every known skill phrase (whole-word match) and returns canonical names.
    Example: "Worked on MS-Excel and Tally ERP, basic python" -> ["MS Excel", "Tally", "Python"]
    """
    if not text:
        return []
    cleaned = " " + _clean(text) + " "
    found, taken = [], []
    for phrase in _PHRASES:
        p = _clean(phrase)
        pattern = r"(?<![a-z0-9+#])" + re.escape(p) + r"(?![a-z0-9+#])"
        for m in re.finditer(pattern, cleaned):
            span = (m.start(), m.end())
            # skip if this span is inside a longer phrase we already matched
            if any(span[0] >= a and span[1] <= b for a, b in taken):
                continue
            taken.append(span)
            canon = _LOOKUP[phrase]
            if canon not in found:
                found.append(canon)
    return found


def skill_info(skill: str) -> dict:
    info = SKILL_TAXONOMY.get(skill)
    if not info:
        return {"category": "Other", "weeks": 4, "prereqs": []}
    return {"category": info["cat"], "weeks": info["weeks"], "prereqs": info["pre"]}


def learning_resources(skill: str) -> list:
    cat = skill_info(skill)["category"]
    keys = _CATEGORY_PLATFORMS.get(cat, ["skill_india", "swayam"])
    return [
        {"platform": LEARNING_PLATFORMS[k][0], "url": LEARNING_PLATFORMS[k][1],
         "hint": f'Search "{skill}" on {LEARNING_PLATFORMS[k][0]}'}
        for k in keys
    ]


def all_skills() -> list:
    return sorted(SKILL_TAXONOMY.keys(), key=str.lower)


# Skills that imply other, more basic skills.
# e.g. someone who knows Python or MS Excel clearly has "Computer Basics".
_IMPLIES_COMPUTER_BASICS = {"Programming", "Web", "Data", "IT Infrastructure", "Office"}


def effective_skills(skills) -> list:
    """Normalized skills plus skills that are clearly implied by them."""
    out = normalize_skills(skills)
    lower = {s.lower() for s in out}
    if "computer basics" not in lower and any(
            SKILL_TAXONOMY.get(s, {}).get("cat") in _IMPLIES_COMPUTER_BASICS for s in out):
        out.append("Computer Basics")
    return out
