/* =====================================================================
   api.js - every call to the FastAPI backend goes through this file.
   It adds the login token to each request and turns errors into messages.
   ===================================================================== */

const API_BASE = (() => {
  const custom = localStorage.getItem("pmis_api");          // optional override
  if (custom) return custom;
  // If the page is served by FastAPI itself (port 8000) use the same origin,
  // otherwise (file://, VS Code Live Server, etc.) call the local backend.
  if (location.protocol === "file:" || (location.port && location.port !== "8000")) {
    return "http://localhost:8000/api";
  }
  return location.origin + "/api";
})();

const TOKEN_KEY = "pmis_token";
const USER_KEY = "pmis_user";

async function request(method, path, body) {
  const headers = { "Content-Type": "application/json" };
  const token = localStorage.getItem(TOKEN_KEY);
  if (token) headers["Authorization"] = "Bearer " + token;

  let res;
  try {
    res = await fetch(API_BASE + path, {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch (e) {
    throw new Error("Cannot reach the server. Is the backend running on port 8000?");
  }

  let data = null;
  const text = await res.text();
  if (text) {
    try { data = JSON.parse(text); } catch { data = { detail: text }; }
  }

  if (res.status === 401 && !path.startsWith("/auth/")) {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
    window.location.href = pagePath("login.html");
    throw new Error("Please log in again");
  }
  if (!res.ok) {
    throw new Error(errorMessage(data) || `Request failed (${res.status})`);
  }
  return data;
}

/* FastAPI returns errors as {detail: "text"} or {detail: [{loc, msg}, ...]} */
function errorMessage(data) {
  if (!data || !data.detail) return null;
  if (typeof data.detail === "string") return data.detail;
  if (Array.isArray(data.detail)) {
    return data.detail.map(d => {
      const field = (d.loc || []).filter(x => x !== "body").join(" ");
      return (field ? field.replace(/_/g, " ") + ": " : "") + (d.msg || "").replace("Value error, ", "");
    }).join("; ");
  }
  return JSON.stringify(data.detail);
}

/* Build a link to a page whether we are on /index.html or /pages/xyz.html */
function pagePath(file) {
  const inPages = location.pathname.includes("/pages/");
  if (file === "index.html") return inPages ? "../index.html" : "index.html";
  return inPages ? file : "pages/" + file;
}

const API = {
  // auth
  register: (data) => request("POST", "/auth/register", data),
  login: (data) => request("POST", "/auth/login", data),
  me: () => request("GET", "/auth/me"),

  // profile
  meta: () => request("GET", "/meta"),
  getProfile: () => request("GET", "/profile"),
  saveProfile: (data) => request("PUT", "/profile", data),
  extractSkills: (text) => request("POST", "/profile/extract-skills", { text }),
  eligibility: () => request("GET", "/eligibility"),

  // internships
  internships: (params = {}) => {
    const q = new URLSearchParams(Object.entries(params).filter(([, v]) => v !== "" && v != null));
    return request("GET", "/internships?" + q.toString());
  },
  internship: (id) => request("GET", `/internships/${id}`),

  // AI
  dashboard: () => request("GET", "/dashboard"),
  recommendations: (topN = 10) => request("GET", `/recommendations?top_n=${topN}`),
  skillGap: () => request("GET", "/skill-gap"),
  skillGapFor: (id) => request("GET", `/skill-gap/internship/${id}`),
  simulate: (skills) => request("POST", "/skill-gap/simulate", { add_skills: skills }),

  // applications
  applications: () => request("GET", "/applications"),
  apply: (internshipId) => request("POST", "/applications", { internship_id: internshipId }),
  withdraw: (id) => request("DELETE", `/applications/${id}`),
};
