/* dashboard.js - summary of profile, eligibility, top matches and skills to learn */

async function initDashboard() {
  if (!renderShell("dashboard", "Dashboard")) return;
  const slot = document.getElementById("dashboard-body");
  slot.innerHTML = loader("Preparing your dashboard...");
  try {
    const d = await API.dashboard();
    slot.innerHTML = dashboardHtml(d);
    slot.querySelectorAll("[data-detail]").forEach(b =>
      b.onclick = () => showInternshipDetail(+b.dataset.detail));
  } catch (err) {
    slot.innerHTML = `<div class="alert error">${escapeHtml(err.message)}</div>`;
  }
}

function dashboardHtml(d) {
  const firstName = escapeHtml(d.user.full_name.split(" ")[0]);
  const e = d.eligibility;
  const banner = d.completeness < 100
    ? `<div class="alert info">Your profile is ${d.completeness}% complete. A complete profile gives better recommendations.
        <a href="profile.html"><b>Update profile &rarr;</b></a></div>` : "";

  const recs = d.top_recommendations.length
    ? d.top_recommendations.map(r => `
        <div class="rec-card" style="grid-template-columns:auto 1fr auto;padding:.6rem 0;border-bottom:1px solid var(--border)">
          ${scoreRing(r.match_score)}
          <div><h4 style="margin:0">${escapeHtml(r.title)}</h4>
            <div class="muted small">${escapeHtml(r.company)} &middot; ${escapeHtml(r.city)}</div>
            <div class="small" style="margin-top:.2rem">${escapeHtml(r.reasons[0] || "")}</div></div>
          <button class="btn btn-outline btn-sm" data-detail="${r.id}">View</button>
        </div>`).join("")
    : `<div class="empty">${e.eligible ? "No matches yet - add skills and preferences to your profile."
        : "Recommendations appear once you are eligible and your profile is complete."}</div>`;

  const skills = d.top_skills.length
    ? d.top_skills.map(s => `
        <div style="display:flex;justify-content:space-between;align-items:center;padding:.5rem 0;border-bottom:1px solid var(--border)">
          <div><b>${escapeHtml(s.skill)}</b><div class="muted small">Needed in ${s.demand_count} matching internships &middot; ~${weeks(s.weeks)}</div></div>
          <span class="priority ${s.priority}">${s.priority}</span>
        </div>`).join("")
    : '<div class="empty">Complete your profile to see skill suggestions.</div>';

  return `
    <h2 style="margin-bottom:.2rem">Namaste, ${firstName}</h2>
    <p class="muted">Here is your internship summary under the PM Internship Scheme.</p>
    ${banner}
    <div class="stats">
      <div class="card stat"><span class="label">Profile completeness</span><span class="value">${d.completeness}%</span>${progressBar(d.completeness)}</div>
      <div class="card stat"><span class="label">Scheme eligibility</span>
        <span class="value" style="font-size:1.2rem;color:${e.eligible ? "var(--green)" : "var(--red)"}">${e.eligible ? "Eligible" : (e.missing_fields?.length ? "Incomplete" : "Not eligible")}</span>
        <span class="muted small">${e.route === "final_year_student" ? "Final-year student route" : ""}</span></div>
      <div class="card stat"><span class="label">Internships ready to apply</span><span class="value">${d.ready_count}</span>
        <span class="muted small">of ${d.target_internships ?? 0} that match your interests</span></div>
      <div class="card stat"><span class="label">Applications</span><span class="value">${d.applications} / ${d.max_applications}</span>
        <a class="small" href="applications.html">View applications</a></div>
    </div>
    <div class="grid-2">
      <div class="card">
        <div class="card-header"><h3>Top AI recommendations</h3><a class="btn btn-outline btn-sm" href="recommendations.html">See all</a></div>
        ${recs}
      </div>
      <div>
        <div class="card">
          <div class="card-header"><h3>Skills to learn next</h3><a class="btn btn-outline btn-sm" href="skill-gap.html">Skill gap</a></div>
          ${d.readiness != null ? `<div class="small muted" style="margin-bottom:.3rem">Overall readiness for your target roles: <b>${d.readiness}%</b></div>${progressBar(d.readiness, "saffron")}` : ""}
          ${skills}
        </div>
        <div class="card"><h3>Eligibility check</h3>${eligibilityHtml(e)}</div>
      </div>
    </div>`;
}

document.addEventListener("DOMContentLoaded", initDashboard);
