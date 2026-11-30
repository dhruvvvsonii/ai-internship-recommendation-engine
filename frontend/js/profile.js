/* profile.js - student profile form, NLP skill extraction and eligibility result */

let mySkills = [];
let meta = null;

async function initProfile() {
  if (!renderShell("profile", "My Profile")) return;
  if (new URLSearchParams(location.search).get("welcome")) {
    document.getElementById("welcome").classList.remove("hidden");
  }
  const form = document.getElementById("profile-form");
  try {
    const [m, res] = await Promise.all([API.meta(), API.getProfile()]);
    meta = m;
    buildOptions(m);
    fillForm(form, res.profile);
    setCompleteness(res.completeness);
    showEligibility(await API.eligibility());
  } catch (err) {
    toast(err.message, "error");
  }

  document.getElementById("add-skill").onclick = addSkillFromInput;
  document.getElementById("skill-input").addEventListener("keydown", e => {
    if (e.key === "Enter") { e.preventDefault(); addSkillFromInput(); }
  });
  document.getElementById("extract-btn").onclick = extractFromText;
  form.addEventListener("submit", saveProfile);
}

function buildOptions(m) {
  const opts = (obj) => Object.entries(obj).map(([v, l]) => `<option value="${v}">${escapeHtml(l)}</option>`).join("");
  document.getElementById("highest_qualification").innerHTML = '<option value="">Select</option>' + opts(m.qualifications);
  document.getElementById("institute_type").innerHTML = opts(m.institute_types);
  document.getElementById("professional_qualification").innerHTML = opts(m.professional_qualifications);
  document.getElementById("degree").innerHTML = '<option value="">Not applicable</option>' +
    m.degrees.map(d => `<option>${d}</option>`).join("");
  document.getElementById("state").innerHTML = '<option value="">Select state</option>' +
    m.states.map(s => `<option>${escapeHtml(s)}</option>`).join("");
  document.getElementById("skill-list").innerHTML = m.skills.map(s => `<option value="${escapeHtml(s)}">`).join("");
  document.getElementById("sector-boxes").innerHTML = m.sectors.map(s => `
    <label class="check"><input type="checkbox" name="preferred_sectors" value="${escapeHtml(s)}">${escapeHtml(s)}</label>`).join("");
  document.getElementById("location-boxes").innerHTML = m.states.map(s => `
    <label class="check"><input type="checkbox" name="preferred_locations" value="${escapeHtml(s)}">${escapeHtml(s)}</label>`).join("");
}

function fillForm(form, p) {
  const text = ["date_of_birth", "gender", "phone", "state", "district", "highest_qualification", "degree",
    "institute_name", "institute_type", "professional_qualification", "family_income", "interests", "resume_text"];
  text.forEach(f => { if (form[f] && p[f] != null) form[f].value = p[f]; });
  const bools = ["is_final_year", "in_full_time_education", "is_indian_citizen", "in_full_time_employment",
    "family_govt_employee", "willing_to_relocate"];
  bools.forEach(f => { if (form[f]) form[f].checked = !!p[f]; });
  form.querySelectorAll('[name="preferred_sectors"]').forEach(c => c.checked = (p.preferred_sectors || []).includes(c.value));
  form.querySelectorAll('[name="preferred_locations"]').forEach(c => c.checked = (p.preferred_locations || []).includes(c.value));
  mySkills = p.skills || [];
  renderSkills();
}

function renderSkills() {
  const box = document.getElementById("skills-box");
  box.innerHTML = mySkills.length
    ? mySkills.map((s, k) => `<span class="chip green">${escapeHtml(s)}<button type="button" data-rm="${k}" aria-label="Remove">&times;</button></span>`).join("")
    : '<span class="muted small">No skills added yet</span>';
  box.querySelectorAll("[data-rm]").forEach(b => b.onclick = () => { mySkills.splice(+b.dataset.rm, 1); renderSkills(); });
}

function addSkill(s) {
  s = s.trim();
  const known = meta && meta.skills.find(k => k.toLowerCase() === s.toLowerCase());
  if (known) s = known;                     // use the standard spelling, e.g. "python" -> "Python"
  if (s && !mySkills.some(x => x.toLowerCase() === s.toLowerCase())) mySkills.push(s);
}

function addSkillFromInput() {
  const input = document.getElementById("skill-input");
  input.value.split(",").forEach(addSkill);
  input.value = "";
  renderSkills();
}

async function extractFromText() {
  const text = document.getElementById("resume_text").value;
  if (!text.trim()) { toast("Paste your resume or describe your experience first", "error"); return; }
  try {
    const res = await API.extractSkills(text);
    const before = mySkills.length;
    res.skills.forEach(addSkill);
    renderSkills();
    toast(res.skills.length ? `Found ${res.skills.length} skills (${mySkills.length - before} new)` : "No known skills found in the text",
      res.skills.length ? "success" : "");
  } catch (err) { toast(err.message, "error"); }
}

function collectForm(form) {
  const val = f => form[f].value.trim() || null;
  return {
    date_of_birth: val("date_of_birth"),
    gender: val("gender"),
    phone: val("phone"),
    state: val("state"),
    district: val("district"),
    highest_qualification: val("highest_qualification"),
    degree: val("degree"),
    institute_name: val("institute_name"),
    institute_type: form.institute_type.value,
    professional_qualification: form.professional_qualification.value,
    is_final_year: form.is_final_year.checked,
    in_full_time_education: form.in_full_time_education.checked,
    is_indian_citizen: form.is_indian_citizen.checked,
    in_full_time_employment: form.in_full_time_employment.checked,
    family_income: form.family_income.value === "" ? null : parseInt(form.family_income.value, 10),
    family_govt_employee: form.family_govt_employee.checked,
    skills: mySkills,
    interests: form.interests.value.trim(),
    resume_text: form.resume_text.value.trim(),
    preferred_sectors: [...form.querySelectorAll('[name="preferred_sectors"]:checked')].map(c => c.value),
    preferred_locations: [...form.querySelectorAll('[name="preferred_locations"]:checked')].map(c => c.value),
    willing_to_relocate: form.willing_to_relocate.checked,
  };
}

async function saveProfile(e) {
  e.preventDefault();
  const form = e.target;
  const btn = document.getElementById("save-btn");
  btn.disabled = true; btn.textContent = "Saving...";
  try {
    const res = await API.saveProfile(collectForm(form));
    mySkills = res.profile.skills;
    renderSkills();
    setCompleteness(res.completeness);
    showEligibility(res.eligibility);
    toast("Profile saved", "success");
    document.getElementById("eligibility-box").scrollIntoView({ behavior: "smooth" });
  } catch (err) {
    toast(err.message, "error");
  } finally {
    btn.disabled = false; btn.textContent = "Save profile";
  }
}

function setCompleteness(v) {
  document.getElementById("completeness-text").textContent = v + "%";
  document.getElementById("completeness-bar").innerHTML = progressBar(v);
}

function showEligibility(elig) {
  document.getElementById("eligibility-box").innerHTML = eligibilityHtml(elig) +
    (elig.eligible ? '<a class="btn btn-accent" style="margin-top:1rem" href="recommendations.html">See my recommendations &rarr;</a>' : "");
}

document.addEventListener("DOMContentLoaded", initProfile);
