const $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)];

// ---------- which scene and which menu item belong to where you are
const chapters = $$('[data-scene]'), nav = $('#nav'), menu = $('.menu'), sun = $('.day');
const order = [...new Set(chapters.map(c => c.dataset.scene))];
const links = $$('a', nav).map(a => ({ a, ids: (a.dataset.for || a.hash.slice(1)).split(' ') }));
let queued = false;
function update() {
  queued = false;
  // A chapter begins where its first panel comes into view, so the scene changes in the open space before it.
  const small = innerWidth <= 900, tops = chapters.map(c => { const card = $('.panel', c), y = (card || c).getBoundingClientRect().top; return card ? y : c.id === 'intro' ? -1e9 : y + innerHeight * (small ? .75 : .57); }), max = document.documentElement.scrollHeight - innerHeight;
  const at = line => { let n = 0; tops.forEach((t, i) => { if (t <= line) n = i; }); return n; };
  const i = at(innerHeight * (small ? 1.3 : 1.12)), n = i < 2 ? i : scrollY >= max - 4 ? chapters.length - 1 : at(innerHeight * .55), id = order.indexOf(chapters[i].dataset.scene);
  Stage.want(order[id]); Stage.preload(order[id + 1]); Stage.preload(order[id - 1]);
  const box = chapters[i].getBoundingClientRect(); Stage.dolly(Math.max(-1, Math.min(1, (innerHeight / 2 - box.top) / Math.max(1, box.height) * 2 - 1)));
  if (small) { const t = tops[i] / innerHeight; Stage.pan(order[id] === 's1' ? 1 : order[id] === 'sa' ? Math.min(1, Math.max(0, scrollY / innerHeight - 1.5)) : Math.min(1, Math.max(0, (.98 - t) / .36))); }
  Places.tick(); Places.wind();
  sun.style.setProperty('--p', max > 0 ? Math.min(1, scrollY / max).toFixed(4) : 0);
  links.forEach(l => l.ids.includes(chapters[n].id) ? l.a.setAttribute('aria-current', 'true') : l.a.removeAttribute('aria-current'));
}
const queue = () => { if (!queued) { queued = true; requestAnimationFrame(update); } };
addEventListener('scroll', queue, { passive: true });
addEventListener('resize', queue);

// ---------- things in the scene that say what they stand for. Positions are pixels in the 1920 x 1080 picture.
const SPOTS = {
  s2: [[1230, 470, 300, 'Reads each job post and checks its risk and fit'], [1055, 625, 70, 'A person approves before anything is sent'], [1149, 690, 70, 'All 9 attacks were caught in a 10-case test']],
  s3: [[966, 610, 90, 'Waits for a 20 second pause'], [1113, 555, 130, 'Sees IDE events, never source code'], [1337, 612, 95, 'Asks one question, or stays silent']],
  s4: [[1011, 200, 190, 'Never makes a real booking'], [1304, 380, 170, 'At most 6 steps for each request'], [1073, 700, 170, 'Checks bookings for overlaps']],
  s5: [[950, 684, 90, 'Item borrowing and lending'], [1119, 715, 60, 'Kameti savings circles'], [1290, 716, 70, 'Community events'], [1030, 572, 180, 'Vendor discovery']],
  s6: [['quiz', 1034, 426], ['campus', 1190, 425], ['genie', 1348, 424], ['fft', 1034, 574], ['lpg', 1190, 574], ['hen', 1348, 575], ['event', 1034, 722], ['air', 1190, 724], ['git', 1348, 725]]
    .map(([k, x, y]) => [x, y, 78, $(`[data-prop="${k}"] h3`).textContent, k]),
  s8: [[1093, 545, 110, 'BS Computer Science, graduating May 2027'], [1315, 700, 110, 'Thalassemia awareness documentary']]
};
const layer = $('#spots'), her = $('#her');
let shown = [];
const tell = (s, on) => { Stage.spot(...(on ? s.at : [])); s.el.classList.toggle('on', on); if (s.li) s.li.classList.toggle('on', on); };
function setSpots(id) {
  Stage.spot(); $$('.list li.on').forEach(l => l.classList.remove('on')); layer.textContent = '';
  shown = (SPOTS[id] || []).map(([x, y, r, label, key], i) => {
    const el = document.createElement('button'), s = { at: [x, y, r], el, key, li: key && $(`[data-prop="${key}"]`) };
    el.type = 'button'; el.className = key ? 'spot tag' : 'spot'; el.tabIndex = -1; el.style.animationDelay = i * 60 + 'ms'; el.append(Object.assign(document.createElement('span'), { textContent: label }));
    el.onpointerenter = () => tell(s, true); el.onpointerleave = () => tell(s, false);
    el.onclick = () => { shown.forEach(o => { if (o !== s) tell(o, false); }); tell(s, true); if (s.li) { if (s.li.hidden) $('.filter button').click(); s.li.scrollIntoView({ block: 'center', behavior: Stage.calm.matches ? 'auto' : 'smooth' }); } };
    layer.append(el); return s;
  });
  place();
}
function place() {
  Places.place();
  const edge = innerWidth > 900 ? $('.panel').getBoundingClientRect().right + 26 : 26;
  shown.forEach(s => { const [x, y] = Stage.toScreen(s.at[0], s.at[1]); s.el.hidden = x < edge || x > innerWidth - 26 || y < 100 || (innerWidth <= 900 && y > innerHeight * .9); s.el.classList.toggle('below', y < 190); s.el.style.left = x + 'px'; s.el.style.top = y + 'px'; });
  const b = Stage.herBox(); Object.assign(her.style, { left: b.x + 'px', top: b.y + 'px', width: b.w + 'px', height: b.h + 'px' });
}
$$('[data-prop]').forEach(li => { const s = on => { const o = shown.find(x => x.key === li.dataset.prop); if (o && !o.el.hidden) tell(o, on); }; li.onpointerenter = () => s(true); li.onpointerleave = () => s(false); });

