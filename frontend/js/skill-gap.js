/* skill-gap.js - skill gap analysis + recommendations based on the gap + what-if simulator */

let simSkills = [];

async function initSkillGap() {
  if (!renderShell("skill-gap", "Skill Gap Analysis")) return;
  const internshipId = new URLSearchParams(location.search).get("internship");
  if (internshipId) loadInternshipGap(internshipId);
  loadOverallGap();

  try {
    const m = await API.meta();
    document.getElementById("sim-list").innerHTML = m.skills.map(s => `<option value="${escapeHtml(s)}">`).join("");
  } catch (_) { /* datalist is optional */ }
  document.getElementById("sim-add").onclick = addSimSkill;
  document.getElementById("sim-input").addEventListener("keydown", e => {
    if (e.key === "Enter") { e.preventDefault(); addSimSkill(); }
  });
  document.getElementById("sim-run").onclick = runSimulation;
}

/* ---------- gap for one internship ---------- */
async function loadInternshipGap(id) {
  const box = document.getElementById("single-gap");
  box.classList.remove("hidden");
  box.innerHTML = loader("Analysing this internship...");
  try {
    const g = await API.skillGapFor(id);
    box.innerHTML = `
      <div class="card-header"><h2>Skill gap for: ${escapeHtml(g.title)}</h2>
        <span class="muted">${escapeHtml(g.company)}</span></div>
      <div class="gap-head">
        ${scoreRing(g.readiness, "lg")}
        <div>
          <p style="font-weight:600;margin-bottom:.4rem">${escapeHtml(g.verdict)}</p>
          <div class="skill-row"><strong>You have:</strong>${chips(g.matched_required.concat(g.matched_preferred), "green")}</div>
          <div class="skill-row"><strong>Optional extras:</strong>${chips(g.missing_preferred.map(m => m.skill), "grey")}</div>
        </div>
      </div>
      ${g.missing_required.length ? `<h3 style="margin-top:1.2rem">Required skills you are missing (about ${weeks(g.estimated_weeks)})</h3>
        ${g.missing_required.map(m => skillCard(m)).join("")}` : ""}
      <div style="margin-top:1rem;display:flex;gap:.6rem">
        <button class="btn btn-accent" id="gap-apply">Apply for this internship</button>
      </div>`;
    box.querySelector("#gap-apply").onclick = e => applyTo(g.internship_id, e.currentTarget);
  } catch (err) {
    box.innerHTML = `<div class="alert error">${escapeHtml(err.message)}</div>`;
  }
}

/* ---------- overall gap across target roles ---------- */
async function loadOverallGap() {
  const body = document.getElementById("gap-body");
  body.innerHTML = loader("Comparing your skills with the internships you want...");
  try {
    const g = await API.skillGap();
    if (!g.eligibility.eligible) {
      body.innerHTML = `<div class="card"><h3>Eligibility</h3>${eligibilityHtml(g.eligibility)}</div>`;
      return;
    }
    if (!g.pool_size) {
      body.innerHTML = '<div class="card empty">No internships match your qualification yet.</div>';
      return;
    }
    body.innerHTML = `
      <div class="card">
        <div class="gap-head">
          ${scoreRing(g.readiness, "lg")}
          <div>
            <h2 style="margin:0">Overall readiness: ${g.readiness}%</h2>
            <p class="muted" style="margin:.3rem 0">We compared your skills with the <b>${g.pool_size}</b> internships that best match
              your interests, preferred sectors and locations. You are ready to apply for <b>${g.ready_count}</b> of them
              (you have at least 60% of the required skills).</p>
            <div class="skill-row"><strong>Your skills:</strong>${chips(g.your_skills, "green")}</div>
          </div>
        </div>
      </div>
      <div class="grid-2">
        <div class="card">
          <div class="card-header"><h3>Skills to learn - ranked by impact</h3></div>
          <p class="muted small">Ranked by how many more internships each skill would make you ready for (unlocks),
            then by how often it is asked for.</p>
          ${g.skills_to_learn.length ? g.skills_to_learn.map(s => skillCard(s, true)).join("")
            : '<div class="empty">You already have the skills these internships ask for.</div>'}
        </div>
        <div>
          <div class="card">
            <h3>Your learning path (${weeks(g.total_weeks)})</h3>
            <p class="muted small">Prerequisites first, then the high-impact skills.</p>
            ${g.learning_path.length ? `<ol class="timeline">${g.learning_path.map(p => `
              <li data-step="${p.step}" class="${p.is_prerequisite ? "pre" : ""}">
                <b>${escapeHtml(p.skill)}</b> ${p.is_prerequisite ? '<span class="chip amber">prerequisite</span>' : ""}
                <div class="muted small">Week ${p.start_week} - ${p.end_week}</div>
              </li>`).join("")}</ol>` : '<div class="empty">Nothing to learn right now.</div>'}
          </div>
          <div class="card">
            <h3>Recommended after a small skill upgrade</h3>
            <p class="muted small">Internships you are only 1-2 skills away from.</p>
            ${g.stretch_recommendations.length ? g.stretch_recommendations.map(s => `
              <div class="card stretch-card" style="padding:.8rem 1rem">
                <b>${escapeHtml(s.title)}</b>
                <div class="muted small">${escapeHtml(s.company)} &middot; ${escapeHtml(s.city)}, ${escapeHtml(s.state)} &middot; readiness ${s.readiness}%</div>
                <div class="small" style="margin:.3rem 0">${escapeHtml(s.message)}</div>
                <a class="small" href="skill-gap.html?internship=${s.id}"><b>View gap &rarr;</b></a>
              </div>`).join("") : '<div class="empty">No stretch internships found.</div>'}
          </div>
        </div>
      </div>`;
    body.querySelectorAll("[data-sim]").forEach(b => b.onclick = () => {
      if (!simSkills.includes(b.dataset.sim)) simSkills.push(b.dataset.sim);
      renderSimSkills();
      document.getElementById("simulator").scrollIntoView({ behavior: "smooth" });
    });
  } catch (err) {
    body.innerHTML = `<div class="alert error">${escapeHtml(err.message)}</div>`;
  }
}

