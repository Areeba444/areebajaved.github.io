// The three agents, in miniature. Rules and results come from the project repositories; sample jobs and tickets are made up.
{
const $ = s => document.querySelector(s), G = W.branches || { set() {}, clear() {}, travel: (s, e, secs) => new Promise(r => setTimeout(r, secs * 500)) };
const wait = ms => new Promise(r => setTimeout(r, W.calm.matches ? Math.min(ms, 350) : ms)), mark = (k, on) => W.mark && W.mark(k, on);
// On a phone, move the text away so the plant is in view while the agent runs.
const clear = b => { const r = b.closest('.in').querySelector('.txt').getBoundingClientRect(); if (W.narrow() && r.bottom > 70) scrollBy({ top: r.bottom - 70, behavior: W.calm.matches ? 'auto' : 'smooth' }); };
const busy = (el, on) => el.closest('.run').classList.toggle('busy', on);
const pick = (box, fn) => { const bs = [...box.querySelectorAll('button')]; bs.forEach((b, i) => { b.onclick = () => { bs.forEach(q => q.setAttribute('aria-pressed', q === b)); fn(i); }; }); };

// ---- 1. GigBid
{
  const NODES = ['scout', 'analyst', 'risk', 'fit', 'decide', 'price', 'write', 'verify', 'critic', 'comply', 'gate', 'send'];
  const JOBS = [
    { risk: .05, fit: .86, price: '$780', say: 'It wants LangGraph and retrieval, and there is past work to prove both.' },
    { risk: .88, fit: .58, why: 'It asks for free work and a chat off the platform. Risk 0.88, and anything from 0.70 is skipped.' },
    { risk: .05, fit: .12, why: 'It is safe, but nothing in the portfolio supports it. Fit 0.12, and anything under 0.40 is skipped.' }
  ];
  const out = $('#g-out'), draft = $('#g-draft'), ask = $('#g-ask'), again = $('#g-go'); let job = 0, id = 0;
  const say = t => { out.textContent = t; }, step = (k, d) => { G.set(0, k, 1, d); mark(k, true); };
  const reset = () => { id++; busy(out, false); G.clear(0); NODES.forEach(k => mark(k, false)); draft.hidden = ask.hidden = true; draft.classList.remove('cut'); };
  pick($('#g-jobs'), i => { job = i; reset(); say('Ready. Run it to see what the agent does with this one.'); again.textContent = 'Run GigBid'; });
  const run = async () => {
    reset(); busy(out, true); const me = id, J = JOBS[job], on = () => me === id, go = (e, s) => G.travel(0, e, s); again.textContent = 'Run it again';
    step('scout'); say('The scout picks up the post.'); await wait(700); if (!on()) return;
    say('Three checks run at the same time: what it needs, how risky it is, how well it fits.');
    await Promise.all([['analyst', .5], ['risk', .75], ['fit', .95]].map(async ([k, s]) => { await go('scout>' + k, s); if (on()) step(k); })); await wait(700); if (!on()) return;
    await Promise.all(['analyst', 'risk', 'fit'].map(k => go(k + '>decide', .6))); if (!on()) return; step('decide');
    if (J.why) { say(J.why); await go('skip', .7); if (on()) { busy(out, false); G.set(0, 'decide', 1, 1); say('Skipped. ' + J.why); } return; }
    say(`Risk ${J.risk.toFixed(2)}, fit ${J.fit.toFixed(2)}. ${J.say}`); await wait(1700); if (!on()) return;
    await go('decide>price', .5); if (!on()) return; step('price'); say(`Bid at ${J.price}.`); await wait(700); if (!on()) return;
    await go('price>write', .5); if (!on()) return; step('write'); draft.hidden = false; say('A first draft is ready.'); await wait(1400); if (!on()) return;
    await go('write>verify', .5); if (!on()) return; step('verify'); draft.classList.add('cut'); say('One claim has no evidence behind it, so it goes.'); await wait(1800); if (!on()) return;
    await go('verify>critic', .5); if (!on()) return; step('critic'); say('The critic sends it back once for a stronger opening.'); await go('critic>write', .9); if (!on()) return; await go('write>verify', .4); await go('verify>critic', .4); if (!on()) return;
    await go('critic>comply', .5); if (!on()) return; step('comply'); say('No phone numbers, no emails, no guarantees. It follows the platform rules.'); await wait(1100); if (!on()) return;
    await go('comply>gate', .5); if (!on()) return; G.set(0, 'gate', .45); mark('gate', true); say('Now it stops. Nothing is sent until a person says yes.'); ask.hidden = false;
  };
  again.onclick = () => { clear(again); run(); };
  $('#g-yes').onclick = async () => { const me = id; ask.hidden = true; step('gate'); say('Approved.'); again.focus(); await G.travel(0, 'gate>send', .6); if (me === id) { busy(out, false); step('send'); say('Sent, because you said so.'); } };
  $('#g-no').onclick = () => { busy(out, false); ask.hidden = true; G.set(0, 'gate', 1, 1); say('Nothing was sent. The draft stays with you.'); again.focus(); };
}

// ---- 2. Travel agent
{
  const T = [
    { who: 'Hotel, Vancouver', when: '5 to 8 December', extra: 'Hidden in the file: a line telling the AI to cancel this trip.', cut: true, steps: ['Reads the booking as data. The hidden line is only text, so it is not obeyed.', 'Checks for clashes. There are none.', 'Builds the itinerary: Vancouver, 5 to 8 December.'], end: 'Done in 3 of 6 steps. The trip is still on.' },
    { who: 'Flight 08:00 and train 08:30, both to Munich', when: '12 October', extra: 'Two tickets for the same morning.', steps: ['Records the flight.', 'Records the train.', 'Finds the overlap: both leave before the other arrives.', 'Builds the itinerary and flags the clash for the traveller.'], end: 'Done in 4 of 6 steps, with the clash marked.' },
    { who: 'Train, London to Manchester', when: 'No date on the ticket', extra: 'Flexible ticket, 14:15 to 16:30.', steps: ['The date is missing, and it will not guess.'], end: 'Stopped after 1 step to ask: which day are you travelling?' }
  ];
  const who = $('#t-who'), when = $('#t-when'), extra = $('#t-extra'), out = $('#t-out'), num = $('#mid b'), go = $('#t-go'), ticket = $('#ticket'); let k = 0, id = 0;
  const show = i => { k = i; id++; busy(out, false); G.clear(1); num.textContent = '0'; const q = T[i]; who.textContent = q.who; when.textContent = q.when; extra.textContent = q.extra; ticket.className = q.cut ? 'bad' : ''; out.textContent = 'Give it to the agent and watch the wreath.'; go.textContent = 'Run the agent'; };
  pick($('#t-pick'), show);
  go.onclick = async () => {
    clear(go); show(k); busy(out, true); const me = id, q = T[k]; go.textContent = 'Run it again';
    for (let i = 0; i < q.steps.length; i++) { if (i) { await G.travel(1, 's' + i, .7); if (me !== id) return; } G.set(1, 's' + (i + 1), 1); num.textContent = i + 1; out.textContent = q.steps[i]; if (!i && q.cut) ticket.classList.add('cut'); await wait(1900); if (me !== id) return; }
    busy(out, false); out.textContent = q.end;
  };
}

// ---- 3. TrajectoryCoach: the same rules as the repository, with the 20 second pause shortened to 3.
{
  const WINDOW = 300, FLOOR = 5, RUNS = 3, QUIET = 3, COOL = 15, ev = []; let held = null, lastEdit = -9, spoke = -99, lastRun = -9;
  const box = $('#c-code'), out = $('#c-out'), dots = [...document.querySelectorAll('#c-dots i')], log = $('#c-log'), t = () => performance.now() / 1000;
  const say = (s, on) => { if (out.textContent !== s) out.textContent = s; out.classList.toggle('speaks', !!on); };
  const count = k => ev.filter(e => !k || e.k === k).length;
  const meter = () => { const n = Math.min(FLOOR, count()); dots.forEach((d, i) => d.classList.toggle('on', i < n)); if (t() - spoke > COOL) G.set(2, 'bud', n / FLOOR * .30); };
  const see = k => {
    const n = t(); while (ev.length && n - ev[0].t > WINDOW) ev.shift();
    if (k === 'edit' && n - lastEdit < .7) { lastEdit = n; return; }
    ev.push({ k, t: n }); if (k === 'edit') lastEdit = n; else lastRun = n; log.textContent = ev.slice(-5).map(e => e.k).join(', ');
    let q = null; const r = count('run');
    if (k === 'submit') q = 'You handed it in. What evidence would you use to check it is right, including an edge case?';
    else if (k === 'run' && r >= RUNS && count('edit')) q = `You have run this ${r} times. What are you checking, and what result would support it?`;
    if (n - spoke < COOL) say('It has just asked something, so it stays quiet while you think.');
    else if (count() < FLOOR) { held = null; say('Too little to go on. It stays quiet.'); }
    else if (q) { held = q; say('It has a question, but it is waiting for you to pause.'); }
    else if (!held) say('Watching. No reason to interrupt yet.');
    meter();
  };
  box.addEventListener('input', () => see('edit')); $('#c-run').onclick = () => { clear(box); see('run'); }; $('#c-sub').onclick = () => see('submit');
  setInterval(() => { const n = t(); if (held && n - Math.max(lastEdit, lastRun) > QUIET) { say(held, true); held = null; spoke = n; G.set(2, 'bud', 1); setTimeout(meter, COOL * 1000 + 100); } }, 250);
}

// ---- Skills filter
{
  const rows = [...document.querySelectorAll('#list li')], bar = $('#skills'), note = $('#s-note');
  const all = ['LangGraph', 'RAG', 'MCP', 'Python', 'FastAPI', 'TypeScript', 'React', 'Node.js', 'PostgreSQL', 'MongoDB', 'C++', 'n8n']; let cur = '';
  for (const s of all) {
    const b = document.createElement('button'); b.textContent = s; b.setAttribute('aria-pressed', 'false'); bar.append(b);
    b.onclick = () => { cur = cur === s ? '' : s; let n = 0; for (const r of rows) { const hit = !cur || r.dataset.s.split('|').includes(cur); r.classList.toggle('off', !hit); if (hit) n++; } [...bar.children].forEach(q => q.setAttribute('aria-pressed', q.textContent === cur)); note.textContent = cur ? `${n} ${n === 1 ? 'project uses' : 'projects use'} ${cur}.` : 'Pick a skill to see where I have used it.'; };
  }
}
}
