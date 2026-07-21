// ============================================================
// GitHub Intel — product page behavior
// Talks to the real backend at /api — no mocked/fake data.
// ============================================================

const API_BASE = ""; // same-origin: FastAPI serves this frontend and the /api routes together

document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".nav-toggle");
  const menu = document.querySelector(".mobile-menu");
  if (toggle && menu) {
    toggle.addEventListener("click", () => {
      menu.classList.toggle("open");
      toggle.setAttribute("aria-expanded", menu.classList.contains("open"));
    });
  }

  const revealEls = document.querySelectorAll("[data-reveal]");
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => { if (e.isIntersecting) e.target.classList.add("in"); });
    }, { threshold: 0.12 });
    revealEls.forEach((el) => io.observe(el));
  }

  const btn = document.getElementById("analyze-btn");
  const input = document.getElementById("username-input");
  if (btn && input) {
    btn.addEventListener("click", runAnalysis);
    input.addEventListener("keydown", (e) => { if (e.key === "Enter") runAnalysis(); });
  }
});

async function runAnalysis() {
  const input = document.getElementById("username-input");
  const loading = document.getElementById("demo-loading");
  const errorBox = document.getElementById("demo-error");
  const results = document.getElementById("demo-results");
  const username = input.value.trim();

  results.classList.remove("show");
  errorBox.classList.remove("show");
  if (!username) {
    errorBox.textContent = "Enter a GitHub username first.";
    errorBox.classList.add("show");
    return;
  }

  loading.classList.add("show");
  try {
    const res = await fetch(`${API_BASE}/api/analyze/${encodeURIComponent(username)}`);
    const data = await res.json();
    loading.classList.remove("show");

    if (!res.ok) {
      errorBox.textContent = data.detail || "Something went wrong. Try again.";
      errorBox.classList.add("show");
      return;
    }

    renderResults(data);
  } catch (err) {
    loading.classList.remove("show");
    errorBox.textContent = "Could not reach the analysis server. Please try again.";
    errorBox.classList.add("show");
  }
}

function renderResults(data) {
  const results = document.getElementById("demo-results");
  const repoScore = data.repository_score;
  const readmeScore = data.readme_score;

  const topReposHtml = data.top_repos
    .map(
      (r) => `<div class="tag" style="margin:0 .3rem .3rem 0;">${escapeHtml(r.name)} · ★ ${r.stars}</div>`
    )
    .join("");

  results.innerHTML = `
    <h3 style="font-size:1.2rem; margin-bottom:1rem;">
      <a href="${data.profile_url}" target="_blank" rel="noopener" style="color:var(--cyan);">
        ${escapeHtml(data.name || data.username)}
      </a>
      <span style="color:var(--muted); font-weight:400; font-size:.85rem;"> @${escapeHtml(data.username)}</span>
    </h3>
    <div class="score-ring-row">
      <div class="score-card">
        <div class="n">${repoScore.total}</div>
        <div class="l">Repository Score</div>
        <div class="lbl">${escapeHtml(repoScore.label)}</div>
      </div>
      <div class="score-card">
        <div class="n">${readmeScore ? readmeScore.total : "—"}</div>
        <div class="l">README Score</div>
        <div class="lbl">${readmeScore ? escapeHtml(readmeScore.label) : "No repos"}</div>
      </div>
      <div class="score-card">
        <div class="n">${data.followers}</div>
        <div class="l">Followers</div>
        <div class="lbl">${data.public_repos} public repos</div>
      </div>
    </div>
    <div style="margin-bottom:1rem;"><strong style="font-size:.82rem; color:var(--text-2);">Top repositories:</strong><br>${topReposHtml || '<span style="color:var(--muted); font-size:.85rem;">No public repositories.</span>'}</div>
    ${
      data.ai_suggestions
        ? `<div><strong style="font-size:.82rem; color:var(--cyan);">AI Suggestions:</strong><ul style="margin-top:.5rem; padding-left:1.1rem; color:var(--text-2); font-size:.85rem;">${data.ai_suggestions.map((s) => `<li>${escapeHtml(s)}</li>`).join("")}</ul></div>`
        : `<div style="font-size:.82rem; color:var(--muted);">AI Suggestions are a Pro/Enterprise feature. <a href="#pricing" class="link-cta">Upgrade →</a></div>`
    }
  `;
  results.classList.add("show");
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str ?? "";
  return div.innerHTML;
}

async function startCheckout(plan) {
  const token = localStorage.getItem("gi_access_token");
  if (!token) {
    alert("Sign in first to upgrade. (Account/login UI ships in the next pass — see PHASE.md.)");
    return;
  }
  try {
    const res = await fetch(`${API_BASE}/billing/checkout`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ plan }),
    });
    const data = await res.json();
    if (res.ok && data.checkout_url) {
      window.location.href = data.checkout_url;
    } else {
      alert(data.detail || "Could not start checkout.");
    }
  } catch (err) {
    alert("Could not reach the billing server.");
  }
}
