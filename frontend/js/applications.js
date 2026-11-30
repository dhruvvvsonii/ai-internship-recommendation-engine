/* applications.js - list and withdraw applications */

async function initApplications() {
  if (!renderShell("applications", "My Applications")) return;
  loadApplications();
}

async function loadApplications() {
  const body = document.getElementById("app-body");
  body.innerHTML = loader();
  try {
    const res = await API.applications();
    const active = res.items.filter(a => a.status !== "withdrawn").length;
    document.getElementById("app-count").textContent =
      `${active} active of ${res.max_active} allowed`;
    if (!res.items.length) {
      body.innerHTML = `<div class="empty">You have not applied yet.
        <div style="margin-top:.8rem"><a class="btn btn-accent" href="recommendations.html">See recommendations</a></div></div>`;
      return;
    }
    body.innerHTML = `
      <div class="table-wrap"><table class="table">
        <thead><tr><th>Internship</th><th>Location</th><th>Match score</th><th>Applied on</th><th>Status</th><th></th></tr></thead>
        <tbody>${res.items.map(a => `
          <tr>
            <td><b>${escapeHtml(a.internship.title)}</b><div class="muted small">${escapeHtml(a.internship.company)}</div></td>
            <td>${escapeHtml(a.internship.city)}, ${escapeHtml(a.internship.state)}</td>
            <td>${a.match_score != null ? a.match_score + "%" : "-"}</td>
            <td>${a.applied_at ? new Date(a.applied_at + (a.applied_at.endsWith("Z") ? "" : "Z")).toLocaleDateString("en-IN") : "-"}</td>
            <td><span class="badge ${a.status}">${a.status}</span></td>
            <td style="white-space:nowrap">
              <button class="btn btn-outline btn-sm" data-detail="${a.internship.id}">View</button>
              ${a.status === "applied" ? `<button class="btn btn-danger btn-sm" data-withdraw="${a.id}">Withdraw</button>` : ""}
            </td>
          </tr>`).join("")}</tbody>
      </table></div>`;
    body.querySelectorAll("[data-detail]").forEach(b => b.onclick = () => showInternshipDetail(+b.dataset.detail));
    body.querySelectorAll("[data-withdraw]").forEach(b => b.onclick = async () => {
      if (!confirm("Withdraw this application?")) return;
      try { await API.withdraw(+b.dataset.withdraw); toast("Application withdrawn"); loadApplications(); }
      catch (err) { toast(err.message, "error"); }
    });
  } catch (err) {
    body.innerHTML = `<div class="alert error">${escapeHtml(err.message)}</div>`;
  }
}

document.addEventListener("DOMContentLoaded", initApplications);
