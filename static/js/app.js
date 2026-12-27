(() => {
  // ---- Helpers ----
  const $ = (id) => document.getElementById(id);

  function getCookie(name) {
    const match = document.cookie.match(new RegExp("(^| )" + name + "=([^;]+)"));
    return match ? decodeURIComponent(match[2]) : "";
  }

  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text == null ? "" : String(text);
    return div.innerHTML;
  }

  function shortToken(tok) {
    if (!tok) return "None";
    return tok.length > 36 ? tok.slice(0, 20) + "..." + tok.slice(-12) : tok;
  }

  function getBasicHeader() {
    const u = $("basic-username").value.trim();
    const p = $("basic-password").value;
    return "Basic " + btoa(`${u}:${p}`);
  }

  function getDrfToken() {
    return localStorage.getItem("authlab_drf_token") || "";
  }

  function setDrfToken(tok) {
    if (tok) localStorage.setItem("authlab_drf_token", tok);
    else localStorage.removeItem("authlab_drf_token");
    $("token-value").textContent = tok || "None";
  }

  function getJwtAccess() {
    return localStorage.getItem("authlab_jwt_access") || "";
  }

  function getJwtRefresh() {
    return localStorage.getItem("authlab_jwt_refresh") || "";
  }

  function setJwtTokens(access, refresh) {
    if (access !== undefined) {
      if (access) localStorage.setItem("authlab_jwt_access", access);
      else localStorage.removeItem("authlab_jwt_access");
    }
    if (refresh !== undefined) {
      if (refresh) localStorage.setItem("authlab_jwt_refresh", refresh);
      else localStorage.removeItem("authlab_jwt_refresh");
    }
    $("jwt-access-value").textContent = shortToken(getJwtAccess());
    $("jwt-refresh-value").textContent = shortToken(getJwtRefresh());
  }

  function logResponse(method, url, status, headerNote, data) {
    const ok = status >= 200 && status < 300;
    const badgeClass = ok ? "status-ok" : "status-err";
    $("resp-meta").innerHTML =
      `<span class="${badgeClass}">${status}</span> ` +
      `<code>${escapeHtml(method)} ${escapeHtml(url)}</code>` +
      (headerNote ? ` &middot; ${escapeHtml(headerNote)}` : "");
    $("resp-body").textContent = JSON.stringify(data, null, 2);
  }

  async function apiRequest(url, { method = "GET", headers = {}, body = null, useCsrf = false, headerNote = "" } = {}) {
    const finalHeaders = { ...headers };
    if (body !== null) {
      finalHeaders["Content-Type"] = "application/json";
    }
    if (useCsrf && !["GET", "HEAD", "OPTIONS"].includes(method.toUpperCase())) {
      const csrf = getCookie("csrftoken");
      if (csrf) finalHeaders["X-CSRFToken"] = csrf;
    }

    const res = await fetch(url, {
      method,
      headers: finalHeaders,
      body: body !== null ? JSON.stringify(body) : null,
      credentials: "same-origin",
    });

    let data;
    try {
      data = await res.json();
    } catch {
      data = { status: res.status, text: res.statusText };
    }
    logResponse(method, url, res.status, headerNote, data);
    return { ok: res.ok, status: res.status, data };
  }

  function renderItems(containerId, items, onDelete) {
    const el = $(containerId);
    if (!items || items.length === 0) {
      el.innerHTML = `<p class="muted">No items yet.</p>`;
      return;
    }
    el.innerHTML = items
      .map((item) => {
        const created = new Date(item.created_at).toLocaleString();
        const delBtn = onDelete
          ? `<button type="button" class="btn btn-danger-outline btn-sm" data-del-id="${item.id}">Delete</button>`
          : `<span class="endpoint-tag">${escapeHtml(item.auth_type_display || item.auth_type)}</span>`;
        return `
          <div class="item-row">
            <div class="item-info">
              <strong>#${item.id} &mdash; ${escapeHtml(item.title)}</strong>
              ${item.description ? `<div class="muted">${escapeHtml(item.description)}</div>` : ""}
              <div class="item-meta">Owner: <code>${escapeHtml(item.owner_username)}</code> &middot; ${escapeHtml(created)}</div>
            </div>
            <div>${delBtn}</div>
          </div>`;
      })
      .join("");

    if (onDelete) {
      el.querySelectorAll("[data-del-id]").forEach((btn) => {
        btn.addEventListener("click", () => onDelete(btn.getAttribute("data-del-id")));
      });
    }
  }

  // ---- Tabs ----
  document.querySelectorAll(".tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      const target = tab.getAttribute("data-tab");
      document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      tab.classList.add("active");
      $("panel-" + target).classList.add("active");
      if (target === "overview") loadOverview();
      if (target === "view-specific") loadViewSpecificItems();
    });
  });

  // ---- Register User ----
  $("toggle-register").addEventListener("click", () => {
    $("register-card").classList.toggle("hidden");
  });

  $("register-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const res = await apiRequest("/api/register/", {
      method: "POST",
      headerNote: "No Auth (AllowAny)",
      body: {
        username: $("reg-username").value.trim(),
        email: $("reg-email").value.trim(),
        password: $("reg-password").value,
      },
    });
    if (res.ok) e.target.reset();
  });

  // ---- 1. Global Basic Auth ----
  async function loadBasicItems() {
    const res = await apiRequest("/api/basic/items/", {
      headers: { Authorization: getBasicHeader() },
      headerNote: "Authorization: Basic ...",
    });
    if (res.ok) {
      renderItems("basic-items", res.data.items, deleteBasicItem);
    } else {
      $("basic-items").innerHTML = `<p class="muted">Auth failed (${res.status}). Check username/password.</p>`;
    }
  }

  async function deleteBasicItem(id) {
    const res = await apiRequest(`/api/basic/items/${id}/`, {
      method: "DELETE",
      headers: { Authorization: getBasicHeader() },
      headerNote: "Authorization: Basic ...",
    });
    if (res.ok) loadBasicItems();
  }

  $("basic-load-btn").addEventListener("click", loadBasicItems);
  $("basic-add-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const res = await apiRequest("/api/basic/items/", {
      method: "POST",
      headers: { Authorization: getBasicHeader() },
      headerNote: "Authorization: Basic ...",
      body: { title: $("basic-title").value.trim(), description: $("basic-desc").value.trim() },
    });
    if (res.ok) {
      $("basic-title").value = "";
      $("basic-desc").value = "";
      loadBasicItems();
    }
  });

  // ---- 2. View-Specific Auth ----
  async function testVsPublic() {
    await apiRequest("/api/view-specific/public/", { headerNote: "No Auth (AllowAny)" });
  }

  async function loadViewSpecificItems() {
    const res = await apiRequest("/api/view-specific/items/", { headerNote: "No Auth (Read-only public)" });
    if (res.ok) {
      renderItems("vs-items", res.data.items, deleteViewSpecificItem);
    }
  }

  async function deleteViewSpecificItem(id) {
    const mode = $("vs-delete-mode").value;
    let headers = {};
    let note = "";
    if (mode === "token") {
      headers = { Authorization: `Token ${getDrfToken()}` };
      note = "Authorization: Token ...";
    } else if (mode === "jwt") {
      headers = { Authorization: `Bearer ${getJwtAccess()}` };
      note = "Authorization: Bearer ...";
    } else {
      headers = { Authorization: getBasicHeader() };
      note = "Authorization: Basic ... (rejected on this view)";
    }
    const res = await apiRequest(`/api/view-specific/items/${id}/`, {
      method: "DELETE",
      headers,
      headerNote: note,
    });
    if (res.ok) loadViewSpecificItems();
  }

  $("vs-public-btn").addEventListener("click", testVsPublic);
  $("vs-load-btn").addEventListener("click", loadViewSpecificItems);
  $("vs-add-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const mode = $("vs-add-mode").value;
    const opts = {
      method: "POST",
      body: { title: $("vs-title").value.trim(), description: $("vs-desc").value.trim() },
    };
    if (mode === "basic") {
      opts.headers = { Authorization: getBasicHeader() };
      opts.headerNote = "Authorization: Basic ...";
    } else {
      opts.useCsrf = true;
      opts.headerNote = "Session Cookie + X-CSRFToken";
    }
    const res = await apiRequest("/api/view-specific/items/", opts);
    if (res.ok) {
      $("vs-title").value = "";
      $("vs-desc").value = "";
      loadViewSpecificItems();
    }
  });

  // ---- 3. Token Auth ----
  async function loadTokenItems() {
    const tok = getDrfToken();
    const res = await apiRequest("/api/token/items/", {
      headers: tok ? { Authorization: `Token ${tok}` } : {},
      headerNote: tok ? "Authorization: Token ..." : "No Token",
    });
    if (res.ok) {
      renderItems("token-items", res.data.items, deleteTokenItem);
    } else {
      $("token-items").innerHTML = `<p class="muted">Auth required (${res.status}). Obtain a token first.</p>`;
    }
  }

  async function deleteTokenItem(id) {
    const res = await apiRequest(`/api/token/items/${id}/`, {
      method: "DELETE",
      headers: { Authorization: `Token ${getDrfToken()}` },
      headerNote: "Authorization: Token ...",
    });
    if (res.ok) loadTokenItems();
  }

  $("token-login-btn").addEventListener("click", async () => {
    const res = await apiRequest("/api/token/login/", {
      method: "POST",
      headerNote: "No Auth (Obtain Token)",
      body: { username: $("token-username").value.trim(), password: $("token-password").value },
    });
    if (res.ok && res.data.token) {
      setDrfToken(res.data.token);
      loadTokenItems();
    }
  });

  $("token-logout-btn").addEventListener("click", async () => {
    const res = await apiRequest("/api/token/logout/", {
      method: "POST",
      headers: { Authorization: `Token ${getDrfToken()}` },
      headerNote: "Authorization: Token ...",
    });
    if (res.ok) {
      setDrfToken("");
      $("token-items").innerHTML = `<p class="muted">Token revoked.</p>`;
    }
  });

  $("token-load-btn").addEventListener("click", loadTokenItems);
  $("token-add-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const res = await apiRequest("/api/token/items/", {
      method: "POST",
      headers: { Authorization: `Token ${getDrfToken()}` },
      headerNote: "Authorization: Token ...",
      body: { title: $("token-title").value.trim(), description: $("token-desc").value.trim() },
    });
    if (res.ok) {
      $("token-title").value = "";
      $("token-desc").value = "";
      loadTokenItems();
    }
  });

  // ---- 4. Session Auth ----
  async function checkSession() {
    const res = await fetch("/api/session/whoami/", { credentials: "same-origin" });
    if (res.ok) {
      const data = await res.json();
      $("session-status").textContent = data.authenticated
        ? `Logged in as '${data.username}' (session: ${data.session_key_preview})`
        : "Not logged in";
    }
  }

  async function loadSessionItems() {
    const res = await apiRequest("/api/session/items/", {
      headerNote: "Session Cookie",
    });
    if (res.ok) {
      renderItems("session-items", res.data.items, deleteSessionItem);
    } else {
      $("session-items").innerHTML = `<p class="muted">Auth required (${res.status}). Login with session first.</p>`;
    }
  }

  async function deleteSessionItem(id) {
    const res = await apiRequest(`/api/session/items/${id}/`, {
      method: "DELETE",
      useCsrf: true,
      headerNote: "Session Cookie + X-CSRFToken",
    });
    if (res.ok) loadSessionItems();
  }

  $("session-login-btn").addEventListener("click", async () => {
    const res = await apiRequest("/api/session/login/", {
      method: "POST",
      useCsrf: true,
      headerNote: "No Auth (Create Session)",
      body: { username: $("session-username").value.trim(), password: $("session-password").value },
    });
    if (res.ok) {
      await checkSession();
      loadSessionItems();
    }
  });

  $("session-logout-btn").addEventListener("click", async () => {
    const res = await apiRequest("/api/session/logout/", {
      method: "POST",
      useCsrf: true,
      headerNote: "Session Cookie + X-CSRFToken",
    });
    if (res.ok) {
      await checkSession();
      $("session-items").innerHTML = `<p class="muted">Session ended.</p>`;
    }
  });

  $("session-load-btn").addEventListener("click", loadSessionItems);
  $("session-add-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const res = await apiRequest("/api/session/items/", {
      method: "POST",
      useCsrf: true,
      headerNote: "Session Cookie + X-CSRFToken",
      body: { title: $("session-title").value.trim(), description: $("session-desc").value.trim() },
    });
    if (res.ok) {
      $("session-title").value = "";
      $("session-desc").value = "";
      loadSessionItems();
    }
  });

  // ---- 5. JWT Auth ----
  async function loadJwtItems() {
    const access = getJwtAccess();
    const res = await apiRequest("/api/jwt/items/", {
      headers: access ? { Authorization: `Bearer ${access}` } : {},
      headerNote: access ? "Authorization: Bearer ..." : "No Access Token",
    });
    if (res.ok) {
      renderItems("jwt-items", res.data.items, deleteJwtItem);
    } else {
      $("jwt-items").innerHTML = `<p class="muted">Auth required (${res.status}). Obtain a JWT pair first.</p>`;
    }
  }

  async function deleteJwtItem(id) {
    const res = await apiRequest(`/api/jwt/items/${id}/`, {
      method: "DELETE",
      headers: { Authorization: `Bearer ${getJwtAccess()}` },
      headerNote: "Authorization: Bearer ...",
    });
    if (res.ok) loadJwtItems();
  }

  $("jwt-login-btn").addEventListener("click", async () => {
    const res = await apiRequest("/api/jwt/token/", {
      method: "POST",
      headerNote: "No Auth (Obtain JWT Pair)",
      body: { username: $("jwt-username").value.trim(), password: $("jwt-password").value },
    });
    if (res.ok && res.data.access) {
      setJwtTokens(res.data.access, res.data.refresh);
      loadJwtItems();
    }
  });

  $("jwt-refresh-btn").addEventListener("click", async () => {
    const res = await apiRequest("/api/jwt/token/refresh/", {
      method: "POST",
      headerNote: "Refresh Token",
      body: { refresh: getJwtRefresh() },
    });
    if (res.ok && res.data.access) {
      setJwtTokens(res.data.access, undefined);
    }
  });

  $("jwt-verify-btn").addEventListener("click", async () => {
    await apiRequest("/api/jwt/token/verify/", {
      method: "POST",
      headerNote: "Verify Access Token",
      body: { token: getJwtAccess() },
    });
  });

  $("jwt-clear-btn").addEventListener("click", () => {
    setJwtTokens("", "");
    $("jwt-items").innerHTML = `<p class="muted">JWT tokens cleared from browser storage.</p>`;
  });

  $("jwt-load-btn").addEventListener("click", loadJwtItems);
  $("jwt-add-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const res = await apiRequest("/api/jwt/items/", {
      method: "POST",
      headers: { Authorization: `Bearer ${getJwtAccess()}` },
      headerNote: "Authorization: Bearer ...",
      body: { title: $("jwt-title").value.trim(), description: $("jwt-desc").value.trim() },
    });
    if (res.ok) {
      $("jwt-title").value = "";
      $("jwt-desc").value = "";
      loadJwtItems();
    }
  });

  // ---- 6. Overview ----
  async function loadOverview() {
    const res = await apiRequest("/api/overview/", { headerNote: "Read-only SQLite overview" });
    if (!res.ok) return;
    const labels = {
      global_basic: "Global Basic",
      view_specific: "View-Specific",
      token: "Token",
      session: "Session",
      jwt: "JWT",
    };
    const counts = res.data.counts || {};
    $("overview-stats").innerHTML =
      `<div class="stat-card"><div class="stat-num">${res.data.total}</div><div class="stat-label">Total Items</div></div>` +
      Object.entries(labels)
        .map(
          ([key, label]) =>
            `<div class="stat-card"><div class="stat-num">${counts[key] || 0}</div><div class="stat-label">${label}</div></div>`
        )
        .join("");
    renderItems("overview-items", res.data.items, null);
  }

  $("overview-refresh-btn").addEventListener("click", loadOverview);

  // ---- Init ----
  setDrfToken(getDrfToken());
  setJwtTokens(getJwtAccess(), getJwtRefresh());
  checkSession();
})();
