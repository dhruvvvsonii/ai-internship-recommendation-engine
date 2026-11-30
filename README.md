# AI-based Internship Recommendation Engine for the PM Internship Scheme

A web application that checks a student's eligibility for the PM Internship Scheme (PMIS),
recommends the best-fitting internships using machine learning, explains every recommendation,
and shows the student which skills to learn next (skill-gap analysis).

**Tech stack**

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript (ES6+) - no framework |
| Backend | Python 3.10+, FastAPI, REST API, JWT login |
| Database | PostgreSQL (SQLAlchemy ORM) |
| ML / NLP | Scikit-learn (TF-IDF + cosine similarity), rule-based NLP skill extraction |

```
HTML + CSS + JavaScript  ->  REST API (fetch)  ->  FastAPI  ->  PostgreSQL
                                                     |
                                                     v
                         Eligibility -> NLP -> Ranking -> Explainability -> Skill gap
```

---

## 1. Setup (Windows / Linux / macOS)

### Step 1 - Install software
- Python 3.10 or newer: https://www.python.org/downloads/ (tick "Add Python to PATH")
- PostgreSQL: https://www.postgresql.org/download/ (remember the password you set for the `postgres` user)

### Step 2 - Database
**Recommended for local development:** no database installation is required. The app uses a local SQLite file (`backend/pmis.db`) automatically.

**Optional PostgreSQL:** create `pmis_db` in pgAdmin/psql and use `backend/requirements-postgres.txt` plus a PostgreSQL `DATABASE_URL`.

### Step 3 - Install Python packages
```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux / macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### Step 4 - Configure
Copy `backend/.env.example` to `backend/.env`. For local SQLite development, the example defaults
to a local database file. To use PostgreSQL locally, set `DATABASE_URL` to your local connection
string and install `backend/requirements-postgres.txt`:
```
DATABASE_URL=sqlite:///./pmis.db
SECRET_KEY=replace-with-a-long-random-secret

# Optional PostgreSQL: DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/pmis_db
# Install backend/requirements-postgres.txt when using PostgreSQL.
```

### Step 5 - Run
```bash
uvicorn app.main:app --reload
```
Open **http://localhost:8000** in the browser.

- Tables are created automatically and 88 sample internships are loaded on the first run.
- Interactive API documentation (Swagger): **http://localhost:8000/docs**

> **No PostgreSQL? (backup for a quick demo)** Put this line in `.env` instead and the app runs on a
> local SQLite file with no other changes:
> `DATABASE_URL=sqlite:///./pmis.db`

### Step 6 - Try it
1. Register a new account.
2. Fill in the profile (date of birth, qualification, family income, skills, preferred sectors and states).
   Paste a few lines about yourself and click **Extract skills with AI**.
3. Save the profile and open **AI Recommendations**, **Skill Gap Analysis** and the **What-if simulator**.

### Run the ML tests
```bash
cd backend
python -m tests.test_ml
```

---

## 2. Project structure

```
pmis-recommender/
├── frontend/
│   ├── index.html                 landing page
│   ├── css/  style.css  dashboard.css  responsive.css
│   ├── js/
│   │   ├── api.js                 all calls to the backend (fetch + JWT)
│   │   ├── auth.js                login, register, logout, page protection
│   │   ├── main.js                sidebar layout + shared UI helpers
│   │   ├── dashboard.js
│   │   ├── profile.js             profile form + NLP skill extraction
│   │   ├── recommendations.js     ranked list with explanations
│   │   ├── internships.js         search / filter / pagination
│   │   ├── skill-gap.js           skill gap, learning path, what-if simulator
│   │   └── applications.js
│   ├── pages/  login, register, dashboard, profile, recommendations,
│   │           internships, skill-gap, applications (.html)
│   └── assets/ images/  icons/
├── backend/
│   ├── app/
│   │   ├── main.py                FastAPI app, routers, serves the frontend
│   │   ├── config.py  database.py  models.py  schemas.py  security.py  services.py
│   │   ├── seed.py  seed_data.py  sample internships
│   │   ├── routers/               auth, profile, internships, recommendations,
│   │   │                          applications, meta (dashboard)
│   │   └── ml/
│   │       ├── eligibility.py     PMIS eligibility rules
│   │       ├── skills.py          skill taxonomy, synonyms, NLP extraction
│   │       ├── recommender.py     hybrid ranking + explanations
│   │       └── skill_gap.py       skill gap, skill-gap recommendations, simulator
│   ├── tests/test_ml.py
│   ├── requirements.txt
│   └── .env.example
├── database/
│   ├── schema.sql                 same tables in plain SQL
│   └── seed.sql                   sample internships in plain SQL
└── docs/VIVA_GUIDE.md             how everything works + likely viva questions
```

---

## 3. REST API

All endpoints except register, login, meta and health need the header `Authorization: Bearer <token>`.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Create account, returns JWT |
| POST | `/api/auth/login` | Log in, returns JWT |
| GET | `/api/auth/me` | Current user |
| GET / PUT | `/api/profile` | Read / save student profile |
| POST | `/api/profile/extract-skills` | NLP: find skills in free text |
| GET | `/api/eligibility` | PMIS eligibility check with reasons |
| GET | `/api/internships?search=&sector=&state=&page=` | Browse internships |
| GET | `/api/internships/{id}` | One internship |
| GET | `/api/recommendations?top_n=10` | AI-ranked internships with explanations |
| GET | `/api/skill-gap` | Overall skill gap, skills to learn, stretch recommendations, learning path |
| GET | `/api/skill-gap/internship/{id}` | Skill gap for one internship |
| POST | `/api/skill-gap/simulate` | What-if: `{"add_skills": ["Power BI"]}` |
| GET / POST | `/api/applications` | List / submit applications |
| DELETE | `/api/applications/{id}` | Withdraw an application |
| GET | `/api/dashboard` | Dashboard summary |
| GET | `/api/meta` | Dropdown values (sectors, states, skills ...) |

---

## 4. Important notes
- **Sample data:** the internships use fictional company names. A real deployment would load listings
  from the partner companies on the PMIS portal.
- **Eligibility rules** are kept in `backend/app/ml/eligibility.py` (`RULES`). They follow the published
  scheme rules, including the April 2026 change that lets final-year students aged 18-25 apply.
  Confirm current rules at https://pminternship.mca.gov.in before relying on them.
- The limit of active applications per student is set by `MAX_ACTIVE_APPLICATIONS` in `.env` (default 5).