function skillCard(s, withImpact = false) {
  const res = s.resources.map(r => `<a href="${r.url}" target="_blank" rel="noopener" title="${escapeHtml(r.hint)}">${escapeHtml(r.platform)} &#8599;</a>`).join("");
  const pre = s.missing_prerequisites && s.missing_prerequisites.length
    ? `<div class="small muted">Learn first: ${s.missing_prerequisites.map(escapeHtml).join(", ")}</div>` : "";
  const impact = withImpact ? `
    <div class="small">${s.unlocks ? `Unlocks <b>${s.unlocks}</b> more internship${s.unlocks > 1 ? "s" : ""}` : "Improves your match"}
      &middot; asked for in ${s.demand_count} &middot; readiness +${s.readiness_gain}%</div>
    ${s.unlocked_internships && s.unlocked_internships.length ? `<div class="small muted">e.g. ${s.unlocked_internships.slice(0, 2).map(u => escapeHtml(u.title + " (" + u.company + ")")).join(", ")}</div>` : ""}` : "";
  return `
    <div class="skill-card">
      <div>
        <b>${escapeHtml(s.skill)}</b> <span class="muted small">${escapeHtml(s.category)} &middot; ~${weeks(s.weeks)}</span>
        ${impact}${pre}
      </div>
      <div style="display:flex;flex-direction:column;gap:.35rem;align-items:flex-end">
        ${s.priority ? `<span class="priority ${s.priority}">${s.priority}</span>` : ""}
        ${withImpact ? `<button class="btn btn-outline btn-sm" data-sim="${escapeHtml(s.skill)}">What if?</button>` : ""}
      </div>
      <div class="resources">Learn free on: ${res}</div>
    </div>`;
}

/* ---------- what-if simulator ---------- */
function addSimSkill() {
  const input = document.getElementById("sim-input");
  input.value.split(",").map(s => s.trim()).filter(Boolean).forEach(s => {
    if (!simSkills.includes(s)) simSkills.push(s);
  });
  input.value = "";
  renderSimSkills();
}

function renderSimSkills() {
  const box = document.getElementById("sim-skills");
  box.innerHTML = simSkills.length
    ? simSkills.map((s, k) => `<span class="chip">${escapeHtml(s)}<button type="button" data-k="${k}">&times;</button></span>`).join("")
    : '<span class="muted small">Add one or more skills you plan to learn</span>';
  box.querySelectorAll("[data-k]").forEach(b => b.onclick = () => { simSkills.splice(+b.dataset.k, 1); renderSimSkills(); });
}

async function runSimulation() {
  const out = document.getElementById("sim-result");
  if (!simSkills.length) { toast("Add at least one skill", "error"); return; }
  out.innerHTML = loader("Re-running recommendations...");
  try {
    const r = await API.simulate(simSkills);
    out.innerHTML = `
      <div class="sim-result">
        <div class="box"><span class="muted small">Internships ready to apply</span>
          <b>${r.before.ready_count} &rarr; ${r.after.ready_count}</b><span class="small">${r.newly_ready >= 0 ? "+" : ""}${r.newly_ready}</span></div>
        <div class="box"><span class="muted small">Average score of top 10</span>
          <b>${r.before.avg_top_score} &rarr; ${r.after.avg_top_score}</b></div>
        <div class="box"><span class="muted small">New in your top 10</span><b>${r.new_in_top.length}</b></div>
      </div>
      ${r.new_in_top.length ? `<p style="margin-top:.8rem"><b>New recommendations:</b> ${r.new_in_top.map(n => escapeHtml(`${n.title} (${n.company}, ${n.match_score}%)`)).join("; ")}</p>` : ""}`;
  } catch (err) {
    out.innerHTML = `<div class="alert error">${escapeHtml(err.message)}</div>`;
  }
}

document.addEventListener("DOMContentLoaded", () => { initSkillGap(); renderSimSkills(); });
