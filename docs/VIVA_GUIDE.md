# Viva Guide - How the Recommendation Engine Works

## 1. The problem (say this first)
Under the PM Internship Scheme lakhs of young people apply for internships across hundreds of companies,
sectors and districts. A student cannot read every listing, does not know which ones they are eligible for,
and does not know which skills are stopping them from getting selected. Our system solves this in five stages:

**Eligibility -> NLP skill understanding -> AI ranking -> Explanation -> Skill-gap analysis**

---

## 2. Stage 1 - Eligibility engine (`ml/eligibility.py`)
A rule-based filter that runs before any recommendation. It checks:

| Rule | Condition |
|---|---|
| Citizenship | Indian citizen |
| Age | 21-24 years, **or** 18-25 for final-year students (April 2026 revision) |
| Education | Not in full-time education (allowed for the final-year route) |
| Employment | Not in full-time employment |
| Family income | Not more than Rs 8 lakh per year |
| Government job | No permanent government employee in the family (self, parents, spouse) |
| Institute | Not a graduate of IIT, IIM, NLU, IISER, NID, IIIT |
| Qualification | Not CA, CMA, CS, MBBS, BDS, MBA or a master's degree |

Each rule returns pass/fail with a message, so the student sees **exactly why** they are or are not eligible.
Then a second, per-internship check removes internships whose minimum qualification
(Class 10 < Class 12 / ITI < Diploma < Graduate) the student does not meet.

**Why rules and not ML here?** Eligibility is a legal requirement. It must be 100% exact and explainable,
so hard rules are the correct tool. ML is used where judgement is needed: ranking.

---

## 3. Stage 2 - NLP skill extraction (`ml/skills.py`)
- A **skill taxonomy** of 74 skills, each with synonyms. Example: "excel", "ms-excel",
  "advanced excel" all map to **MS Excel**; "postgresql" and "mysql" map to **SQL**.
- **Normalization:** whatever the student types is converted to the standard name, so matching is fair.
- **Extraction:** the student pastes a resume or a sentence; the text is lower-cased, cleaned, and searched
  for every skill phrase using whole-word regular expressions, longest phrase first
  (so "advanced excel" is matched before "excel").
- **Implied skills:** if someone knows Python or MS Excel, "Computer Basics" is added automatically.

---

## 4. Stage 3 - Hybrid AI ranking (`ml/recommender.py`)
For every internship the student qualifies for, five scores (0 to 1) are calculated:

| Score | How it is calculated | Weight |
|---|---|---|
| **Skill match** | (required matched + 0.5 x preferred matched) / (required + 0.5 x preferred) | 40% |
| **Content match (NLP)** | TF-IDF vectors of the profile text and internship text, then cosine similarity | 25% |
| **Location** | 1.0 home district, 0.9 home state, 0.8 preferred state, 0.4 willing to relocate, else 0 | 20% |
| **Sector** | 1.0 preferred sector, 0.6 sector mentioned in interests, else 0 | 15% |
| **Behaviour** (only after the student applies) | cosine similarity to the average of internships already applied for | 10% (others scaled to 90%) |

**Final score = sum of (weight x score) x 100**, then internships are sorted from highest to lowest.

### TF-IDF and cosine similarity (likely question)
- **TF (term frequency):** how often a word appears in a document.
- **IDF (inverse document frequency):** log(N / number of documents containing the word), so common words
  like "work" get a low weight and specific words like "tally" or "cnc" get a high weight.
- Each internship and the student profile become vectors of TF x IDF values (we use single words and
  two-word phrases, English stop words removed).
- **Cosine similarity = (A . B) / (|A| |B|)** - the angle between the two vectors; 1 means identical
  direction, 0 means nothing in common. It does not depend on document length.
- Required skills are repeated in the internship text so they carry more weight.

### Why "hybrid"?
Pure skill matching misses context (interests, description). Pure text similarity ignores hard facts
(location, sector). Combining them gives better and more explainable rankings.

### Why not collaborative filtering?
Collaborative filtering needs a lot of past user-internship interactions. A new system has none
(the **cold-start problem**), so we use content-based ranking and add a behaviour signal as soon as the
student applies to something. With real usage data the next step would be collaborative filtering or a
learning-to-rank model trained on who was selected.

