/* AntiTox Code Static Docs Controller — Theme, Mobile Drawer, TOC Scrollspy, Copy & Instant Search */
(() => {
  const root = document.documentElement;
  const base = root.dataset.docsBase || '.';
  const themeColorMeta = document.querySelector('meta[name="theme-color"]');
  const themeBtn = document.getElementById('docsThemeBtn');
  const iconSun = document.getElementById('docsIconSun');
  const iconMoon = document.getElementById('docsIconMoon');

  function syncTheme() {
    const isLight = root.getAttribute('data-theme') !== 'dark';
    if (iconSun && iconMoon) {
      iconSun.style.display = isLight ? 'none' : 'block';
      iconMoon.style.display = isLight ? 'block' : 'none';
    }
    if (themeColorMeta) {
      themeColorMeta.setAttribute('content', isLight ? '#FEF1CF' : '#061238');
    }
  }
  syncTheme();

  themeBtn?.addEventListener('click', () => {
    const next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try { localStorage.setItem('intelli-theme', next); } catch (_) {}
    syncTheme();
  });

  /* Mobile sidebar drawer */
  const sidebar = document.getElementById('docsSidebar');
  const backdrop = document.getElementById('docsBackdrop');
  const menuBtn = document.getElementById('docsMenuBtn');
  const closeBtn = document.getElementById('docsSidebarClose');

  function setDrawer(open) {
    if (!sidebar || !backdrop) return;
    sidebar.classList.toggle('open', open);
    backdrop.classList.toggle('open', open);
    menuBtn?.setAttribute('aria-expanded', String(open));
    document.body.style.overflow = open ? 'hidden' : '';
  }

  menuBtn?.addEventListener('click', () => setDrawer(!sidebar?.classList.contains('open')));
  closeBtn?.addEventListener('click', () => setDrawer(false));
  backdrop?.addEventListener('click', () => setDrawer(false));
  sidebar?.querySelectorAll('a').forEach((a) => a.addEventListener('click', () => setDrawer(false)));

  /* Copy buttons for fenced code blocks */
  document.querySelectorAll('.docs-copy-code').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const code = btn.closest('.docs-code-block')?.querySelector('code');
      if (!code) return;
      try {
        await navigator.clipboard.writeText(code.textContent || '');
        const old = btn.textContent;
        btn.textContent = 'Copied';
        setTimeout(() => { btn.textContent = old; }, 1600);
      } catch (_) {}
    });
  });

  /* Desktop TOC scrollspy */
  const tocLinks = Array.from(document.querySelectorAll('#docsTocList a'));
  if (tocLinks.length && 'IntersectionObserver' in window) {
    const byId = new Map(tocLinks.map((a) => [decodeURIComponent(a.hash.slice(1)), a]));
    const headings = Array.from(byId.keys()).map((id) => document.getElementById(id)).filter(Boolean);
    const observer = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          tocLinks.forEach((a) => a.classList.remove('active'));
          byId.get(entry.target.id)?.classList.add('active');
        }
      }
    }, { rootMargin: '-84px 0px -70% 0px', threshold: 0 });
    headings.forEach((h) => observer.observe(h));
  }

  /* Instant client-side Search Modal */
  const modal = document.getElementById('docsSearchModal');
  const input = document.getElementById('docsSearchInput');
  const resultsEl = document.getElementById('docsSearchResults');
  const triggers = document.querySelectorAll('[data-open-docs-search]');
  const closeSearchBtn = document.getElementById('docsSearchClose');

  let searchIndex = null;
  let activeIdx = 0;

  async function ensureIndex() {
    if (searchIndex) return searchIndex;
    try {
      const res = await fetch(`${base}/search-index.json`);
      if (res.ok) searchIndex = await res.json();
    } catch (_) {}
    return searchIndex || [];
  }

  function makeSnippet(text, query) {
    const low = text.toLowerCase();
    const pos = query ? low.indexOf(query) : 0;
    const start = Math.max(0, pos - 48);
    const slice = text.slice(start, start + 140).trim();
    return (start > 0 ? '…' : '') + slice + (start + 140 < text.length ? '…' : '');
  }

  function renderResults(items, q) {
    if (!resultsEl) return;
    resultsEl.replaceChildren();
    if (!items.length) {
      const empty = document.createElement('div');
      empty.className = 'docs-search-empty';
      empty.textContent = q ? `No guides matched “${q}”.` : 'Type to search all AntiTox Code docs…';
      resultsEl.appendChild(empty);
      return;
    }
    activeIdx = 0;
    items.slice(0, 12).forEach((entry, i) => {
      const a = document.createElement('a');
      a.className = `docs-search-result${i === 0 ? ' active' : ''}`;
      a.href = entry.slug ? `${base}/${entry.slug}/` : `${base}/`;

      const top = document.createElement('div');
      top.className = 'docs-search-result-top';
      const title = document.createElement('strong');
      title.textContent = entry.title;
      const sec = document.createElement('span');
      sec.className = 'docs-search-result-sec';
      sec.textContent = entry.section;
      top.append(title, sec);

      const p = document.createElement('p');
      p.textContent = q ? makeSnippet(`${entry.description} ${entry.headings.join(' · ')} ${entry.excerpt}`, q) : entry.description;

      a.append(top, p);
      resultsEl.appendChild(a);
    });
  }

  async function runSearch(raw) {
    const q = (raw || '').trim().toLowerCase();
    const idx = await ensureIndex();
    if (!q) {
      renderResults(idx.slice(0, 8), '');
      return;
    }
    const tokens = q.split(/\s+/).filter(Boolean);
    const scored = [];
    for (const entry of idx) {
      const titleL = entry.title.toLowerCase();
      const descL = entry.description.toLowerCase();
      const headL = entry.headings.join(' ').toLowerCase();
      const bodyL = entry.excerpt.toLowerCase();
      const hay = `${titleL} ${descL} ${headL} ${bodyL}`;
      if (!tokens.every((t) => hay.includes(t))) continue;
      let score = 0;
      for (const t of tokens) {
        if (titleL.includes(t)) score += 12;
        if (headL.includes(t)) score += 5;
        if (descL.includes(t)) score += 4;
        if (bodyL.includes(t)) score += 1;
      }
      scored.push({ entry, score });
    }
    scored.sort((a, b) => b.score - a.score);
    renderResults(scored.map((s) => s.entry), tokens[0] || q);
  }

  function openSearch(prefill = '') {
    if (!modal || !input) return;
    modal.hidden = false;
    document.body.style.overflow = 'hidden';
    if (prefill) input.value = prefill;
    input.focus();
    runSearch(input.value);
  }

  function closeSearch() {
    if (!modal) return;
    modal.hidden = true;
    document.body.style.overflow = '';
  }

  triggers.forEach((btn) => btn.addEventListener('click', () => openSearch()));
  closeSearchBtn?.addEventListener('click', closeSearch);
  modal?.addEventListener('click', (e) => {
    if (e.target === modal) closeSearch();
  });

  input?.addEventListener('input', () => runSearch(input.value));
  input?.addEventListener('keydown', (e) => {
    const links = Array.from(resultsEl?.querySelectorAll('.docs-search-result') || []);
    if (!links.length) return;
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      activeIdx = (activeIdx + 1) % links.length;
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      activeIdx = (activeIdx - 1 + links.length) % links.length;
    } else if (e.key === 'Enter') {
      e.preventDefault();
      links[activeIdx]?.click();
      return;
    } else {
      return;
    }
    links.forEach((el, i) => el.classList.toggle('active', i === activeIdx));
    links[activeIdx]?.scrollIntoView({ block: 'nearest' });
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      if (modal && !modal.hidden) closeSearch();
      if (sidebar?.classList.contains('open')) setDrawer(false);
      return;
    }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      openSearch();
    } else if (e.key === '/' && document.activeElement?.tagName !== 'INPUT' && document.activeElement?.tagName !== 'TEXTAREA') {
      e.preventDefault();
      openSearch();
    }
  });

  /* Support JSON-LD SearchAction ?q=... */
  const qParam = new URLSearchParams(window.location.search).get('q');
  if (qParam) {
    openSearch(qParam);
  }
})();
