const form = document.querySelector('#analyze-form');
const input = document.querySelector('#username-input');
const aiToggle = document.querySelector('#ai-toggle');
const button = document.querySelector('#analyze-btn');
const loading = document.querySelector('#demo-loading');
const errorBox = document.querySelector('#demo-error');
const results = document.querySelector('#demo-results');

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const username = input.value.trim().replace(/^@/, '');
  if (!username) return;
  results.classList.remove('show'); errorBox.classList.remove('show'); loading.classList.add('show');
  button.disabled = true; button.querySelector('span').textContent = 'Analyzing';
  try {
    const response = await fetch(`/api/analyze/${encodeURIComponent(username)}?ai=${aiToggle.checked}`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'Analysis could not be completed.');
    renderResults(data);
  } catch (error) {
    errorBox.textContent = error.message || 'Could not reach the analysis server.';
    errorBox.classList.add('show');
  } finally {
    loading.classList.remove('show'); button.disabled = false; button.querySelector('span').textContent = 'Run analysis';
  }
});

function renderResults(data) {
  const repo = data.repository_score || {}; const readme = data.readme_score || {};
  const suggestions = data.ai_suggestions;
  const repos = data.top_repos.map(item => `<a class="repo" href="${escapeAttr(data.profile_url)}/${escapeAttr(item.name)}" target="_blank" rel="noopener"><strong>${escapeHtml(item.name)}</strong><span>${escapeHtml(item.language || 'Code')} · ★ ${item.stars}</span></a>`).join('') || '<p class="empty">No public repositories found.</p>';
  const aiBlock = suggestions ? `<div class="review"><div class="review-title"><span class="spark">✦</span><div><p>NVIDIA NEMOTRON</p><h3>Your highest-leverage next moves</h3></div></div><ol>${suggestions.map(item => `<li>${escapeHtml(item)}</li>`).join('')}</ol></div>` : '';
  results.innerHTML = `<div class="profile-head"><div><p class="eyebrow">ANALYSIS COMPLETE</p><h2>${escapeHtml(data.name || data.username)} <a href="${escapeAttr(data.profile_url)}" target="_blank" rel="noopener">↗</a></h2><p>@${escapeHtml(data.username)} · ${data.account_age_days.toLocaleString()} days building in public</p></div><div class="followers"><b>${data.followers.toLocaleString()}</b><span>followers</span></div></div>
  <div class="score-grid"><div class="score-card"><span>Repository health</span><strong>${repo.total ?? '—'}</strong><p>${escapeHtml(repo.label || 'Unavailable')}</p></div><div class="score-card"><span>README quality</span><strong>${readme.total ?? '—'}</strong><p>${escapeHtml(readme.label || 'No repository')}</p></div><div class="score-card"><span>Public repos</span><strong>${data.public_repos.toLocaleString()}</strong><p>${data.following.toLocaleString()} following</p></div></div>
  <div class="detail-grid"><div><p class="section-label">TOP REPOSITORIES</p><div class="repo-list">${repos}</div></div>${aiBlock || `<div class="review unavailable"><p class="section-label">NVIDIA NEMOTRON</p><h3>Review skipped</h3><p>Turn on the Nemotron review toggle to receive AI-powered next steps.</p></div>`}</div>`;
  results.classList.add('show'); results.scrollIntoView({ behavior: 'smooth', block: 'start' });
}
function escapeHtml(value) { const el = document.createElement('div'); el.textContent = value ?? ''; return el.innerHTML; }
function escapeAttr(value) { return String(value ?? '').replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;'); }
