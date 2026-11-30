/* internships.js - browse, search and filter all internships */

const state = { page: 1, search: "", sector: "", state: "" };

async function initInternships() {
  if (!renderShell("internships", "Browse Internships")) return;
  try {
    const meta = await API.meta();
    fillSelect("f-sector", meta.sectors, "All sectors");
    fillSelect("f-state", meta.states, "All states");
  } catch (err) { toast(err.message, "error"); }

  const form = document.getElementById("filter-form");
  form.addEventListener("submit", e => {
    e.preventDefault();
    state.page = 1;
    state.search = form.search.value.trim();
    state.sector = form.sector.value;
    state.state = form.state.value;
    loadInternships();
  });
  loadInternships();
}

function fillSelect(id, values, placeholder) {
  const sel = document.getElementById(id);
  sel.innerHTML = `<option value="">${placeholder}</option>` +
    values.map(v => `<option>${escapeHtml(v)}</option>`).join("");
}

async function loadInternships() {
  const grid = document.getElementById("intern-grid");
  const pager = document.getElementById("pager");
  grid.innerHTML = loader();
  pager.innerHTML = "";
  try {
    const res = await API.internships({ search: state.search, sector: state.sector, state: state.state, page: state.page, page_size: 12 });
    document.getElementById("result-count").textContent = `${res.total} internships found`;
    if (!res.items.length) {
      grid.innerHTML = '<div class="card empty" style="grid-column:1/-1">No internships match your filters.</div>';
      return;
    }
    grid.innerHTML = res.items.map(internCard).join("");
    grid.querySelectorAll("[data-detail]").forEach(b => b.onclick = () => showInternshipDetail(+b.dataset.detail));
    grid.querySelectorAll("[data-apply]").forEach(b => b.onclick = () => applyTo(+b.dataset.apply, b));
    if (res.pages > 1) {
      pager.innerHTML = `
        <button class="btn btn-outline btn-sm" id="prev" ${res.page <= 1 ? "disabled" : ""}>&larr; Previous</button>
        <span class="muted">Page ${res.page} of ${res.pages}</span>
        <button class="btn btn-outline btn-sm" id="next" ${res.page >= res.pages ? "disabled" : ""}>Next &rarr;</button>`;
      document.getElementById("prev").onclick = () => { state.page--; loadInternships(); window.scrollTo(0, 0); };
      document.getElementById("next").onclick = () => { state.page++; loadInternships(); window.scrollTo(0, 0); };
    }
  } catch (err) {
    grid.innerHTML = `<div class="alert error" style="grid-column:1/-1">${escapeHtml(err.message)}</div>`;
  }
}

function internCard(i) {
  return `
    <div class="card intern-card">
      <span class="sector">${escapeHtml(i.sector)}</span>
      <h3 style="margin:0">${escapeHtml(i.title)}</h3>
      <div class="muted small">${escapeHtml(i.company)} &middot; ${escapeHtml(i.city)}, ${escapeHtml(i.state)}</div>
      <p class="small" style="margin:.2rem 0">${escapeHtml(i.description)}</p>
      ${chips(i.required_skills)}
      <div class="foot">
        <span class="small"><b>${formatINR(i.stipend_monthly)}</b>/month &middot; ${i.duration_months} months</span>
        <span style="display:flex;gap:.4rem">
          <button class="btn btn-outline btn-sm" data-detail="${i.id}">Details</button>
          <button class="btn btn-accent btn-sm" data-apply="${i.id}">Apply</button>
        </span>
      </div>
    </div>`;
}

document.addEventListener("DOMContentLoaded", initInternships);
