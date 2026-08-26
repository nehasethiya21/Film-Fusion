/* ═══════════════════════════════════════════════════════════════
   Film Fusion — scripts.js
   Carousels · Scroll animations · Navbar · Scroll-to-top
   ═══════════════════════════════════════════════════════════════ */

(function () {
  'use strict';

  /* ── 1. NAVBAR: opaque on scroll ─────────────────────────────── */
  function initNavbar() {
    const nav = document.querySelector('.ff-nav');
    if (!nav) return;
    const threshold = 60;
    const update = () => nav.classList.toggle('nav-opaque', window.scrollY > threshold);
    window.addEventListener('scroll', update, { passive: true });
    update();
  }

  /* ── 2. SCROLL-TO-TOP ────────────────────────────────────────── */
  function initScrollTop() {
    const btn = document.getElementById('scroll-top-btn');
    if (!btn) return;
    window.addEventListener('scroll', () => {
      btn.classList.toggle('visible', window.scrollY > 400);
    }, { passive: true });
    btn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  }

  /* ── 3. HORIZONTAL CAROUSELS ─────────────────────────────────── */
  function initCarousels() {
    document.querySelectorAll('.ff-carousel-wrap').forEach(wrap => {
      const row  = wrap.querySelector('.ff-row');
      const prev = wrap.querySelector('.ff-carousel-arrow.arrow-left');
      const next = wrap.querySelector('.ff-carousel-arrow.arrow-right');
      if (!row) return;

      const step = () => Math.min(520, row.clientWidth * 0.7);

      if (prev) prev.addEventListener('click', () => row.scrollBy({ left: -step(), behavior: 'smooth' }));
      if (next) next.addEventListener('click', () => row.scrollBy({ left:  step(), behavior: 'smooth' }));
    });
  }

  /* ── 4. REVEAL ANIMATIONS (IntersectionObserver) ─────────────── */
  function initReveal() {
    const els = document.querySelectorAll('.reveal');
    if (!els.length || !('IntersectionObserver' in window)) {
      // Fallback: show immediately
      els.forEach(el => el.classList.add('visible'));
      return;
    }
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            entry.target.classList.add('visible');
            io.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: '0px 0px -40px 0px' }
    );
    els.forEach(el => io.observe(el));
  }

  /* ── 5. SEARCH SUGGESTIONS ───────────────────────────────────── */
  function initSearchSuggestions() {
    const input = document.getElementById('search-input');
    document.querySelectorAll('.suggestion-pill').forEach(pill => {
      pill.addEventListener('click', () => {
        if (!input) return;
        input.value = pill.dataset.query || pill.textContent.trim();
        // Auto-submit if inside a form
        const form = input.closest('form');
        if (form) form.submit();
      });
    });
  }

  /* ── 6. MASHUP: loading state on submit ──────────────────────── */
  function initMashup() {
    const form = document.getElementById('mashup-form');
    if (!form) return;
    form.addEventListener('submit', () => {
      const btn = form.querySelector('.ff-btn[type="submit"]');
      if (btn) {
        btn.textContent = 'Fusing…';
        btn.disabled = true;
      }
    });
  }

  /* ── 7. ACTIVE NAV LINK ──────────────────────────────────────── */
  function initActiveNav() {
    const path = window.location.pathname;
    document.querySelectorAll('.ff-nav .links a').forEach(a => {
      const href = a.getAttribute('href');
      if (href && path === href) a.classList.add('active');
    });
  }

  /* ── 8. PAGE FADE-IN ─────────────────────────────────────────── */
  function initPageFade() {
    document.body.style.opacity = '0';
    document.body.style.transition = 'opacity 0.35s ease';
    requestAnimationFrame(() => {
      requestAnimationFrame(() => { document.body.style.opacity = '1'; });
    });
  }

  /* ── INIT ────────────────────────────────────────────────────── */
  document.addEventListener('DOMContentLoaded', () => {
    initPageFade();
    initNavbar();
    initScrollTop();
    initCarousels();
    initReveal();
    initSearchSuggestions();
    initMashup();
    initActiveNav();
  });

})();