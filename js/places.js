// The places you pass through. Each section is one place: a scene, a paper sign, and things that open when you tap them.
// Main page: her name on an old paper banner that unrolls from the tree; day turns to evening as you scroll.
// After that, one scroll takes you to the next place.
const Places = (() => {
  const q = (s, el = document) => el.querySelector(s), qq = (s, el = document) => [...el.querySelectorAll(s)];
  const places = qq('.place'), intro = q('#intro'), about = q('#about'), banner = q('.banner'), sheet = q('.sheet'), roll = q('.roll'), title = q('.ink h1'), hint = q('.hint'), next = q('.next'), boards = qq('.boards a'), things = qq('.thing');
  const calm = Stage.calm, clamp = x => Math.min(1, Math.max(0, x)), ease = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, form = () => Stage.upright ? 'tall' : 'wide';

  // Where things are, in pixels of the wide picture: left, top, width, height, and where the paper tag goes if not above.
  // "tall" is for the upright pictures.
  const BOARDS = { wide: [[1204, 420, 232, 72], [1366, 496, 218, 68], [1164, 578, 274, 68], [1366, 650, 206, 66]], tall: [[1151, 292, 274, 84], [1172, 390, 259, 80], [1120, 482, 333, 84], [1177, 576, 248, 82]] };
  const shelf = (x, y, dx, dy, w, h) => Object.fromEntries(['quiz', 'campus', 'genie', 'fft', 'lpg', 'hen', 'event', 'air', 'git'].map((k, i) => [k, [x + dx * (i % 3) - w / 2, y + dy * Math.floor(i / 3) - h, w, h, 'edge']]));
  const SHELF = { wide: shelf(1036, 418, 187, 183, 176, 166), tall: shelf(1086, 456, 182, 173, 170, 158) };
  // After the box: where its paper tag goes ("below", "edge" for the shelf, or "none" for the lanterns, which have their logo painted on; above if empty), then how far to move the tag right and down.
  const THINGS = {
    sa: { slate: { wide: [484, 576, 194, 242], tall: [1185, 660, 288, 354] }, book: { wide: [712, 508, 272, 170], tall: [1042, 514, 270, 158] }, shelf: { wide: [986, 514, 262, 118], tall: [1292, 368, 254, 104] }, letter: { wide: [1248, 506, 122, 346], tall: [1495, 535, 103, 289] } },
    s2: { 'gb-about': { wide: [1092, 604, 116, 92], tall: [1345, 605, 118, 110] }, 'gb-screens': { wide: [848, 534, 96, 158, 'below', -38], tall: [1065, 540, 100, 175] }, 'gb-results': { wide: [1003, 346, 444, 246], tall: [1020, 330, 440, 200] }, 'gb-how': { wide: [1026, 612, 58, 86, 'below'], tall: [1272, 630, 60, 92, 'below'] }, 'gb-fixed': { wide: [1270, 608, 76, 150, 'below'], tall: [1230, 722, 160, 40, 'below', 0, 8] } },
    s3: { 'tc-timing': { wide: [932, 556, 74, 130], tall: [1040, 558, 70, 132, 'below'] }, 'tc-results': { wide: [1014, 496, 204, 204], tall: [1115, 495, 205, 205, '', -20] }, 'tc-how': { wide: [1276, 500, 124, 122], tall: [1370, 500, 115, 120, '', 25] }, 'tc-about': { wide: [1282, 624, 112, 70, 'below'], tall: [1365, 622, 112, 72, 'below', 0, 46] } },
    s4: { 'tr-about': { wide: [765, 535, 440, 400, '', -140, 155], tall: [1030, 535, 430, 425, '', 110, 245] }, 'tr-results': { wide: [890, 120, 250, 300, 'below'], tall: [1010, 60, 235, 290, 'below'] }, 'tr-how': { wide: [1134, 286, 394, 232, 'below', -70], tall: [1194, 298, 352, 217, 'below', 0, 14] }, 'tr-screens': { wide: [1366, 500, 168, 66, 'below'], tall: [1410, 195, 160, 55, 'below', 60] } },
    s5: { 'dm-about': { wide: [890, 350, 330, 390], tall: [1107, 345, 345, 340] }, 'dm-screens': { wide: [1276, 440, 160, 130], tall: [1555, 445, 95, 125, 'below'] }, 'dm-how': { wide: [960, 680, 510, 100, 'below'], tall: [1130, 690, 430, 75, 'below'] } },
    s6: Object.fromEntries(Object.keys(SHELF.wide).map(k => [k, { wide: SHELF.wide[k], tall: SHELF.tall[k] }])),
    s7: { work: { wide: [860, 628, 115, 124], tall: [1129, 635, 117, 120] }, skills: { wide: [1162, 776, 268, 166], tall: [1064, 845, 320, 195] } },
    s8: { degree: { wide: [990, 540, 205, 360], tall: [1018, 540, 170, 330] }, film: { wide: [1235, 594, 165, 165], tall: [1285, 590, 157, 160] }, poster: { wide: [787, 672, 170, 140], tall: [1145, 735, 190, 140, 'below'] } },
    s9: { email: { wide: [765, 346, 140, 184, 'none'], tall: [1120, 117, 136, 188, 'none'] }, linkedin: { wide: [961, 262, 140, 184, 'none'], tall: [1384, 69, 139, 190, 'none'] }, github: { wide: [1158, 322, 140, 184, 'none'], tall: [1153, 402, 137, 184, 'none'] } }
  };
  // The signs. Wide: middle, width and right limit; if that leaves too little room, how far down the paper may reach.
  // Tall: how far down the paper and its links may reach.
  const SIGNS = {
    s2: { wide: [390, 660, 1000], tall: 230 }, s3: { wide: [400, 660, 980], tall: 390 }, s4: { wide: [400, 660, 960], tall: 130 }, s5: { wide: [380, 660, 940], tall: 250 }, s6: { wide: [430, 640, 940], tall: 185 },
    s7: { wide: [400, 660, 1000], tall: 480 }, s8: { wide: [400, 660, 1000], tall: 420 }, s9: { wide: [380, 680, 740, 340], tall: 65 }
  };
  const spotOf = b => { const s = b.closest('.place'), t = s && (THINGS[s.dataset.scene] || {})[b.dataset.at || b.dataset.open]; return t && t[form()]; };
  const box = r => { const [x, y] = Stage.toScreen(r[0], r[1]), k = Stage.eye.s; return { x, y, w: r[2] * k, h: r[3] * k }; };
  const put = (el, b) => Object.assign(el.style, { left: b.x + 'px', top: b.y + 'px', width: b.w + 'px', height: b.h + 'px' });
  const low = () => q('.bar').getBoundingClientRect().bottom || 70;

  // ---------- the banner on the main page
  const DOWEL = .301, END = .959, RATIO = 1192 / 1500;
  let hangs = { x: 0, y: 0, w: 0 }, unrolled = calm.matches ? 1 : 0, opening = null, p = 0;
  function measure() { // where the banner hangs when nothing is moving
    const v = Stage.view('s1'), W = innerWidth, H = innerHeight, bar = low(); let w, x, y;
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
    Stage.layout(); measure(); arrive(); if (calm.matches || scrollY > 10 || location.hash) { unrolled = 1; banner.classList.add('done'); return; }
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
  function sign(el, tall) { // the paper sign of a place hangs under the top bar
    const s = q('.sign', el); if (!s) return; const v = Stage.eye, at = SIGNS[el.dataset.scene], W = innerWidth, H = innerHeight, bar = low(), ties = q('.ties', s) ? 62 : 14, wide = px => (px - bar - 14) / (RATIO * .70); let w, x;
    if (tall) {
      w = Math.min(W * .99, 620, wide((at.tall - v.y) * v.s - ties), wide((286 - v.y) * v.s)); /* 286: the top of her scarf */ x = (W - w) / 2;
      if (W >= 700 && w < 440) { w = at.tall < 150 ? 330 : 380; x = W - w - 6; } else if (w < 262) { w = 262; x = (W - w) / 2; } // on an upright tablet it hangs above her
    } else {
      const [mid, full, right, down] = at.wide; w = Math.min(full * v.s, wide(H - ties - 26), (right - v.x) * v.s - 12); if (w < 330) w = Math.max(w, down ? wide((down - v.y) * v.s) : Math.min(300, W * .36, wide(H - ties - 26)));
      x = Math.max((mid - v.x) * v.s - w / 2, 8);
    }
    s.style.left = x + 'px'; s.style.top = bar + 14 - (DOWEL * RATIO - .035) * w + 'px'; if (Math.abs(w - (s.w || 0)) < .5) return;
    s.w = w; s.style.width = w + 'px'; s.style.setProperty('--w', w + 'px'); s.classList.remove('compact', 'bare'); const ink = q('.ink', s), over = () => [...ink.children].reduce((h, c) => h + c.offsetHeight + parseFloat(getComputedStyle(c).marginTop), 0) > ink.clientHeight + 3;
    if (over()) { s.classList.add('compact'); if (over()) s.classList.add('bare'); } el.classList.toggle('brief', s.classList.contains('compact'));
    const about = q('.thing', el), more = about && document.getElementById(about.dataset.open); if (more) more.classList.toggle('brief', el.classList.contains('brief'));
  }
  function tag(b, [x, , w, , at = '', dx = 0, dy = 0]) { // the paper tag of a thing: kept on the screen and clear of her
    const s = b.firstElementChild, k = Stage.eye.s, half = s.offsetWidth / 2, mid = Stage.toScreen(x + w / 2 + dx, 0)[0], right = Stage.toScreen(1606, 0)[0], to = Math.max(half + 8, Math.min(mid, right - half)), off = Math.max(12 - half, Math.min(half - 12, mid - dx * k * .5 - to));
    b.dataset.tag = at; s.style.setProperty('--tx', dx * k + to - mid + 'px'); s.style.setProperty('--ty', dy * k + 'px'); s.style.setProperty('--ax', off + 'px');
  }
  // Tags that would cover each other, the top bar, the sign's links or the Next tag move just far enough apart.
  let apartFor = '';
  function apart(el) {
    const e = Stage.eye, key = [el.id, innerWidth, innerHeight, e.s.toFixed(4), document.fonts.status].join(); if (key === apartFor) return; apartFor = key;
    const bs = qq('.thing', el).filter(b => !['edge', 'none'].includes(b.dataset.tag)); bs.forEach(b => { b.style.setProperty('--nx', '0px'); b.style.setProperty('--ny', '0px'); });
    const R = (n, grow = 0) => { const a = n.getBoundingClientRect(); return { l: a.left - grow, r: a.right + grow, t: a.top - grow, b: a.bottom + grow, x: 0, y: 0 }; }, G = 5, edge = Stage.toScreen(1606, 0)[0];
    const tags = bs.map(b => R(b.firstElementChild)), walls = [...qq('.ties > *', el), next].map(n => R(n)), bar = low() + 5;
    const move = (a, x, y) => { a.l += x; a.r += x; a.x += x; a.t += y; a.b += y; a.y += y; }, over = (a, b) => [Math.min(a.r, b.r) - Math.max(a.l, b.l) + G, Math.min(a.b, b.b) - Math.max(a.t, b.t) + G];
    for (let k = 0; k < 12; k++) {
      tags.forEach((a, i) => tags.slice(i + 1).forEach(b => { const [x, y] = over(a, b); if (x <= 0 || y <= 0) return; if (x < y) { const d = a.l < b.l ? x / 2 : -x / 2; move(a, -d, 0); move(b, d, 0); } else { const d = a.t < b.t ? y / 2 : -y / 2; move(a, 0, -d); move(b, 0, d); } }));
      tags.forEach(a => { walls.forEach(w => { const [x, y] = over(a, w); if (x > 0 && y > 0) move(a, 0, a.t + a.b < w.t + w.b ? -y : y); }); if (a.t < bar) move(a, 0, bar - a.t); if (a.r > Math.max(edge, 0) && a.x) move(a, edge - a.r, 0); if (a.l < 6) move(a, 6 - a.l, 0); });
    }
    bs.forEach((b, i) => { b.style.setProperty('--nx', tags[i].x.toFixed(1) + 'px'); b.style.setProperty('--ny', tags[i].y.toFixed(1) + 'px'); });
  }
  function place() {
    hang(); const at = Stage.current, still = !Stage.moving, tall = Stage.upright;
    for (const el of places) {
      const here = at === el.dataset.scene && still && (el !== intro || p < 1.1); if (here) { sign(el, tall); qq('.thing', el).forEach(b => { const r = spotOf(b); put(b, box(r)); if (r !== THINGS.sa[b.dataset.open]?.[form()]) tag(b, r); }); if (el === intro) boards.forEach((a, i) => put(a, box(BOARDS[form()][i]))); }
      el.classList.toggle('here', here);
    }
    const her = Stage.herBox(); document.documentElement.style.setProperty('--room', innerWidth > 900 && !tall ? Math.min(innerWidth, her.x + her.w * .1) + 'px' : '100vw');
    const i = places.findIndex(el => el.dataset.scene === at), to = places[i + 1]; next.classList.toggle('here', i > 0 && still && !trip.on);
    if (i > 0) { const t = to ? 'Next: ' + to.dataset.name : 'Back to the start'; if (next.textContent !== t) { next.textContent = t; next.href = '#' + (to || intro).id; } if (still) apart(places[i]); }
    if (wanted && still && !trip.on && places[i] === wanted.el) { const w = wanted; wanted = null; if (w.open) setTimeout(() => show(w.open), 60); }
  }
  function tick() {
    p = scrollY / innerHeight; Stage.dusk(ease(.06, .86, p)); hint.classList.toggle('gone', p > .12);
    let i = trip.to ? places.indexOf(trip.to) : 0; if (!trip.to) places.forEach((el, k) => { if (el.offsetTop <= scrollY + innerHeight * .55) i = k; });
    const el = places[i], id = el.dataset.scene, r = el.getBoundingClientRect(); Stage.want(id); for (const k of [i + 1, i - 1]) if (places[k]) Stage.preload(places[k].dataset.scene);
    Stage.dolly(Math.max(-1, Math.min(1, (innerHeight / 2 - r.top) / Math.max(1, r.height) * 2 - 1)));
    qq('#nav [href^="#"]').forEach(a => { (a.dataset.for || a.hash.slice(1)).split(' ').includes(el.id) ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'); });
    place();
  }
  const glow = (el, r) => { const on = () => { const b = r(); if (b) Stage.spot(b[0] + b[2] / 2, b[1] + b[3] / 2, Math.max(b[2], b[3]) * .8); }; el.addEventListener('pointerenter', on); el.addEventListener('focus', on); for (const e of ['pointerleave', 'blur']) el.addEventListener(e, () => Stage.spot()); };
  boards.forEach((a, i) => glow(a, () => BOARDS[form()][i])); things.forEach(b => glow(b, () => spotOf(b)));

  // ---------- going from place to place
  const trip = { id: 0, on: false, to: null }; let wanted = null, touching = false, idle = 0, base = 0;
  function travel(el, quick) {
    const from = scrollY, to = el.offsetTop, len = Math.abs(to - from), root = document.documentElement, i = places.indexOf(el), night = from < innerHeight && i === 1; // from the tree to the bookshop: slow enough to see the day end
    const ms = calm.matches || quick ? 0 : night ? 3400 : Math.min(i === 0 && from < innerHeight * 2 ? 1800 : 900, 420 + len * .4), id = ++trip.id, t0 = performance.now();
    trip.to = night || (i === 0 && from < innerHeight * 2) ? null : el; trip.on = true; root.style.scrollBehavior = 'auto';
    const done = () => { root.style.scrollBehavior = ''; trip.on = false; trip.to = null; base = scrollY; tick(); };
    if (!ms) { scrollTo(0, to); done(); return; }
    tick();
    (function step(now) { if (id !== trip.id) return; const x = clamp((now - t0) / ms); scrollTo(0, from + (to - from) * (x < .5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2)); if (x < 1) requestAnimationFrame(step); else done(); })(t0);
  }
  const stop = () => { if (trip.on) { trip.id++; trip.on = false; trip.to = null; document.documentElement.style.scrollBehavior = ''; base = scrollY; later(); } };
  addEventListener('wheel', stop, { passive: true }); addEventListener('touchstart', () => { touching = true; stop(); }, { passive: true });
  for (const e of ['touchend', 'touchcancel']) addEventListener(e, () => { touching = false; later(); }, { passive: true });

  // When scrolling stops between two places, carry on to the one you were heading for.
  const later = () => { clearTimeout(idle); idle = setTimeout(settle, 140); };
  function settle() {
    if (trip.on || touching || document.body.classList.contains('looking') || opening) return;
    const y = scrollY, down = y >= base; let i = 0; places.forEach((el, k) => { if (el.offsetTop <= y + 1) i = k; });
    const a = places[i].offsetTop, b = places[i + 1] ? places[i + 1].offsetTop : a, f = b > a ? (y - a) / (b - a) : 0;
    if (places.some((el, k) => k && Math.abs(y - el.offsetTop) < 8) || y < 3) { base = y; return; } // phones can be off by a pixel or two
    if (i === 0) { if (down ? p > 1.02 : p > 1.2) travel(places[down ? 1 : 0]); else base = y; return; } // the day on the main page is yours to scroll
    travel(places[down ? (f > .03 && places[i + 1] ? i + 1 : i) : f < .97 ? i : i + 1]);
  }
  addEventListener('scroll', () => { if (!trip.on) later(); }, { passive: true });

  // Links to a place, or to something that opens in one
  const home = d => { const b = q(`.thing[data-open="${d.id}"]`); return b && { el: b.closest('.place'), open: b }; };
  function go(hash, quick) {
    const el = hash.length > 1 && document.getElementById(hash.slice(1)); if (!el) return false; const to = el.matches('dialog') ? home(el) : { el: el.closest('.place') }; if (!to || !to.el) return false;
    wanted = to.open ? to : null; travel(to.el, quick); try { history.replaceState(null, '', to.el === intro ? location.pathname + location.search : hash); } catch { /* not allowed inside some frames */ }
    return true;
  }
  const arrive = () => { if (location.hash) go(location.hash, true); };
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]:not(.skip)'); if (!a || e.metaKey || e.ctrlKey) return; e.preventDefault();
    const d = a.closest('dialog'); if (d) hide(d, () => go(a.hash)); else go(a.hash);
  });

  // ---------- the things that open
  let shown = null;
  function show(b) {
    const d = q('#' + b.dataset.open), r = spotOf(b), s = r ? box(r) : (({ left: x, top: y, width: w, height: h }) => ({ x, y, w, h }))(b.getBoundingClientRect()), room = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--room')) || innerWidth;
    if (d.id === 'piece') api.onPiece(b.dataset.at);
    d.style.setProperty('--x', s.x + s.w / 2 - (Stage.upright || innerWidth <= 900 ? innerWidth : room) / 2 + 'px'); d.style.setProperty('--y', s.y + s.h / 2 - innerHeight / 2 + 'px'); d.classList.remove('out');
    const e = Stage.eye; Stage.spot(); Stage.near(1, (s.x + s.w / 2) / e.s + e.x, (s.y + s.h / 2) / e.s + e.y); Stage.point(room / 2, innerHeight * .55); document.body.classList.add('looking'); d.showModal(); d.scrollTop = 0; shown = b;
  }
  function hide(d, then) {
    if (!d.open || d.classList.contains('out')) return; d.classList.add('out'); document.body.classList.remove('looking'); Stage.near(0);
    setTimeout(() => { d.classList.remove('out'); d.close(); if (then) then(); else if (shown) shown.focus({ preventScroll: true }); Stage.spot(); }, calm.matches ? 0 : 280);
  }
  qq('button[data-open]').forEach(b => b.addEventListener('click', () => show(b)));
  qq('dialog.opened').forEach(d => {
    d.addEventListener('cancel', e => { e.preventDefault(); hide(d); });
    d.addEventListener('click', e => { if (e.target === d || e.target.closest('.shut')) hide(d); });
  });

  // ---------- leaves in the air: a few by day, more in the evening, blossom in spring, and a gust when the day ends
  const AIR = { sa: [8, 'GOLD'], s2: [2, 'GREEN'], s3: [3, 'GREEN'], s6: [6, 'GOLD'], s7: [15, 'GOLD'], s8: [13, 'PINK'] };
  const INKS = { GREEN: ['#7fa44e', '#a5c26a', '#5f8a40'], GOLD: ['#c99b56', '#a06f3c', '#e0bd7f', '#b98247'], PINK: ['#e6bfc6', '#d9a5b0', '#f0d6d6', '#cf98a4'] };
  const air = q('#air'), ctx = air.getContext('2d'), leaves = [];
  const shape = new Path2D('M-1 0C-.6-.5.2-.62 1 0 .2.62-.6.5-1 0Z'), petal = new Path2D('M-1 0C-.7-.8.5-.9.8-.25L.62 0 .8.25C.5.9-.7.8-1 0Z'), rib = new Path2D('M-1.25 0Q0 .06.85 0'); let k = 1, going = false, was = false, last = 0;
  const size = () => { k = Math.min(devicePixelRatio || 1, 1.5); air.width = innerWidth * k; air.height = innerHeight * k; };
  const leaf = (gust, ink) => { const pink = ink === 'PINK', s = (pink ? 4 + Math.random() * 5 : 6 + Math.random() * 9) * Math.min(1.25, innerWidth / 1100 + .35), set = INKS[ink]; return { pink, x: gust ? -40 - Math.random() * innerWidth * .7 : Math.random() * innerWidth * 1.1 - innerWidth * .2, y: gust ? Math.random() * innerHeight * 1.1 - 60 : -30 - Math.random() * 60, s, vx: gust ? innerWidth * (.75 + Math.random() * .5) : 12 + Math.random() * 26, vy: gust ? 40 + Math.random() * 160 : 26 + Math.random() * 30, a: Math.random() * 6, va: (Math.random() - .5) * (gust ? 9 : 2.2), f: Math.random() * 6, vf: 1 + Math.random() * (gust ? 6 : 2), c: set[Math.floor(Math.random() * set.length)] }; };
  function blow(now) {
    const dt = Math.min(.05, (now - last) / 1000 || .016); last = now; const at = Stage.current, d = Stage.evening, m = Stage.moving && Stage.between('s1', 'sa'), [many, ink] = at === 's1' ? [3 + d * 13, Math.random() < d * 1.4 ? 'GOLD' : 'GREEN'] : AIR[at] || [0];
    if (m && !was) for (let i = 0; i < Math.min(80, innerWidth / 16); i++) leaves.push(leaf(true, 'GOLD')); was = m;
    if (!document.body.classList.contains('looking') && leaves.length < many && Math.random() < dt * 2.4) leaves.push(leaf(false, ink));
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, air.width, air.height);
    for (let i = leaves.length; i--;) {
      const l = leaves[i]; l.f += l.vf * dt; l.a += l.va * dt; l.x += (l.vx + Math.sin(l.f) * 22) * dt; l.y += (l.vy + Math.cos(l.f * .8) * 14) * dt; if (l.y > innerHeight + 40 || l.x > innerWidth + 60) { leaves.splice(i, 1); continue; }
      const c = Math.cos(l.a) * l.s * k, s = Math.sin(l.a) * l.s * k, f = .25 + .75 * Math.abs(Math.cos(l.f)); ctx.setTransform(c, s, -s * f, c * f, l.x * k, l.y * k); ctx.fillStyle = l.c; ctx.fill(l.pink ? petal : shape); if (!l.pink) { ctx.strokeStyle = 'rgba(70,44,20,.35)'; ctx.lineWidth = .07; ctx.stroke(rib); }
    }
    if (!document.hidden && (leaves.length || many || Stage.moving)) requestAnimationFrame(blow); else { going = false; ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, air.width, air.height); }
  }
  const wind = () => { if (!going && !calm.matches && !document.hidden) { going = true; last = performance.now(); requestAnimationFrame(blow); } };
  size(); addEventListener('resize', () => { size(); measure(); place(); if (!trip.on) later(); }); document.addEventListener('visibilitychange', wind);

  const api = { prepare, open, place, tick, wind, onPiece() {}, skip() { if (opening) finish(); else { unrolled = 1; banner.classList.add('done'); } measure(); place(); } };
  return api;
})();
