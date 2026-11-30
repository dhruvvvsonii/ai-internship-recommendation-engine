/* =====================================================================
   main.js - shared layout (sidebar + top bar) and small UI helpers
   used by every logged-in page.
   ===================================================================== */

const NAV_ITEMS = [
  { page: "dashboard", label: "Dashboard", icon: "&#9632;" },
  { page: "profile", label: "My Profile", icon: "&#9787;" },
  { page: "recommendations", label: "AI Recommendations", icon: "&#9733;" },
  { page: "internships", label: "Browse Internships", icon: "&#9776;" },
  { page: "skill-gap", label: "Skill Gap Analysis", icon: "&#9650;" },
  { page: "applications", label: "My Applications", icon: "&#10003;" },
];

/* Build the sidebar and top bar around the page content */
function renderShell(activePage, title) {
  if (!Auth.requireLogin()) return false;
  const user = Auth.user() || { full_name: "Student" };
  const initials = user.full_name.split(" ").map(w => w[0]).slice(0, 2).join("").toUpperCase();
  const content = document.getElementById("page-content");

  const layout = document.createElement("div");
  layout.className = "layout";
  layout.innerHTML = `
    <aside class="sidebar" id="sidebar">
      <a class="brand" href="dashboard.html" style="text-decoration:none">
        <span class="brand-logo"></span>
        <span>PMIS Recommender<small>AI Internship Engine</small></span>
      </a>
      <nav class="nav">
        ${NAV_ITEMS.map(n => `
          <a href="${n.page}.html" class="${n.page === activePage ? "active" : ""}">
            <span class="ico">${n.icon}</span>${n.label}
          </a>`).join("")}
      </nav>
      <div class="sidebar-footer">
        <div>${escapeHtml(user.full_name)}</div>
        <div class="small" style="color:#9fb3cc">${escapeHtml(user.email || "")}</div>
        <button class="btn btn-sm" id="logout-btn">Log out</button>
      </div>
    </aside>
    <div class="main">
      <header class="topbar">
        <div style="display:flex;align-items:center;gap:.6rem">
          <button class="menu-btn" id="menu-btn" aria-label="Open menu">&#9776;</button>
          <h1>${title}</h1>
        </div>
        <div class="user"><span>${escapeHtml(user.full_name)}</span><div class="avatar">${initials}</div></div>
      </header>
      <main class="content" id="content-slot"></main>
    </div>`;
  document.body.prepend(layout);
  document.getElementById("content-slot").appendChild(content);
  content.classList.remove("hidden");

  document.getElementById("logout-btn").onclick = Auth.logout;
  document.getElementById("menu-btn").onclick = () =>
    document.getElementById("sidebar").classList.toggle("open");
  return true;
}

