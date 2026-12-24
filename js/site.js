// The small parts: menu, screens, project cards, copying the email address, and starting everything.
const $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)];
const nav = $('#nav'), menu = $('.menu'), her = $('#her');

let queued = false;
const update = () => { queued = false; Places.tick(); Places.wind(); };
const queue = () => { if (!queued) { queued = true; requestAnimationFrame(update); } };
addEventListener('scroll', queue, { passive: true });
addEventListener('resize', queue);

function place() {
  Places.place();
  const b = Stage.herBox(); Object.assign(her.style, { left: b.x + 'px', top: b.y + 'px', width: b.w + 'px', height: b.h + 'px' });
}
Stage.onLayout = place;
Stage.onScene = queue;
addEventListener('pointermove', e => { if (e.pointerType !== 'touch') Stage.point(e.clientX, e.clientY); }, { passive: true });
addEventListener('pointerdown', e => { if (e.pointerType === 'touch') Stage.point(e.clientX, e.clientY); }, { passive: true });
document.addEventListener('pointerleave', () => Stage.rest());
her.onclick = () => Stage.hop();
Places.prepare(); update();
Stage.init(Stage.wanted || 's1').then(() => { her.classList.add('on'); update(); Places.open(); }).catch(() => { Stage.cam(0); Stage.fail(); Places.skip(); update(); });

// ---------- small-screen menu
const toggle = open => { nav.classList.toggle('open', open); menu.setAttribute('aria-expanded', open); menu.textContent = open ? 'Close' : 'Menu'; };
menu.addEventListener('click', () => toggle(!nav.classList.contains('open')));
nav.addEventListener('click', e => { const a = e.target.closest('a'); if (a) { toggle(false); a.blur(); } });
addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { toggle(false); menu.focus(); } });

// ---------- screens: switch between them, or open one large
const viewer = $('#viewer'), big = $('.big', viewer);
const enlarge = img => { const c = img.cloneNode(); c.removeAttribute('loading'); big.replaceChildren(c); viewer.showModal(); };
$$('.shots').forEach(f => {
  const tabs = $$('[aria-pressed]', f), shots = $$('.shot', f);
  tabs.forEach((b, i) => b.addEventListener('click', () => { tabs.forEach((x, k) => x.setAttribute('aria-pressed', k === i)); shots.forEach((s, k) => { s.hidden = k !== i; }); }));
  const open = () => enlarge($('.shot:not([hidden]) img', f));
  $('.zoom', f).addEventListener('click', open); shots.forEach(s => s.addEventListener('click', open));
});
$$('.print').forEach(b => b.addEventListener('click', () => enlarge($('img', b))));
viewer.addEventListener('click', e => { if (e.target === viewer || e.target.closest('.shut')) viewer.close(); });

// ---------- more projects: a card for each thing on the shelf, and the list of all nine
const items = $$('.list li[data-kind]'), count = $('.count'), card = $('#piece .card'), cardName = $('#piece-t');
let shownItem = 0;
function turn(i, way) {
  const nth = n => items[(n + items.length) % items.length], name = n => $('h3', nth(n)).textContent, li = nth(i);
  shownItem = items.indexOf(li); $('.solo', card).src = $('img', li).getAttribute('src'); cardName.textContent = name(i);
  $('.words', card).replaceChildren(cardName, ...[...li.children].slice(2).map(x => x.cloneNode(true)));
  $$('.turn button', card).forEach(b => { b.textContent = name(shownItem + +b.dataset.step); });
  card.classList.remove('fore', 'back'); if (way) { void card.offsetWidth; card.classList.add(way > 0 ? 'fore' : 'back'); }
}
$$('.turn button', card).forEach(b => b.addEventListener('click', () => turn(shownItem + +b.dataset.step, +b.dataset.step)));
Places.onPiece = key => turn(items.findIndex(li => li.dataset.prop === key));
$$('.filter button').forEach(b => b.addEventListener('click', () => {
  $$('.filter button').forEach(x => x.setAttribute('aria-pressed', x === b));
  const kind = b.dataset.kind; items.forEach(li => { li.hidden = !!kind && !li.dataset.kind.split(' ').includes(kind); });
  const n = items.filter(li => !li.hidden).length; count.textContent = `${n} project${n === 1 ? '' : 's'}`;
}));

// ---------- copy the email address
$$('.copy').forEach(b => b.addEventListener('click', async () => {
  const label = $('span', b), icon = $('use', b);
  try { await navigator.clipboard.writeText(b.dataset.copyText); label.textContent = 'Copied'; icon.setAttribute('href', '#i-check'); }
  catch { label.textContent = 'Copy not allowed here'; }
  setTimeout(() => { label.textContent = 'Copy'; icon.setAttribute('href', '#i-copy'); }, 2000);
}));