---

## 5. Stage 4 - Explainability
Every recommendation shows:
- "Why this internship?" - plain-language reasons (skills you have, location, sector, profile match).
- Matched skills (green) and missing skills (amber).
- A score breakdown bar for each factor and the exact formula with weights.

This matters because a government scheme must be transparent: a student should be able to understand
and trust why something was recommended.

---

## 6. Stage 5 - Skill-gap analysis and skill-gap recommendations (`ml/skill_gap.py`)

1. **Target pool:** we first find the internships the student *wants* - judged without skills, using
   0.50 content + 0.35 sector + 0.15 location (top 25). This avoids telling a software student to learn welding.
2. **Readiness:** for each internship, readiness = required skills the student has / total required.
   A student is "ready" if readiness is at least 60%.
3. **Skills to learn, ranked by impact:** for every missing skill we simulate adding it and count how many
   internships become "ready" (**unlocks**). Ties are broken by **demand** (how often the skill is asked
   for, weighted by how relevant each internship is). Top 3 = High priority.
4. **Stretch recommendations (recommendation by skill gap):** internships the student is only 1-2 skills
   away from, with the message "Learn X and Y (about N weeks) to qualify".
5. **Learning path:** the top skills ordered so prerequisites come first (e.g. Statistics before Machine
   Learning; HTML and CSS before JavaScript) with week-by-week timing and free learning platforms
   (Skill India Digital Hub, SWAYAM, NPTEL, freeCodeCamp...).
6. **What-if simulator:** re-runs the whole engine with the extra skills and shows how many more internships
   become ready and how the average top-10 score changes.

---

## 7. Backend and security
- **FastAPI:** fast Python framework, automatic validation with Pydantic, automatic Swagger docs at `/docs`.
- **REST:** the frontend uses `fetch()` to call JSON endpoints (GET, POST, PUT, DELETE).
- **Passwords:** never stored in plain text. PBKDF2-SHA256 with a random salt and 200,000 iterations.
- **Login:** JWT (JSON Web Token) signed with HS256, valid for 24 hours, sent as `Authorization: Bearer`.
- **SQL injection:** prevented because SQLAlchemy uses parameterised queries.
- **XSS:** every value shown in the page passes through `escapeHtml()` in JavaScript.

## 8. Database (PostgreSQL)
Four tables: `users`, `student_profiles` (1-to-1 with users), `internships`, `applications`
(many-to-many between users and internships, with a unique constraint so a student cannot apply twice).
Skills and preferences are stored as JSON arrays.

---

## 9. Likely viva questions - short answers

**Q. Why HTML/CSS/JS and not React?**
The complexity of the project is in the AI engine and the backend. Plain JavaScript keeps the UI light,
needs no build step, and every line is easy to explain.

**Q. Where is the machine learning?**
TF-IDF vectorization and cosine similarity (scikit-learn) for content matching and the behaviour signal,
combined in a weighted hybrid ranking model, plus NLP skill extraction and the impact-based skill-gap
optimisation.

**Q. How did you choose the weights (40/25/20/15)?**
Skills are the strongest signal of success in an internship, so they get the highest weight; location
matters a lot for PMIS candidates because many cannot relocate; sector reflects interest. The weights are
in one dictionary (`WEIGHTS`) and can be tuned. With real selection data they could be learned
automatically (for example with logistic regression).

**Q. How do you evaluate the recommendations?**
Unit tests check that results are correct for sample students (an IT student gets IT internships first,
an ITI student is never shown graduate-only roles, an ineligible student gets none). With real data we would
measure Precision@K, Recall@K and the application or selection rate of recommended internships.

**Q. What if the student has no skills?**
Content, location and sector scores still work, and the skill-gap page shows the first skills to learn.

**Q. Is the internship data real?**
No. It is sample data with fictional companies, generated in `seed_data.py`. In production it would come
from the PMIS portal listings.

**Q. Limitations / future scope?**
Real data from the portal, Hindi and regional-language interface, resume upload (PDF parsing),
learning-to-rank from selection outcomes, collaborative filtering, an admin panel for companies,
and SMS/WhatsApp alerts.
