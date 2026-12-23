const $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => [...el.querySelectorAll(s)];

// The TrajectoryCoach charts are drawn once in the board and reused inside the article on small screens.
$$('[data-copy]').forEach(f => { const first = $(`#${f.dataset.copy} .plate`); if (first) f.append(first.cloneNode(true)); });

// Scrolling decides which project the board shows and which menu item is current.
const board = $('.board'), tiles = $$('.tile'), views = $$('[data-view]', $('.read')), nav = $('#nav'), menu = $('.menu');
const links = $$('a', nav).map(a => ({ a, ids: (a.dataset.for || a.hash.slice(1)).split(' ') }));
const parts = $$('main section[id], main article[id], footer[id]');
let queued = false;
function update() {
  queued = false;
  const line = innerHeight * .5, at = list => list.filter(el => el.getBoundingClientRect().top <= line).pop() || list[0];
  const view = at(views).dataset.view;
  if (board.dataset.view !== view) {
    board.dataset.view = view;
    tiles.forEach(t => { t.tabIndex = view === '0' ? 0 : -1; });
  }
  const end = scrollY + innerHeight >= document.documentElement.scrollHeight - 4;
  const id = end ? 'contact' : at(parts).id;
  links.forEach(l => l.ids.includes(id) ? l.a.setAttribute('aria-current', 'true') : l.a.removeAttribute('aria-current'));
}
const queue = () => { if (!queued) { queued = true; requestAnimationFrame(update); } };
addEventListener('scroll', queue, { passive: true });
addEventListener('resize', queue);
update();

// Small-screen menu
const toggle = open => { nav.classList.toggle('open', open); menu.setAttribute('aria-expanded', open); menu.textContent = open ? 'Close' : 'Menu'; };
menu.addEventListener('click', () => toggle(!nav.classList.contains('open')));
nav.addEventListener('click', e => { if (e.target.closest('a')) toggle(false); });
addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { toggle(false); menu.focus(); } });

// Project filter
const items = $$('#more li[data-kind]'), count = $('.count');
$$('.filter button').forEach(b => b.addEventListener('click', () => {
  $$('.filter button').forEach(x => x.setAttribute('aria-pressed', x === b));
  const kind = b.dataset.kind;
  items.forEach(li => { li.hidden = !!kind && !li.dataset.kind.split(' ').includes(kind); });
  const n = items.filter(li => !li.hidden).length;
  count.textContent = `${n} project${n === 1 ? '' : 's'}`;
}));

// Copy the email address
$('.copy').addEventListener('click', async e => {
  const b = e.currentTarget, label = $('span', b), icon = $('use', b);
  try { await navigator.clipboard.writeText(b.dataset.copyText); label.textContent = 'Copied'; icon.setAttribute('href', '#i-check'); }
  catch { label.textContent = 'Copy not allowed here'; }
  setTimeout(() => { label.textContent = 'Copy'; icon.setAttribute('href', '#i-copy'); }, 2000);
});
