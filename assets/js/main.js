/*
  main.js
  - Minimal JS only: HTML includes + featured project rendering.
  - Note: HTML includes require serving over HTTP (not file://).
*/

async function includePartials() {
  const nodes = document.querySelectorAll('[data-include]');
  await Promise.all(Array.from(nodes).map(async (el) => {
    const path = el.getAttribute('data-include');
    if (!path) return;
    try {
      const res = await fetch(path, { cache: 'no-cache' });
      if (!res.ok) throw new Error(`Failed to load ${path}: ${res.status}`);
      el.outerHTML = await res.text();
    } catch (err) {
      console.warn(err);
      el.innerHTML = `<div class="mx-auto max-w-5xl px-4 sm:px-6 lg:px-8 py-6 text-sm text-zinc-400">Component failed to load: <code>${path}</code></div>`;
    }
  }));
}

async function renderFeaturedProjects() {
  const grid = document.getElementById('featured-projects-grid');
  if (!grid) return;

  try {
    const res = await fetch('data/featured-projects.json', { cache: 'no-cache' });
    if (!res.ok) throw new Error(`Failed to load projects JSON: ${res.status}`);
    const items = await res.json();

    grid.innerHTML = items.slice(0, 3).map((p) => {
      const stack = Array.isArray(p.stack) ? p.stack.join(' • ') : '';
      const safeTitle = p.title ?? 'Untitled';
      const safeSummary = p.summary ?? '';
      const safeUrl = p.url ?? '#';

      return `
        <article class="card" aria-label="Project: ${safeTitle}">
          <h3 class="text-base font-semibold">${safeTitle}</h3>
          <p class="mt-2 text-sm text-zinc-300">${safeSummary}</p>
          <p class="mt-4 text-xs text-zinc-400">Stack: ${stack}</p>
          <div class="mt-6">
            <a class="btn btn-secondary" href="${safeUrl}" target="_blank" rel="noreferrer">External Link</a>
          </div>
        </article>
      `;
    }).join('');
  } catch (err) {
    console.warn(err);
    grid.innerHTML = '<p class="text-sm text-zinc-400">Failed to load featured projects.</p>';
  }
}

function setFooterYear() {
  const y = document.getElementById('year');
  if (y) y.textContent = String(new Date().getFullYear());
}

function applyTheme(mode) {
  const root = document.documentElement;
  if (mode === 'dark') root.classList.add('dark');
  else root.classList.remove('dark');

  const btn = document.getElementById('theme-toggle');
  if (btn) {
    const isDark = root.classList.contains('dark');
    btn.setAttribute('aria-label', isDark ? 'Switch to light mode' : 'Switch to dark mode');
  }
}

function initTheme() {
  // localStorage override wins; otherwise use OS preference.
  const saved = localStorage.getItem('theme');
  if (saved === 'dark' || saved === 'light') {
    applyTheme(saved);
    return;
  }
  const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
  applyTheme(prefersDark ? 'dark' : 'light');
}

function initThemeToggle() {
  const btn = document.getElementById('theme-toggle');
  if (!btn) return;

  btn.addEventListener('click', () => {
    const isDark = document.documentElement.classList.contains('dark');
    const next = isDark ? 'light' : 'dark';
    localStorage.setItem('theme', next);
    applyTheme(next);
  });
}

(async function init() {
  // Apply theme as early as possible.
  initTheme();

  // Load partials (navbar/footer/sections), then wire up handlers inside them.
  await includePartials();
  initThemeToggle();

  await renderFeaturedProjects();
  setFooterYear();
})();
