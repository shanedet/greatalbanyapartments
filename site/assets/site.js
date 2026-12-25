/* Great Albany Apartments — behaviors */
(function () {
  'use strict';
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- mobile nav (origin-aware menu) ---------- */
  var navToggle = document.querySelector('.nav-toggle');
  var nav = document.querySelector('.nav');
  if (navToggle && nav) {
    navToggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      navToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  /* ---------- magnetic buttons ---------- */
  if (!reduceMotion && window.matchMedia('(hover: hover)').matches) {
    document.querySelectorAll('[data-magnetic]').forEach(function (btn) {
      btn.addEventListener('mousemove', function (e) {
        var r = btn.getBoundingClientRect();
        var x = (e.clientX - r.left) / r.width - 0.5;
        var y = (e.clientY - r.top) / r.height - 0.5;
        btn.style.transform = 'translate(' + (x * 5).toFixed(1) + 'px,' + (y * 4).toFixed(1) + 'px)';
      });
      btn.addEventListener('mouseleave', function () { btn.style.transform = ''; });
    });
  }

  /* ---------- pill glide (tabs + segmented controls) ---------- */
  function initPillbar(bar) {
    var pill = bar.querySelector('.pill');
    if (!pill) return;
    function move(target) {
      pill.style.left = target.offsetLeft + 'px';
      pill.style.width = target.offsetWidth + 'px';
    }
    var buttons = bar.querySelectorAll('button');
    buttons.forEach(function (b) {
      b.addEventListener('click', function () {
        buttons.forEach(function (o) { o.setAttribute('aria-pressed', 'false'); });
        b.setAttribute('aria-pressed', 'true');
        move(b);
        bar.dispatchEvent(new CustomEvent('pillchange', { bubbles: true, detail: b }));
      });
    });
    var active = bar.querySelector('button[aria-pressed="true"]') || buttons[0];
    if (active) {
      active.setAttribute('aria-pressed', 'true');
      /* place pill instantly on load, no glide */
      var t = reduceMotion ? 0 : pill.style.transition;
      if (reduceMotion) pill.style.transition = 'none';
      move(active);
      if (reduceMotion) pill.style.transition = t;
    }
    window.addEventListener('resize', function () {
      var cur = bar.querySelector('button[aria-pressed="true"]');
      if (cur) { var tt = pill.style.transition; pill.style.transition = 'none'; move(cur); pill.style.transition = tt; }
    });
  }
  document.querySelectorAll('.pillbar').forEach(initPillbar);

  /* ---------- listings filter ---------- */
  var listingsGrid = document.getElementById('listings-grid');
  if (listingsGrid) {
    var cards = Array.prototype.slice.call(listingsGrid.querySelectorAll('.card'));
    var regionBar = document.querySelector('[data-role="region-bar"]');
    var bedsBar = document.querySelector('[data-role="beds-bar"]');
    var search = document.querySelector('.search input');
    var note = document.getElementById('results-note');
    var bedsLabel = { '0': 'Studio', '1': '1', '2': '2', '3': '3+' };

    function bedsMatch(card, sel) {
      if (sel === 'any') return true;
      var n = parseInt(sel, 10);
      var min = parseInt(card.getAttribute('data-beds-min'), 10);
      var max = parseInt(card.getAttribute('data-beds-max'), 10);
      if (n === 0) return min === 0;
      if (n >= 3) return max >= 3;
      return min <= n && max >= n;
    }
    function apply() {
      var region = regionBar ? regionBar.querySelector('button[aria-pressed="true"]').getAttribute('data-value') : 'all';
      var beds = bedsBar ? bedsBar.querySelector('button[aria-pressed="true"]').getAttribute('data-value') : 'any';
      var q = search ? search.value.trim().toLowerCase() : '';
      var shown = 0;
      cards.forEach(function (c) {
        var ok = (region === 'all' || c.getAttribute('data-region') === region) &&
                 bedsMatch(c, beds) &&
                 (!q || c.getAttribute('data-search').indexOf(q) !== -1);
        if (ok) {
          c.removeAttribute('hidden');
          if (!reduceMotion) { c.classList.remove('fade-in'); void c.offsetWidth; c.classList.add('fade-in'); }
          shown++;
        } else {
          c.setAttribute('hidden', '');
        }
      });
      if (note) note.textContent = shown === cards.length
        ? 'Showing all ' + shown + ' properties.'
        : 'Showing ' + shown + ' of ' + cards.length + ' properties.';
    }
    [regionBar, bedsBar].forEach(function (bar) {
      if (bar) bar.addEventListener('pillchange', apply);
    });
    if (search) search.addEventListener('input', apply);
    apply();
  }

  /* ---------- contact form: button-to-progress ---------- */
  var form = document.getElementById('inquiry-form');
  if (form) {
    form.addEventListener('submit', function (e) {
      var btn = form.querySelector('.btn-progress');
      var status = form.querySelector('.form-status');
      var onNetlify = window.location.protocol !== 'file:' && !/localhost|127\.0\.0\.1/.test(window.location.host);
      if (onNetlify) return; /* let Netlify handle it natively; its own redirect shows success */
      e.preventDefault();
      if (btn) {
        var fill = btn.querySelector('.fill');
        var label = btn.querySelector('.label');
        var old = label.textContent;
        btn.setAttribute('disabled', '');
        if (fill) { void fill.offsetWidth; fill.style.transform = 'scaleX(1)'; }
        if (label) label.textContent = 'Sending…';
        setTimeout(function () {
          if (status) {
            status.textContent = 'Thanks — your message is ready to send. Once the site is live on hosting, this form will deliver straight to the inbox. (Preview mode.)';
            status.classList.add('show');
          }
          if (fill) fill.style.transform = 'scaleX(0)';
          if (label) label.textContent = old;
          btn.removeAttribute('disabled');
          form.reset();
        }, reduceMotion ? 200 : 1100);
      }
    });
  }

  /* ---------- footer year ---------- */
  var yr = document.getElementById('year');
  if (yr) yr.textContent = new Date().getFullYear();

  /* ---------- region deep-links (footer: /page.html#region:slug) ---------- */
  function applyRegionHash() {
    var m = /^#region:(.+)$/.exec(window.location.hash);
    if (!m) return;
    var bar = document.querySelector('[data-role="region-bar"]');
    if (!bar) return;
    var target = bar.querySelector('button[data-value="' + m[1] + '"]');
    if (target && target.getAttribute('aria-pressed') !== 'true') target.click();
  }
  applyRegionHash();
  window.addEventListener('hashchange', applyRegionHash);
})();
