/* =====================================================================
   auth.js - login, register, logout and page protection.
   ===================================================================== */

const Auth = {
  token: () => localStorage.getItem(TOKEN_KEY),
  user: () => {
    try { return JSON.parse(localStorage.getItem(USER_KEY)) || null; } catch { return null; }
  },
  isLoggedIn: () => !!localStorage.getItem(TOKEN_KEY),

  saveSession(data) {
    localStorage.setItem(TOKEN_KEY, data.access_token);
    localStorage.setItem(USER_KEY, JSON.stringify(data.user));
  },

  logout() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
    window.location.href = pagePath("login.html");
  },

  /* call at the top of every logged-in page */
  requireLogin() {
    if (!Auth.isLoggedIn()) {
      window.location.href = pagePath("login.html");
      return false;
    }
    return true;
  },
};

/* ---------- login page ---------- */
function initLoginPage() {
  if (Auth.isLoggedIn()) { window.location.href = "dashboard.html"; return; }
  const form = document.getElementById("login-form");
  const errorBox = document.getElementById("form-error");
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    errorBox.classList.add("hidden");
    const btn = form.querySelector("button[type=submit]");
    btn.disabled = true; btn.textContent = "Logging in...";
    try {
      const data = await API.login({
        email: form.email.value.trim(),
        password: form.password.value,
      });
      Auth.saveSession(data);
      window.location.href = "dashboard.html";
    } catch (err) {
      errorBox.textContent = err.message;
      errorBox.classList.remove("hidden");
    } finally {
      btn.disabled = false; btn.textContent = "Log in";
    }
  });
}

/* ---------- register page ---------- */
function initRegisterPage() {
  if (Auth.isLoggedIn()) { window.location.href = "dashboard.html"; return; }
  const form = document.getElementById("register-form");
  const errorBox = document.getElementById("form-error");
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    errorBox.classList.add("hidden");
    if (form.password.value !== form.confirm.value) {
      errorBox.textContent = "Passwords do not match";
      errorBox.classList.remove("hidden");
      return;
    }
    const btn = form.querySelector("button[type=submit]");
    btn.disabled = true; btn.textContent = "Creating account...";
    try {
      const data = await API.register({
        full_name: form.full_name.value.trim(),
        email: form.email.value.trim(),
        password: form.password.value,
      });
      Auth.saveSession(data);
      window.location.href = "profile.html?welcome=1";   // new users complete their profile first
    } catch (err) {
      errorBox.textContent = err.message;
      errorBox.classList.remove("hidden");
    } finally {
      btn.disabled = false; btn.textContent = "Create account";
    }
  });
}
