// The main page and the About page: two places instead of two cards.
// Main: a name on an old paper banner that unrolls from the tree; day turns to evening as you scroll.
// About: a bookshop; each thing in front of it opens when you tap it.
const Places = (() => {
  const q = (s, el = document) => el.querySelector(s), qq = (s, el = document) => [...el.querySelectorAll(s)];
  const intro = q('#intro'), about = q('#about'), banner = q('.banner'), sheet = q('.sheet'), roll = q('.roll'), title = q('.ink h1'), hint = q('.hint'), boards = qq('.boards a'), things = qq('.thing');
  const calm = Stage.calm, clamp = x => Math.min(1, Math.max(0, x)), ease = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };

  // Where things are, in pixels of the wide picture: left, top, width, height. "tall" is for the upright pictures.
  const BOARDS = { wide: [[1204, 420, 232, 72], [1366, 496, 218, 68], [1164, 578, 274, 68], [1366, 650, 206, 66]], tall: [[1151, 292, 274, 84], [1172, 390, 259, 80], [1120, 482, 333, 84], [1177, 576, 248, 82]] };
  const THINGS = {
    slate: { wide: [484, 576, 194, 242], tall: [1185, 660, 288, 354] }, book: { wide: [712, 508, 272, 170], tall: [1042, 514, 270, 158] },
    shelf: { wide: [986, 514, 262, 118], tall: [1292, 368, 254, 104] }, letter: { wide: [1248, 506, 122, 346], tall: [1495, 535, 103, 289] }
  };
  const box = r => { const [x, y] = Stage.toScreen(r[0], r[1]), k = Stage.eye.s; return { x, y, w: r[2] * k, h: r[3] * k }; };

  // ---------- the banner
  const DOWEL = .301, END = .959, RATIO = 1192 / 1500;
  let hangs = { x: 0, y: 0, w: 0 }, unrolled = calm.matches ? 1 : 0, opening = null, p = 0;
  function measure() { // where the banner hangs when nothing is moving
    const v = Stage.view('s1'), W = innerWidth, H = innerHeight, bar = q('.bar').getBoundingClientRect().bottom || 70; let w, x, y;
    if (Stage.upright) { // above her head if there is room, or else beside her and above the signpost
      const top = bar + (H / W > 1.9 ? 30 : 18), over = Math.min(W * 1.03, ((290 - v.y) * v.s - top - 6) / (RATIO * .70)), beside = Math.min((1541 - v.x) * v.s / .93, ((262 - v.y) * v.s - top) / (RATIO * .69));
      w = Math.max(over, beside); x = over >= beside ? (W - w) / 2 : Math.max(0, ((1541 - v.x) * v.s - w * .93) / 2); y = top - DOWEL * RATIO * w; }
    else { w = Math.min(880 * v.s, (H - bar - 90) / (RATIO * .72), (1172 - v.x) * v.s - W * .012); x = Math.max((630 - v.x) * v.s - w / 2, W * .012); y = Math.max((5 - v.y) * v.s, bar + 18 + .035 * w - DOWEL * RATIO * w); }
    hangs = { x, y, w, v }; banner.style.width = w + 'px'; banner.style.setProperty('--w', w + 'px');
  }
  function hang() {
    if (!hangs.v) return;
    const { x, y, w, v } = hangs, e = Stage.eye, live = Stage.current === 's1' || !Stage.current, k = live ? e.s / v.s : 1;
    const lift = ease(.95, 1.3, p), u = Math.min(unrolled, 1 - ease(.62, 1.02, p)), cut = DOWEL + .036 + u * (END - DOWEL - .036), h = w * RATIO;
    const X = live ? (x / v.s + v.x - e.x) * e.s : x, Y = (live ? (y / v.s + v.y - e.y) * e.s : y) - lift * (y + h) * 1.05;
    banner.hidden = lift >= 1; if (lift >= 1) return;
    banner.style.transform = `translate(${X.toFixed(2)}px,${Y.toFixed(2)}px) scale(${k.toFixed(4)})`;
    sheet.style.clipPath = u > .999 ? 'none' : `inset(0 0 ${((1 - cut) * 100).toFixed(2)}% 0)`;
    roll.style.transform = `translateY(${(cut * h - w * .094).toFixed(2)}px) scaleY(${(1 + (1 - u) * .5).toFixed(3)})`;
    const d = Math.round(Stage.evening * 20) / 20; if (banner.dataset.d !== String(d)) { banner.dataset.d = d; banner.style.filter = d ? `brightness(${1 - .1 * d}) saturate(${1 + .12 * d})` : ''; }
  }
  title.setAttribute('aria-label', title.textContent); let n = 0;
  title.innerHTML = title.textContent.split(' ').map(w => `<span class="w" aria-hidden="true">${[...w].map(c => `<i style="--i:${n++}">${c}</i>`).join('')}</span>`).join(' ');

  // The opening: close to the banner while it unrolls and the name is written, then the view moves back.
  function prepare() {
    Stage.layout(); measure(); if (calm.matches || scrollY > 10 || location.hash) { unrolled = 1; banner.classList.add('done'); return; }
    const { x, y, w, v } = hangs; opening = { t: 0 }; document.body.classList.add('opening');
    Stage.cam(1, Stage.upright ? .10 : .42, (x + w / 2) / v.s + v.x, (y + w * RATIO * .6) / v.s + v.y); Stage.layout();
  }
  let hurry = 1;
  function open() {
    if (!opening) return; banner.classList.add('write'); let last = performance.now();
    (function step(now) {
      if (!opening) return; opening.t += Math.min(50, now - last) / 1000 * hurry; last = now; const t = opening.t, back = x => 1 - Math.pow(1 - clamp(x), 3);
      unrolled = back((t - .25) / 1.5); const e = 1 - ease(2.3, 4.7, t); Stage.cam(e); if (t > 4) document.body.classList.remove('opening'); hang();
      if (t < 4.75) requestAnimationFrame(step); else finish();
    })(last);
  }
  function finish() { opening = null; unrolled = 1; Stage.cam(0); banner.classList.add('done'); document.body.classList.remove('opening'); Stage.layout(); }
  const rush = () => { if (opening) { hurry = 7; banner.classList.add('done'); } };
  for (const e of ['wheel', 'touchmove', 'keydown', 'pointerdown']) addEventListener(e, rush, { passive: true });

  // ---------- positions
  function place() {
    hang(); const tall = Stage.upright ? 'tall' : 'wide', at = Stage.current, still = !Stage.moving;
    const signs = at === 's1' && still && p < 1.1; intro.classList.toggle('here', signs);
    if (signs) boards.forEach((a, i) => { const b = box(BOARDS[tall][i]); Object.assign(a.style, { left: b.x + 'px', top: b.y + 'px', width: b.w + 'px', height: b.h + 'px' }); });
    const shop = at === 'sa' && still; about.classList.toggle('here', shop);
    if (shop) things.forEach(b => { const r = box(THINGS[b.dataset.open][tall]); Object.assign(b.style, { left: r.x + 'px', top: r.y + 'px', width: r.w + 'px', height: r.h + 'px' }); });
    const her = Stage.herBox(); document.documentElement.style.setProperty('--room', innerWidth > 900 && !Stage.upright ? Math.min(innerWidth, her.x + her.w * .1) + 'px' : '100vw');
  }
  function tick() { p = scrollY / innerHeight; Stage.dusk(ease(.06, .86, p)); hint.classList.toggle('gone', p > .12); place(); }
  const glow = (el, r) => { const on = () => { const b = r(); Stage.spot(b[0] + b[2] / 2, b[1] + b[3] / 2, Math.max(b[2], b[3]) * .8); }; el.addEventListener('pointerenter', on); el.addEventListener('focus', on); for (const e of ['pointerleave', 'blur']) el.addEventListener(e, () => Stage.spot()); };
  boards.forEach((a, i) => glow(a, () => BOARDS[Stage.upright ? 'tall' : 'wide'][i])); things.forEach(b => glow(b, () => THINGS[b.dataset.open][Stage.upright ? 'tall' : 'wide']));

  // ---------- going to the bookshop: slow enough to see the day end
  let trip = 0;
  function travel(to) {
    const from = scrollY, len = Math.abs(to - from), root = document.documentElement, ms = calm.matches ? 0 : from < innerHeight && len > innerHeight ? 3400 : Math.min(1400, 500 + len * .5), id = ++trip, t0 = performance.now();
    if (!ms) { root.style.scrollBehavior = 'auto'; scrollTo(0, to); root.style.scrollBehavior = ''; return; }
    (function step(now) { if (id !== trip) { root.style.scrollBehavior = ''; return; } root.style.scrollBehavior = 'auto'; const x = clamp((now - t0) / ms); scrollTo(0, from + (to - from) * (x < .5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2)); if (x < 1) requestAnimationFrame(step); else root.style.scrollBehavior = ''; })(t0);
  }
  for (const e of ['wheel', 'touchstart']) addEventListener(e, () => { trip++; }, { passive: true });
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href="#about"],a[href="#intro"]'); if (!a || e.metaKey || e.ctrlKey) return;
    e.preventDefault(); travel(a.hash === '#about' ? about.offsetTop : 0); try { history.replaceState(null, '', a.hash === '#about' ? '#about' : location.pathname + location.search); } catch { /* not allowed inside some frames */ }
  });

  // ---------- the things that open
  let shown = null;
  function show(b) {
    const d = q('#' + b.dataset.open), r = THINGS[b.dataset.open][Stage.upright ? 'tall' : 'wide'], s = box(r), room = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--room')) || innerWidth;
    d.style.setProperty('--x', s.x + s.w / 2 - (Stage.upright || innerWidth <= 900 ? innerWidth : room) / 2 + 'px'); d.style.setProperty('--y', s.y + s.h / 2 - innerHeight / 2 + 'px'); d.classList.remove('out');
    Stage.spot(); Stage.near(1, r[0] + r[2] / 2, r[1] + r[3] / 2); Stage.point(room / 2, innerHeight * .55); document.body.classList.add('looking'); d.showModal(); d.scrollTop = 0; shown = b;
  }
  function hide(d, then) {
    if (!d.open || d.classList.contains('out')) return; d.classList.add('out'); document.body.classList.remove('looking'); Stage.near(0);
    setTimeout(() => { d.classList.remove('out'); d.close(); if (then) then(); else if (shown) shown.focus({ preventScroll: true }); Stage.spot(); }, calm.matches ? 0 : 280);
  }
  things.forEach(b => b.addEventListener('click', () => show(b)));
  qq('dialog.opened').forEach(d => {
    d.addEventListener('cancel', e => { e.preventDefault(); hide(d); });
    d.addEventListener('click', e => { const a = e.target.closest('a[href^="#"]'); if (a) { e.preventDefault(); hide(d, () => q(a.hash).scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' })); } else if (e.target === d || e.target.closest('.shut')) hide(d); });
  });

  // ---------- leaves in the air: a few by day, more in the evening, and a gust when one place becomes the other
  const air = q('#air'), ctx = air.getContext('2d'), leaves = [], GREEN = ['#7fa44e', '#a5c26a', '#5f8a40'], GOLD = ['#c99b56', '#a06f3c', '#e0bd7f', '#b98247'];
  const shape = new Path2D('M-1 0C-.6-.5.2-.62 1 0 .2.62-.6.5-1 0Z'), rib = new Path2D('M-1.25 0Q0 .06.85 0'); let k = 1, going = false, was = false, last = 0;
  const size = () => { k = Math.min(devicePixelRatio || 1, 1.5); air.width = innerWidth * k; air.height = innerHeight * k; };
  const leaf = (gust, gold) => { const s = (6 + Math.random() * 9) * Math.min(1.25, innerWidth / 1100 + .35); return { x: gust ? -40 - Math.random() * innerWidth * .7 : Math.random() * innerWidth * 1.1 - innerWidth * .2, y: gust ? Math.random() * innerHeight * 1.1 - 60 : -30 - Math.random() * 60, s, vx: gust ? innerWidth * (.75 + Math.random() * .5) : 12 + Math.random() * 26, vy: gust ? 40 + Math.random() * 160 : 26 + Math.random() * 30, a: Math.random() * 6, va: (Math.random() - .5) * (gust ? 9 : 2.2), f: Math.random() * 6, vf: 1 + Math.random() * (gust ? 6 : 2), c: (gold ? GOLD : GREEN)[Math.floor(Math.random() * (gold ? 4 : 3))] }; };
  function blow(now) {
    const dt = Math.min(.05, (now - last) / 1000 || .016); last = now; const at = Stage.current, d = Stage.evening, m = Stage.moving && Stage.between('s1', 'sa');
    if (m && !was) for (let i = 0; i < Math.min(80, innerWidth / 16); i++) leaves.push(leaf(true, true)); was = m;
    const want = at === 's1' ? 3 + d * 13 : at === 'sa' ? 8 : 0; if (!document.body.classList.contains('looking') && leaves.length < want && Math.random() < dt * 2.4) leaves.push(leaf(false, at === 'sa' || Math.random() < d * 1.4));
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, air.width, air.height);
    for (let i = leaves.length; i--;) {
      const l = leaves[i]; l.f += l.vf * dt; l.a += l.va * dt; l.x += (l.vx + Math.sin(l.f) * 22) * dt; l.y += (l.vy + Math.cos(l.f * .8) * 14) * dt; if (l.y > innerHeight + 40 || l.x > innerWidth + 60) { leaves.splice(i, 1); continue; }
      const c = Math.cos(l.a) * l.s * k, s = Math.sin(l.a) * l.s * k, f = .25 + .75 * Math.abs(Math.cos(l.f)); ctx.setTransform(c, s, -s * f, c * f, l.x * k, l.y * k); ctx.fillStyle = l.c; ctx.fill(shape); ctx.strokeStyle = 'rgba(70,44,20,.35)'; ctx.lineWidth = .07; ctx.stroke(rib);
    }
    if (!document.hidden && (leaves.length || at === 's1' || at === 'sa' || Stage.moving)) requestAnimationFrame(blow); else { going = false; ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, air.width, air.height); }
  }
  const wind = () => { if (!going && !calm.matches && !document.hidden) { going = true; last = performance.now(); requestAnimationFrame(blow); } };
  size(); addEventListener('resize', () => { size(); measure(); place(); }); document.addEventListener('visibilitychange', wind);

  return { prepare, open, place, tick, wind, skip() { if (opening) finish(); else { unrolled = 1; banner.classList.add('done'); } measure(); place(); } };
})();
