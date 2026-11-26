/* Home page: the rice plant grows as you scroll and travels between sections.
   Stops: #anchorA (hero) -> #anchorB (featured varieties panel) -> #anchorC (why section)
   -> #anchorD (contact panel). The layout of each stop comes from CSS, so the same script
   serves desktop (sticky stops) and the stacked tablet/phone layout. */
(function () {
  var $ = function (s) { return document.querySelector(s); };
  var $$ = function (s) { return Array.prototype.slice.call(document.querySelectorAll(s)); };

  var T = $('#traveler');
  if (!T) return;
  var A = $('#anchorA'), B = $('#anchorB'), C = $('#anchorC'), D = $('#anchorD');
  var panel = $('#panelB'), markB = $('#markB'), colC = $('#colC');
  var plant = T.querySelector('.traveler__plant');
  var frames = $$('#traveler .fr');
  var stagesEl = T.querySelector('.stages'), stages = $$('#traveler .stages li');
  var tag = T.querySelector('.vtag'), tagName = $('#vtName'), tagMeta = $('#vtMeta'), count = $('#vcount');
  var rows = $$('#vlist .vrow'), points = $$('.wpt');
  var bar = $('.mab');
  var stackedMQ = window.matchMedia('(max-width: 1023px)');
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var N = frames.length;

  var cl = function (x) { return x < 0 ? 0 : x > 1 ? 1 : x; };
  var ease = function (t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
  var ss = function (a, b, x) { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); };
  var px = function (el, prop) { return parseFloat(getComputedStyle(el)[prop]) || 0; };
  var docTop = function (el) { return el.getBoundingClientRect().top + window.scrollY; };

  /* Load frames 2..N after the page has loaded, so the first paint stays light. */
  function loadFrames() {
    frames.forEach(function (img) { if (img.dataset.src) { img.src = img.dataset.src; img.removeAttribute('data-src'); } });
  }
  if (document.readyState === 'complete') setTimeout(loadFrames, 200);
  else window.addEventListener('load', function () { setTimeout(loadFrames, 200); });

  /* ---- geometry ---- */
  function barH() { return bar && getComputedStyle(bar).display !== 'none' ? bar.offsetHeight : 0; }
  function panelTop() { return px(panel, 'top'); }
  function landB() { return panelTop() + (B.getBoundingClientRect().top - panel.getBoundingClientRect().top); }
  function cSticky() { return getComputedStyle(C).position === 'sticky'; }
  function landC(vh) { return cSticky() ? px(C, 'top') : Math.round(vh * .16); }
  function landD(vh) { return vh - D.offsetHeight - (stackedMQ.matches ? barH() + 70 : 30); }
  /* the element whose box limits the sticky panel (skips display:contents wrappers) */
  function pinBox() { var p = panel.parentElement; while (p && getComputedStyle(p).display === 'contents') p = p.parentElement; return p; }

  /* growth keypoints: [scrollY, growth 0..1] */
  var G = [[0, 0]];
  function measure() {
    var vh = window.innerHeight, box = pinBox();
    var b1 = docTop(markB) - panelTop();
    var b2 = docTop(box) + box.offsetHeight - panel.offsetHeight - panelTop();
    var c1 = docTop(cSticky() ? colC : C) - landC(vh);
    var c2 = cSticky() ? docTop(colC) + colC.offsetHeight - C.offsetHeight - landC(vh) : c1 + 380;
    var d = docTop(D) - landD(vh);
    G = [[0, 0], [b1, .36], [Math.max(b1 + 1, b2), .55], [c1, .62], [Math.max(c1 + 1, c2), .9], [Math.max(c2 + 1, d), 1]];
  }
  function growthAt(y) {
    if (y <= G[0][0]) return G[0][1];
    for (var i = 1; i < G.length; i++) {
      if (y <= G[i][0]) { var a = G[i - 1], b = G[i]; return a[1] + (b[1] - a[1]) * cl((y - a[0]) / Math.max(1, b[0] - a[0])); }
    }
    return 1;
  }

  /* ---- drawing ---- */
  function grow(g) {
    var f = g * (N - 1), i = Math.min(N - 2, Math.floor(f)), t = f - i;
    var up = ss(0, .55, t), down = 1 - ss(.55, 1, t);
    for (var k = 0; k < N; k++) {
      var o = 0, s = 1;
      if (k === i) o = down; else if (k === i + 1) { o = up; s = .975 + .025 * up; }
      frames[k].style.opacity = o.toFixed(3);
      frames[k].style.transform = s === 1 ? 'none' : 'scale(' + s.toFixed(4) + ')';
    }
    var z = 1 + .45 * (1 - ss(0, .5, g));
    plant.style.transform = 'scale(' + z.toFixed(4) + ')';
    var st = f < 2.5 ? 0 : f < 6.5 ? 1 : f < 10.5 ? 2 : f < 13.5 ? 3 : 4;
    stages.forEach(function (li, j) { li.classList.toggle('is-on', j === st); });
  }

  function lerp(a, b, t) {
    return { x: a.left + (b.left - a.left) * t, y: a.top + (b.top - a.top) * t, w: a.width + (b.width - a.width) * t, h: a.height + (b.height - a.height) * t };
  }

  var activeRow = -1;
  function pickRow(vh, rP) {
    if (!rows.length) return;
    var target = stackedMQ.matches ? (rP.bottom + vh - barH()) / 2 : vh * .55;
    var best = 0, bd = 1e9;
    rows.forEach(function (r, i) { var b = r.getBoundingClientRect(), d = Math.abs(b.top + b.height / 2 - target); if (d < bd) { bd = d; best = i; } });
    if (best === activeRow) return;
    activeRow = best;
    rows.forEach(function (r, i) { r.classList.toggle('is-active', i === best); });
    var r = rows[best];
    tagName.textContent = r.dataset.name;
    tagMeta.textContent = r.dataset.meta;
    count.textContent = String(best + 1).padStart(2, '0') + ' / ' + String(rows.length).padStart(2, '0');
  }

  var gTarget = 0, gCur = -1, req = 0;
  function frame() {
    var vh = window.innerHeight;
    var rA = A.getBoundingClientRect(), rB = B.getBoundingClientRect(), rC = C.getBoundingClientRect(), rD = D.getBoundingClientRect();
    var rP = panel.getBoundingClientRect();
    var lb = landB(), tB = cl((vh * .62 - rB.top) / (vh * .62 - lb));
    var lc = landC(vh), sC = vh + 250, tC = cl((sC - rC.top) / (sC - lc));
    var ld = landD(vh), sD = vh - 40, tD = cl((sD - rD.top) / (sD - ld));
    var r, op = 1, seg;
    if (tD > 0) { seg = 3; r = lerp(rD, rD, 0); op = ease(tD); }
    else if (tC > 0) { seg = 2; r = lerp(rB, rC, ease(tC)); }
    else if (tB > 0) { seg = 1; r = lerp(rA, rB, ease(tB)); }
    else { seg = 0; r = lerp(rA, rA, 0); }

    T.style.transform = 'translate(' + r.x.toFixed(1) + 'px,' + r.y.toFixed(1) + 'px)';
    T.style.width = r.w.toFixed(1) + 'px';
    T.style.height = r.h.toFixed(1) + 'px';
    T.style.opacity = op;
    T.style.visibility = 'visible';

    var moving = Math.sin(Math.PI * (seg === 1 ? tB : seg === 2 ? tC : 0));
    stagesEl.style.opacity = seg === 3 ? 0 : cl(1 - moving * 1.6);
    T.classList.toggle('is-dark', seg === 2 && tC > .5);
    tag.style.opacity = seg === 1 ? cl((tB - .8) * 5) : seg === 2 ? cl(1 - tC * 5) : 0;
    panel.classList.toggle('is-stuck', Math.abs(rP.top - panelTop()) < 1 && window.scrollY > 0);

    gTarget = growthAt(window.scrollY);
    pickRow(vh, rP);
    points.forEach(function (p) { p.classList.toggle('is-lit', p.getBoundingClientRect().top < vh * .78); });
  }
  function tick() {
    req = 0;
    frame();
    if (gCur < 0 || reduced) gCur = gTarget; else gCur += (gTarget - gCur) * .12;
    if (Math.abs(gTarget - gCur) < .0006) gCur = gTarget;
    grow(gCur);
    if (gCur !== gTarget) req = requestAnimationFrame(tick);
  }
  function schedule() { if (!req) req = requestAnimationFrame(tick); }
  function remeasure() { measure(); schedule(); }

  window.addEventListener('scroll', schedule, { passive: true });
  window.addEventListener('resize', remeasure);
  window.addEventListener('load', remeasure);
  stackedMQ.addEventListener('change', function () { gCur = -1; remeasure(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(remeasure);
  if ('ResizeObserver' in window) new ResizeObserver(remeasure).observe(document.body);

  measure();
  tick();
})();
