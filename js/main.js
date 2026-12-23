// Scroll decides which scene is drawn; the cursor plays with whatever is there.
{
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const dlg = $('#quick'); $('#open').onclick = () => dlg.showModal(); $('#shut').onclick = () => dlg.close();
dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
if (W.R) {
const { R, U, S } = W, el = { open: $('#top'), work: $('#work'), more: $('#more'), exp: $('#experience'), end: $('#contact') }, arts = $$('[data-stage]');
let box = {}, vh = innerHeight, Q = 1;
const measure = () => {
  vh = innerHeight; const w = innerWidth; R.setPixelRatio(Math.min(devicePixelRatio || 1, W.small ? 1.6 : 1.75) * Q); R.setSize(w, vh, false); U.uAsp.value = w / vh;
  for (const k in el) { const r = el[k].getBoundingClientRect(); box[k] = [r.top + scrollY, r.bottom + scrollY]; }
  box.arts = arts.map(a => { const r = a.getBoundingClientRect(); return [r.top + scrollY, r.bottom + scrollY]; });
  for (const k of ['opening', 'branches', 'avenue', 'field']) W[k].lay();
  // Panels taller than the window stick by their lower edge, so nothing is out of reach.
  for (const a of arts) for (const [sel, name, gap, max] of [['.in', '--top', 16, 84], ['.run', '--rt', 12, vh * .5]]) {
    const q = a.querySelector(sel), top = Math.round(Math.min(max, vh - q.offsetHeight - gap)) + 'px'; if (q.dataset.top !== top) { q.dataset.top = top; q.style.setProperty(name, top); }
  }
};
const tags = $('#tags'), tagEls = {};
const LABEL = { scout: 'Finds the job', analyst: 'What it needs', risk: 'Risk', fit: 'Fit', decide: 'Bid or skip', price: 'Price', write: 'Draft', verify: 'Check claims', critic: 'Critic', comply: 'Platform rules', gate: 'Your approval', send: 'Send' };
for (const k in LABEL) { const s = document.createElement('span'); s.textContent = LABEL[k]; tags.append(s); tagEls[k] = s; }
const mid = $('#mid');
W.mark = (id, on) => tagEls[id] && tagEls[id].classList.toggle('on', on);

let now = '', px = 0, py = 0, has = false, prevX = null, gust = 0, last = 0, auto = 0, moved = false, played = false, was = 1;
const draw = (t, dt) => {
  const y = scrollY, still = W.calm.matches; U.uT.value = t; U.uAmp.value = still ? 0 : 1; gust *= Math.exp(-dt * 1.5); U.uGust.value = still ? 0 : gust;
  const b1 = box.work[0] - vh * .42, b2 = box.end[0] - vh * .55, near = (b, w) => Math.max(0, 1 - Math.abs(y - b) / (vh * w));
  const which = y < b1 ? 'opening' : y < box.more[0] ? 'branches' : y < b2 ? 'avenue' : 'field';
  document.documentElement.dataset.scene = which;
  const covered = y > box.more[0] && y + vh < box.more[1]; if (covered && now === which) return; now = which;
  const s = W[which], mx = has ? px / innerWidth * 2 - 1 : 0;
  if (which === 'opening') {
    if (!still && !moved && t > auto && auto && t < auto + 1.1) W.opening.sweep((t - auto) / 1.1);
    s.frame(t, dt, Math.max(0, Math.min(1, (y - vh * .12) / (b1 - vh * .12))));
  } else if (which === 'branches') {
    const c = y + vh * .55; let i = box.arts.findIndex(b => c < b[1]); s.go(i < 0 ? 2 : i); s.frame(t, dt);
  } else if (which === 'avenue') s.frame(t, dt, Math.max(0, Math.min(1, (y - box.exp[0] + vh) / (box.exp[1] - box.exp[0] + vh))), mx);
  else s.frame(t, dt);
  if (which === 'opening' || which === 'field') {
    if (has) { const h = W.her.box(s.cam), dx = px - h.x, dy = py - h.y, n = Math.hypot(dx, dy) || 1, m = Math.min(1, n / (h.r * .9)); W.her.aim.set(dx / n * m, dy / n * m); } else W.her.aim.set(0, 0);
    W.her.frame(t, dt, s.cam);
  }
  R.render(s.scene, s.cam);
  const c1 = near(b1, .46), c2 = near(b2, .46), seen = still ? 1 : 1 - S(.04, .4, Math.max(c1, c2)); if (!still) W.wipe(c1 || c2, c2 > 0); if (seen !== was) { was = seen; document.documentElement.style.setProperty('--seen', seen.toFixed(3)); }
  if (!played && moved && W.opening.turned > .25) { played = true; document.documentElement.classList.add('played'); }
  const wide = innerWidth >= 1120, show = which === 'branches' && wide && c1 < .1 && y < box.more[0] - vh * .55 && W.branches.stage === 0 && y > box.arts[0][0] - vh * .3 && y < box.arts[0][1] - vh * 1.5; tags.hidden = !show;
  if (show) for (const k in tagEls) { const [tx, ty] = W.branches.screen(0, k); tagEls[k].style.transform = `translate(${tx.toFixed(1)}px,${(ty + vh * .052).toFixed(1)}px) translateX(-50%)`; }
  const m2 = which === 'branches' && W.branches.stage === 1 && y > box.arts[1][0] - vh * .35 && y < box.arts[1][1] - vh * .8; mid.hidden = !m2;
  if (m2) { const [tx, ty] = W.branches.screen(1, W.branches.stages[1].mid); mid.style.transform = `translate(${tx.toFixed(1)}px,${ty.toFixed(1)}px) translate(-50%,-50%)`; }
};
const point = (x, y) => {
  if (prevX !== null) gust = Math.max(-1, Math.min(1, gust + (x - prevX) * .0012)); prevX = x; px = x; py = y; has = true;
  if (now === 'opening' && scrollY < vh * .9) { moved = true; W.opening.paint(x, y); } if (now === 'field') W.field.point(x, y);
};
addEventListener('pointermove', e => { if (e.pointerType !== 'touch' && !dlg.open) point(e.clientX, e.clientY); }, { passive: true });
addEventListener('touchstart', e => { prevX = null; W.opening.lift(); point(e.touches[0].clientX, e.touches[0].clientY); }, { passive: true });
addEventListener('touchmove', e => point(e.touches[0].clientX, e.touches[0].clientY), { passive: true });
document.documentElement.addEventListener('pointerleave', () => { has = false; prevX = null; W.opening.lift(); });
addEventListener('click', e => { if (e.target.closest('a,button,dialog,.run,textarea') || (now !== 'opening' && now !== 'field')) return; const h = W.her.box(W[now].cam); if (Math.abs(e.clientX - h.x) < h.r && e.clientY > h.y - h.r && e.clientY < h.b) W.her.hi(performance.now() / 1000); });
addEventListener('resize', measure); if (document.fonts) document.fonts.ready.then(measure); new ResizeObserver(measure).observe(document.body);
W.her.ready.then(() => {
  measure(); document.documentElement.classList.add('ready'); W.draw = draw; W.measure = measure; W.point = point; window.__ready = 1; if (window.__hold) return;
  let slow = 0, n = 0;
  const loop = ms => {
    const t = ms / 1000, raw = t - last || .016; last = t; if (!auto) auto = t + 1.4;
    // If the device is struggling, draw fewer pixels instead of dropping frames.
    if (raw < .5) { slow += raw; if (++n === 50) { if (slow / 50 > .027 && Q > .5) { Q *= .78; measure(); } slow = n = 0; } }
    if (!document.hidden) draw(t, Math.min(.05, raw)); requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
});
}
}