/* ---------- small helpers ---------- */
function escapeHtml(s) {
  return String(s ?? "").replace(/[&<>"']/g, c =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function weeks(n) {
  return n + (n === 1 ? " week" : " weeks");
}

const QUAL_LABELS = { class_10: "Class 10", class_12: "Class 12", iti: "ITI", diploma: "Diploma", graduate: "Graduate", postgraduate: "Postgraduate" };

function formatINR(n) {
  if (n == null) return "-";
  return "Rs " + Number(n).toLocaleString("en-IN");
}

function toast(message, type = "") {
  let box = document.getElementById("toast-box");
  if (!box) {
    box = document.createElement("div");
    box.id = "toast-box";
    document.body.appendChild(box);
  }
  const t = document.createElement("div");
  t.className = "toast " + type;
  t.textContent = message;
  box.appendChild(t);
  setTimeout(() => t.remove(), 3500);
}

function loader(text = "Loading...") {
  return `<div class="loader"><div class="spinner"></div>${escapeHtml(text)}</div>`;
}

function scoreRing(value, size = "") {
  const v = Math.max(0, Math.min(100, Math.round(value || 0)));
  const color = v >= 70 ? "var(--green)" : v >= 45 ? "var(--saffron)" : "var(--red)";
  return `<div class="ring ${size}" style="--v:${v};--c:${color}"><span>${v}%</span></div>`;
}

function chips(list, cls = "") {
  if (!list || !list.length) return '<span class="muted small">None</span>';
  return `<div class="chips">${list.map(s => `<span class="chip ${cls}">${escapeHtml(s)}</span>`).join("")}</div>`;
}

function progressBar(value, cls = "") {
  return `<div class="progress ${cls}"><span style="width:${Math.max(0, Math.min(100, value))}%"></span></div>`;
}

function openModal(html) {
  closeModal();
  const back = document.createElement("div");
  back.className = "modal-backdrop";
  back.id = "modal";
  back.innerHTML = `<div class="modal"><button class="modal-close" aria-label="Close">&times;</button>${html}</div>`;
  back.addEventListener("click", e => { if (e.target === back) closeModal(); });
  back.querySelector(".modal-close").onclick = closeModal;
  document.body.appendChild(back);
  return back.querySelector(".modal");
}

function closeModal() {
  const m = document.getElementById("modal");
  if (m) m.remove();
}

/* Eligibility result -> list of ticks and crosses */
function eligibilityHtml(elig) {
  if (!elig) return "";
  if (elig.missing_fields && elig.missing_fields.length) {
    return `<div class="alert warning">${escapeHtml(elig.summary)}
      <a href="profile.html"><b>Complete profile &rarr;</b></a></div>`;
  }
  return `
    <div class="alert ${elig.eligible ? "success" : "error"}">${escapeHtml(elig.summary)}</div>
    <ul class="check-list">
      ${elig.checks.map(c => `
        <li><span class="tick ${c.passed ? "ok" : "no"}">${c.passed ? "&#10003;" : "&#10007;"}</span>
          <span><b>${escapeHtml(c.rule)}</b> - <span class="muted">${escapeHtml(c.message)}</span></span></li>`).join("")}
    </ul>`;
}

/* Shared "Apply" action used on several pages */
async function applyTo(id, button) {
  if (button) { button.disabled = true; button.textContent = "Applying..."; }
  try {
    await API.apply(id);
    toast("Application submitted", "success");
    if (button) { button.textContent = "Applied"; button.classList.replace("btn-accent", "btn-outline"); }
    return true;
  } catch (err) {
    toast(err.message, "error");
    if (button) { button.disabled = false; button.textContent = "Apply"; }
    return false;
  }
}

/* Detailed view of one internship + personal skill gap (used by internships & recommendations pages) */
async function showInternshipDetail(id) {
  const modal = openModal(loader("Loading internship..."));
  try {
    const [i, gap] = await Promise.all([API.internship(id), API.skillGapFor(id)]);
    modal.innerHTML = `
      <button class="modal-close" aria-label="Close" onclick="closeModal()">&times;</button>
      <div class="intern-card">
        <span class="sector">${escapeHtml(i.sector)}</span>
        <h2>${escapeHtml(i.title)}</h2>
        <div class="muted">${escapeHtml(i.company)} &middot; ${escapeHtml(i.city)}, ${escapeHtml(i.state)}</div>
      </div>
      <p style="margin-top:1rem">${escapeHtml(i.description)}</p>
      <div class="grid-2-equal" style="margin:1rem 0">
        <div><b>Stipend:</b> ${formatINR(i.stipend_monthly)} / month</div>
        <div><b>Duration:</b> ${i.duration_months} months</div>
        <div><b>Seats:</b> ${i.seats}</div>
        <div><b>Minimum qualification:</b> ${escapeHtml(QUAL_LABELS[i.min_qualification] || i.min_qualification)}</div>
      </div>
      <h3>Required skills</h3>${chips(i.required_skills)}
      <h3 style="margin-top:.8rem">Preferred skills</h3>${chips(i.preferred_skills, "grey")}
      <div class="card" style="margin-top:1.2rem;background:var(--bg)">
        <div class="gap-head">
          ${scoreRing(gap.readiness)}
          <div><h3 style="margin:0">Your readiness for this internship</h3>
          <p class="muted" style="margin:0">${escapeHtml(gap.verdict)}</p></div>
        </div>
        <div class="skill-row" style="margin-top:.8rem"><strong>You have:</strong>${chips(gap.matched_required.concat(gap.matched_preferred), "green")}</div>
        <div class="skill-row"><strong>Missing:</strong>${chips(gap.missing_required.map(m => m.skill), "amber")}</div>
      </div>
      <div style="display:flex;gap:.6rem;margin-top:1.2rem;justify-content:flex-end">
        <a class="btn btn-outline" href="skill-gap.html?internship=${i.id}">Full skill gap</a>
        <button class="btn btn-accent" id="modal-apply">Apply</button>
      </div>`;
    document.getElementById("modal-apply").onclick = (e) => applyTo(i.id, e.currentTarget);
  } catch (err) {
    modal.innerHTML = `<div class="alert error">${escapeHtml(err.message)}</div>`;
  }
}
