/* recommendations.js - AI-ranked internships with explanations (explainable AI) */

const BREAKDOWN_LABELS = {
  skills: "Skill match",
  content: "Profile match (NLP)",
  location: "Location",
  sector: "Sector interest",
  behaviour: "Past applications",
};

async function initRecommendations() {
  if (!renderShell("recommendations", "AI Recommendations")) return;
  document.getElementById("top-n").onchange = loadRecommendations;
  loadRecommendations();
}

async function loadRecommendations() {
  const list = document.getElementById("rec-list");
  const info = document.getElementById("rec-info");
  const topN = document.getElementById("top-n").value;
  list.innerHTML = loader("Running the recommendation engine...");
  info.innerHTML = "";
  try {
    const res = await API.recommendations(topN);
    if (!res.eligibility.eligible) {
      info.innerHTML = `<div class="card"><h3>Eligibility</h3>${eligibilityHtml(res.eligibility)}</div>`;
      list.innerHTML = "";
      return;
    }
    info.innerHTML = `<p class="muted">Ranked ${res.total_considered} internships that match your qualification
      (out of ${res.total_internships}). Showing the top ${res.recommendations.length}.</p>`;
    if (!res.recommendations.length) {
      list.innerHTML = '<div class="card empty">No internships match your qualification yet.</div>';
      return;
    }
    list.innerHTML = res.recommendations.map((r, k) => recCard(r, k + 1)).join("");
    list.querySelectorAll("[data-apply]").forEach(b => b.onclick = () => applyTo(+b.dataset.apply, b));
    list.querySelectorAll("[data-detail]").forEach(b => b.onclick = () => showInternshipDetail(+b.dataset.detail));
    list.querySelectorAll(".why-toggle").forEach(b => b.onclick = () => {
      const box = document.getElementById(b.dataset.target);
      box.classList.toggle("hidden");
      b.textContent = box.classList.contains("hidden") ? "Show score breakdown" : "Hide score breakdown";
    });
  } catch (err) {
    list.innerHTML = `<div class="alert error">${escapeHtml(err.message)}</div>`;
  }
}

function recCard(r, rank) {
  const breakdown = Object.entries(r.breakdown).map(([k, v]) => `
    <span>${BREAKDOWN_LABELS[k] || k}</span>${progressBar(v)}<span>${v}%</span>`).join("");
  const weights = Object.entries(r.weights).map(([k, v]) => `${BREAKDOWN_LABELS[k] || k} ${Math.round(v * 100)}%`).join(" + ");
  return `
    <div class="card rec-card">
      ${scoreRing(r.match_score)}
      <div>
        <div class="rank">#${rank} match</div>
        <h3 style="margin:0">${escapeHtml(r.title)}</h3>
        <div class="meta">
          <span>${escapeHtml(r.company)}</span><span>${escapeHtml(r.city)}, ${escapeHtml(r.state)}</span>
          <span>${escapeHtml(r.sector)}</span><span>${formatINR(r.stipend_monthly)}/month</span>
        </div>
        <b class="small">Why this internship?</b>
        <ul class="reasons">${r.reasons.map(x => `<li>${escapeHtml(x)}</li>`).join("")}</ul>
        <div class="skill-row"><strong>Matched skills:</strong>${chips(r.matched_skills, "green")}</div>
        ${r.missing_skills.length ? `<div class="skill-row"><strong>Skills to learn:</strong>${chips(r.missing_skills, "amber")}</div>` : ""}
        <div style="margin-top:.6rem"><button class="why-toggle" data-target="bd-${r.id}">Show score breakdown</button></div>
        <div id="bd-${r.id}" class="hidden">
          <div class="breakdown">${breakdown}</div>
          <div class="muted small" style="margin-top:.4rem">Final score = ${weights}</div>
        </div>
      </div>
      <div class="actions">
        ${r.already_applied
          ? '<button class="btn btn-outline" disabled>Applied</button>'
          : `<button class="btn btn-accent" data-apply="${r.id}">Apply</button>`}
        <button class="btn btn-outline" data-detail="${r.id}">Details</button>
        <a class="btn btn-outline" href="skill-gap.html?internship=${r.id}">Skill gap</a>
        <span class="small muted" style="text-align:center">Readiness ${r.readiness}%</span>
      </div>
    </div>`;
}

document.addEventListener("DOMContentLoaded", initRecommendations);