Stage.onLayout = place;
Stage.onScene = setSpots;
addEventListener('pointermove', e => { if (e.pointerType !== 'touch') Stage.point(e.clientX, e.clientY); }, { passive: true });
addEventListener('pointerdown', e => { if (e.pointerType === 'touch') Stage.point(e.clientX, e.clientY); }, { passive: true });
document.addEventListener('pointerleave', () => Stage.rest());
her.onclick = () => Stage.hop();
Places.prepare(); update();
Stage.init(Stage.wanted || order[0]).then(() => { her.classList.add('on'); update(); Places.open(); }).catch(() => { Stage.cam(0); Stage.fail(); Places.skip(); update(); });

// ---------- small-screen menu
const toggle = open => { nav.classList.toggle('open', open); menu.setAttribute('aria-expanded', open); menu.textContent = open ? 'Close' : 'Menu'; };
menu.addEventListener('click', () => toggle(!nav.classList.contains('open')));
nav.addEventListener('click', e => { if (e.target.closest('a')) toggle(false); });
addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { toggle(false); menu.focus(); } });

// ---------- screens: switch between them, or open one large
const viewer = $('#viewer'), big = $('.big', viewer);
$$('.shots').forEach(f => {
  const tabs = $$('[aria-pressed]', f), shots = $$('.shot', f);
  tabs.forEach((b, i) => b.addEventListener('click', () => { tabs.forEach((x, k) => x.setAttribute('aria-pressed', k === i)); shots.forEach((s, k) => { s.hidden = k !== i; }); }));
  const open = () => { const c = $('.shot:not([hidden]) > *', f).cloneNode(true); c.removeAttribute('loading'); big.replaceChildren(c); viewer.showModal(); };
  $('.zoom', f).addEventListener('click', open); shots.forEach(s => s.addEventListener('click', open));
});
viewer.addEventListener('click', e => { if (e.target === viewer || e.target.closest('.shut')) viewer.close(); });

// ---------- project filter
const items = $$('.list li[data-kind]'), count = $('.count');
$$('.filter button').forEach(b => b.addEventListener('click', () => {
  $$('.filter button').forEach(x => x.setAttribute('aria-pressed', x === b));
  const kind = b.dataset.kind;
  items.forEach(li => { li.hidden = !!kind && !li.dataset.kind.split(' ').includes(kind); });
  const n = items.filter(li => !li.hidden).length;
  count.textContent = `${n} project${n === 1 ? '' : 's'}`;
}));

// ---------- copy the email address
$$('.copy').forEach(b => b.addEventListener('click', async () => {
  const label = $('span', b), icon = $('use', b);
  try { await navigator.clipboard.writeText(b.dataset.copyText); label.textContent = 'Copied'; icon.setAttribute('href', '#i-check'); }
  catch { label.textContent = 'Copy not allowed here'; }
  setTimeout(() => { label.textContent = 'Copy'; icon.setAttribute('href', '#i-copy'); }, 2000);
}));
