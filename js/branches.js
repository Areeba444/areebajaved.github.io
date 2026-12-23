// The work: each agent is grown as a plant whose shape is how that agent runs.
if (W.R) {
const { T, U, V, S, hex, rr, rnd, mat, inst, add, mix, FOG, NOISE, small } = W;
W.reseed(5);
const scene = new T.Scene(), cam = new T.PerspectiveCamera(36, 1, .1, 60), GAP = 30, MAX = 24;
const uOpen = { value: new Float32Array(MAX) }, uDry = { value: new Float32Array(MAX) };
const u = { uOpen, uDry, uCx: { value: 0 }, uTopC: { value: hex('#fff') }, uLowC: { value: hex('#fff') }, uNarrow: { value: 0 } };

const SKY = [['#ffd27a', '#ffeecb'], ['#7fcdea', '#e2f6ee'], ['#ffc2cf', '#fff1d0']].map(p => p.map(hex));
add(scene, new T.PlaneGeometry(2, 2), mat(`varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,.9999,1.);}`,
`varying vec2 v;uniform float uAsp,uT,uCx,uNarrow;uniform vec3 uTopC,uLowC;${NOISE}
vec3 layer(vec3 c,vec2 p,float s,float par,float soft,float dens){p=p*s+vec2(uCx*par,uT*.012*par);vec2 i=floor(p);for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 k=i+vec2(float(x),float(y));float h=h2(k+s);if(h>dens)continue;vec2 o=k+vec2(h2(k+3.),h2(k+7.));float r=.34+.42*h2(k+11.);float d=length(p-o)/r;float a=1.-smoothstep(1.-soft,1.,d);
 vec3 pc=mix(vec3(.55,.42,.82),vec3(.86,.77,.97),h2(k+5.));pc=mix(pc,vec3(1.),.25*smoothstep(.5,.95,d));c=mix(c,pc,a*.62);}return c;}
void main(){vec3 c=mix(uLowC,uTopC,smoothstep(.05,1.,v.y));vec2 p=vec2(v.x*uAsp,v.y);vec2 q=(v-vec2(.66,.55))*vec2(uAsp,1.);c=mix(c,vec3(1.),.42*exp(-dot(q,q)*5.));
 vec3 b=layer(c,p,2.1,.05,.55,.55);b=layer(b,p+4.,3.4,.09,.35,.42);
 float keep=uNarrow>.5?smoothstep(.62,.92,v.y):max(smoothstep(.66,1.,v.x),smoothstep(.72,1.,v.y)*smoothstep(.25,.7,v.x));gl_FragColor=vec4(mix(c,b,keep),1.);}`, { depthTest: false, depthWrite: false, u }), -10);

// A jacaranda flower: a closed bud that opens into a five-lobed trumpet.
const petalG = new T.PlaneGeometry(1, 1, small ? 30 : 50, 12);
const flowers = { a: [], b: [], c: [] };
const flower = (node, p, d, size, tint = rnd()) => { d.normalize(); flowers.a.push(p.x, p.y, p.z, size); flowers.b.push(d.x, d.y, d.z, node); flowers.c.push(tint, rnd() * 6.28, rnd(), 0); };
const cluster = (node, c, n, spread, size) => {
  for (let i = 0; i < n; i++) { const t = i * 2.4 + rnd() * .5, r = Math.sqrt((i + .4) / n), d = V(Math.cos(t) * r * 1.15, Math.sin(t) * r * 1.05 + .1, .9 - r * .55); flower(node, c.clone().addScaledVector(d, spread * .5), d, size * rr(.85, 1.15)); }
};
const flowerM = () => mat(`attribute vec4 a,b,c;uniform float uT,uAmp;uniform float uOpen[${MAX}];uniform float uDry[${MAX}];varying vec3 n,w;varying float vv,tint,op,dry,d,ang;
 vec3 shape(float t,float v,float o){float lb=pow(abs(cos(2.5*t)),.55);float lobes=mix(1.,.74+.42*lb,smoothstep(.62,1.,v)*o);float bud=.085*pow(max(sin(3.1416*min(1.,v*.94+.06)),0.),.7);float tube=.05+.055*smoothstep(0.,.55,v);float fl=tube+.30*pow(smoothstep(.52,1.,v),1.25)*lobes;
  float r=mix(bud,fl,o);float z=mix(v*.62,v*.60-.13*pow(smoothstep(.70,1.,v),2.)+.04*(lb-.6)*smoothstep(.75,1.,v),o);return vec3(cos(t)*r,sin(t)*r,z);}
 void main(){int i=int(b.w+.5);float o=0.,dr=0.;for(int k=0;k<${MAX};k++)if(k==i){o=uOpen[k];dr=uDry[k];}o=clamp(o*1.35-c.z*.35,0.,1.);op=o;dry=dr;float t=uv.x*6.28318,v=uv.y;vv=v;ang=t;tint=c.x;
  vec3 p=shape(t,v,o),pt=shape(t+.06,v,o)-p,pv=shape(t,min(v+.04,1.),o)-shape(t,min(v+.04,1.)-.04,o);vec3 nn=normalize(cross(pt,pv)+1e-5);
  vec3 D=normalize(b.xyz+uAmp*vec3(sin(uT*1.1+c.y),cos(uT*.9+c.y*2.),0.)*.05),X=normalize(cross(vec3(.13,.98,.1),D)),Y=cross(D,X);float s=a.w*mix(.62,1.,o)*(1.-.35*dr);
  float cr=cos(c.y),sr=sin(c.y);p.xy=vec2(cr*p.x-sr*p.y,sr*p.x+cr*p.y);nn.xy=vec2(cr*nn.x-sr*nn.y,sr*nn.x+cr*nn.y);
  w=a.xyz+(X*p.x+Y*p.y+D*p.z)*s;n=X*nn.x+Y*nn.y+D*nn.z;vec4 e=viewMatrix*vec4(w,1.);d=-e.z;gl_Position=projectionMatrix*e;}`,
`varying vec3 n,w;varying float vv,tint,op,dry,d,ang;${FOG}
 void main(){vec3 N=normalize(n);vec3 L=normalize(vec3(-.5,.7,.65));if(N.z<0.)N=-N;bool inside=gl_FrontFacing;float l=dot(N,L)*.5+.5;
  vec3 deep=mix(vec3(.38,.25,.66),vec3(.47,.29,.70),tint),lite=mix(vec3(.72,.60,.95),vec3(.84,.70,.97),tint);
  vec3 c=mix(deep,lite,smoothstep(.30,.95,l)*.75+.25*smoothstep(.6,1.,vv));
  float vein=.5+.5*cos(ang*30.);c=mix(c,deep,.16*vein*smoothstep(.55,.8,vv)*(1.-smoothstep(.9,1.,vv)));
  if(op>.2)c=mix(c,vec3(.98,.95,1.),smoothstep(.78,.60,vv)*smoothstep(.40,.56,vv)*.75*op);if(vv<.55&&op>.3)c=mix(c,vec3(.30,.18,.50),smoothstep(.55,.30,vv)*.55*op);
  vec3 bud=mix(vec3(.45,.55,.30),deep*1.15,smoothstep(.05,.55,vv));c=mix(mix(bud,bud*1.5,smoothstep(.4,1.,l)*.6),c,smoothstep(0.,.35,op));
  c+=.10*pow(max(dot(N,L),0.),6.);vec3 br=mix(vec3(.55,.36,.22),vec3(.78,.58,.36),l);c=mix(c,br,dry);gl_FragColor=vec4(c,1.);}`, { u, side: T.DoubleSide });

// Fern-like leaves along the wood
const fern = { a: [], b: [] };
const fernT = W.tex(256, 128, c => { c.strokeStyle = '#8a8a8a'; c.lineWidth = 3; c.beginPath(); c.moveTo(4, 64); c.quadraticCurveTo(120, 50, 250, 64); c.stroke(); for (let i = 0; i < 13; i++) for (const s of [-1, 1]) { const x = 18 + i * 17.5, l = 46 * Math.sin(Math.PI * (i + 1.6) / 15.5), g = 175 + (i % 3) * 30; c.save(); c.translate(x, 60 - 6 * Math.sin(i / 13 * 3)); c.rotate(s * 1.05); c.fillStyle = `rgb(${g},${g},${g})`; c.beginPath(); c.ellipse(l / 2, 0, l / 2, 6.2, 0, 0, 6.29); c.fill(); c.restore(); } });
const fernAt = (p, a, s) => { fern.a.push(p.x, p.y, p.z, s); fern.b.push(a, rnd(), rnd() * 6, 0); };

const B = W.bark(), wood = hex('#74503f');
const curve = (pts, r0, r1, n = 18) => { const c = new T.CatmullRomCurve3(pts, false, 'centripetal'); const out = []; for (let i = 0; i <= n; i++) out.push({ p: c.getPoint(i / n), r: mix(r0, r1, i / n) * (1 + .10 * Math.sin(i * 1.7)) }); W.tube(B, out, wood, 9); return c; };
const stages = [];

// 1. GigBid: a branch that forks into three checks, rejoins, loops back for edits and stops at a gate.
{
  const N = { scout: [-1.25, -1.95], analyst: [.02, -.98], risk: [.40, -1.92], fit: [.02, -2.86], decide: [1.72, -1.80], price: [3.05, -1.45], write: [3.62, -.25], verify: [2.28, .02], critic: [.98, .10], comply: [-.12, .98], gate: [.72, 2.0], send: [2.45, 2.12] };
  const ids = Object.keys(N), P = {}; ids.forEach(k => { P[k] = V(N[k][0], N[k][1], 0); });
  const E = {}, link = (a, b, r0, r1, bend = [0, 0]) => { const m = P[a].clone().lerp(P[b], .5).add(V(bend[0], bend[1], -.12)); E[a + '>' + b] = curve([P[a].clone(), m, P[b].clone()], r0, r1); };
  curve([V(-3.9, -8.5, -.8), V(-3.0, -5.6, -.5), V(-2.35, -3.9, -.3), V(-1.75, -2.75, -.1), P.scout.clone()], .30, .11, 30);
  link('scout', 'analyst', .085, .05, [-.12, .22]); link('scout', 'risk', .085, .05, [0, -.05]); link('scout', 'fit', .085, .05, [-.05, -.18]);
  link('analyst', 'decide', .045, .07, [.1, .22]); link('risk', 'decide', .045, .07, [0, -.05]); link('fit', 'decide', .045, .07, [.1, -.2]);
  link('decide', 'price', .085, .075, [0, -.2]); link('price', 'write', .075, .068, [.42, -.02]); link('write', 'verify', .066, .06, [0, .26]); link('verify', 'critic', .06, .054, [0, -.2]);
  link('critic', 'write', .024, .024, [0, .98]); link('critic', 'comply', .052, .046, [-.42, .0]); link('comply', 'gate', .046, .04, [-.18, .25]); link('gate', 'send', .038, .024, [0, .24]);
  const twig = [P.decide.clone(), V(2.0, -2.25, 0), V(2.55, -2.62, .1)]; E.skip = curve(twig, .045, .016);
  ids.forEach((k, i) => cluster(i, P[k], 6, .30, k === 'gate' ? .86 : .68));
  for (const k in E) if (k !== 'skip') for (let i = 0; i < 2; i++) { const t = rr(.3, .7), p = E[k].getPoint(t); fernAt(p, rr(-1, 1) + (rnd() < .5 ? 0 : 3.1), rr(.42, .62)); }
  stages.push({ ids, P, E, first: 0, look: [.75, -.28], size: [6.4, 6.5] });
}
// 2. Travel agent: a closed wreath with exactly six places, because the agent may take at most six steps.
{
  const o = V(GAP, 0, 0), ids = ['s1', 's2', 's3', 's4', 's5', 's6'], P = {}, E = {}, R0 = 1.92, c0 = V(1.45, -.05, 0);
  const at = a => V(o.x + c0.x + Math.sin(a) * R0, c0.y + Math.cos(a) * R0, 0);
  for (let j = 0; j < 3; j++) { const pts = []; for (let i = 0; i <= 36; i++) { const a = i / 36 * 6.2832, w = Math.sin(a * 5 + j * 2.1) * .085, p = at(a); p.addScaledVector(p.clone().sub(o).sub(c0).normalize(), w); p.z = Math.cos(a * 5 + j * 2.1) * .085; pts.push({ p, r: .052 - j * .008 }); } W.tube(B, pts, wood, 8); }
  ids.forEach((k, i) => { P[k] = at(i / 6 * 6.2832); cluster(12 + i, P[k], small ? 7 : 10, .46, .98); const n = (i + 1) % 6, pts = []; for (let q = 0; q <= 6; q++) pts.push(at((i + q / 6) / 6 * 6.2832)); E[k] = new T.CatmullRomCurve3(pts); });
  for (let i = 0; i < 30; i++) { const a = i / 30 * 6.2832 + .1, p = at(a); fernAt(p, Math.PI / 2 - a + (i % 2 ? .75 : 2.4), rr(.5, .74)); }
  stages.push({ ids, P, E, first: 12, look: [c0.x - .55, c0.y + .22], size: [5.8, 6.2], mid: c0.clone().add(o) });
}
// 3. TrajectoryCoach: one bud that stays shut until there is enough evidence to speak.
{
  const o = V(GAP * 2, 0, 0), top = V(o.x + 1.25, .1, .2), P = { bud: top }, E = {};
  E.stem = curve([V(o.x + 3.9, -4.2, -.4), V(o.x + 2.6, -2.6, -.2), V(o.x + 1.75, -1.5, 0), V(o.x + 1.35, -.55, .1), top.clone()], .16, .075, 26);
  flower(18, top.clone().add(V(-.02, -.02, 0)), V(-.30, .34, .72), 4.1, .55);
  for (const [x, y, d, s] of [[1.95, -1.75, V(.8, .5, .5), 1.0], [2.25, -2.0, V(.9, .1, .6), .85], [1.55, -1.05, V(-.9, .1, .5), .95], [3.0, -3.0, V(-.3, .8, .5), 1.1]]) flower(19, V(o.x + x, y, .05), d, s * 1.25);
  for (const [x, y, a, s] of [[1.42, -.7, .35, 1.25], [1.6, -1.2, 2.7, 1.35], [2.1, -2.0, .1, 1.5], [2.45, -2.45, 2.5, 1.5]]) fernAt(V(o.x + x, y, -.05), a, s);
  stages.push({ ids: ['bud'], P, E, first: 18, look: [.75, -.2], size: [5.2, 5.6] });
}
W.barkMesh(scene, B);
add(scene, inst(fern.a.length / 4, fern), mat(`attribute vec4 a,b;uniform float uT,uAmp;varying vec2 v;varying float k;void main(){v=uv;k=b.y;float r=b.x+uAmp*sin(uT*1.2+b.z)*.06;vec2 q=vec2(uv.x,(uv.y-.5)*.62)*a.w;vec4 e=viewMatrix*vec4(a.xyz+vec3(cos(r)*q.x-sin(r)*q.y,sin(r)*q.x+cos(r)*q.y,-.06+uv.x*.12),1.);gl_Position=projectionMatrix*e;}`,
`uniform sampler2D L;varying vec2 v;varying float k;void main(){vec4 t=texture2D(L,v);if(t.a<.5)discard;gl_FragColor=vec4(mix(vec3(.25,.45,.24),mix(vec3(.55,.74,.38),vec3(.66,.80,.44),k),(t.r-.5)*2.),1.);}`, { u: { L: { value: fernT } }, side: T.DoubleSide }), 1);
add(scene, inst(flowers.a.length / 4, flowers, petalG), flowerM(), 2);

// Sunlight that travels along the wood while an agent runs
const glowT = W.tex(128, 128, c => { const g = c.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.16, 'rgba(255,240,160,1)'); g.addColorStop(.3, 'rgba(255,200,40,.75)'); g.addColorStop(1, 'rgba(255,190,30,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); });
const sparks = Array.from({ length: 36 }, () => { const s = new T.Sprite(new T.SpriteMaterial({ map: glowT, transparent: true, depthTest: false, depthWrite: false })); s.renderOrder = 6; s.visible = false; scene.add(s); return s; });
let runs = [];

const open = new Float32Array(MAX), dry = new Float32Array(MAX); let x = 0, stage = 0; open[19] = 1;
W.branches = {
  scene, cam, stages,
  lay() { cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); },
  go(i) { stage = i; }, get stage() { return stage; },
  set(s, id, v, d = 0) { const q = stages[s], i = q.first + q.ids.indexOf(id); open[i] = v; dry[i] = d; },
  clear(s) { const q = stages[s]; q.ids.forEach((k, i) => { open[q.first + i] = 0; dry[q.first + i] = 0; }); runs = runs.filter(r => r.s !== s); },
  // Send light along an edge; resolves when it arrives.
  travel(s, edge, secs = .5) { return new Promise(done => runs.push({ s, c: stages[s].E[edge], t: 0, secs, done })); },
  screen(s, p) { const v = (p.isVector3 ? p : stages[s].P[p]).clone().project(cam); return [(v.x + 1) / 2 * innerWidth, (1 - v.y) / 2 * innerHeight]; },
  snap() { x = stage; uOpen.value.set(open); uDry.value.set(dry); },
  frame(t, dt) {
    const still = W.calm.matches, narrow = W.narrow(), a = innerWidth / innerHeight, e = 1 - Math.exp(-dt * 4);
    x += (stage - x) * (still ? 1 : e); if (Math.abs(stage - x) < .0005) x = stage;
    U.uFog.value.setRGB(1, 1, 1); U.uLit.value.setRGB(1, 1, 1); U.uNear.value = 40; U.uFar.value = 60; u.uNarrow.value = narrow ? 1 : 0; u.uCx.value = x * 6;
    const i = Math.min(1, Math.floor(x)), k = x - i, A = stages[i], C = stages[Math.min(2, i + 1)], lx = mix(A.look[0], C.look[0], k), ly = mix(A.look[1], C.look[1], k), sw = mix(A.size[0], C.size[0], k), sh = mix(A.size[1], C.size[1], k);
    u.uTopC.value.copy(SKY[i][0]).lerp(SKY[Math.min(2, i + 1)][0], k); u.uLowC.value.copy(SKY[i][1]).lerp(SKY[Math.min(2, i + 1)][1], k);
    // Fit the plant into the free part of the frame: right of the text, or above it on a phone.
    const tan = Math.tan(cam.fov * Math.PI / 360), fx = narrow ? .94 : .60, fy = narrow ? .43 : .90, D = Math.max(sw / (2 * tan * a * fx), sh / (2 * tan * fy)), hh = tan * D, hw = hh * a;
    const ox = narrow ? 0 : hw * .36, oy = narrow ? -hh * .50 : -hh * .02, cx = x * GAP + lx + .55 - ox + (narrow ? 0 : 0);
    cam.position.set(cx, ly + oy, D); cam.lookAt(cx, ly + oy, 0); cam.updateMatrixWorld();
    for (let j = 0; j < MAX; j++) { uOpen.value[j] += (open[j] - uOpen.value[j]) * (still ? 1 : 1 - Math.exp(-dt * 5)); uDry.value[j] += (dry[j] - uDry.value[j]) * (still ? 1 : 1 - Math.exp(-dt * 4)); }
    let n = 0; for (const r of runs) { r.t += dt / (still ? .05 : r.secs); for (let q = 0; q < 9 && n < sparks.length; q++) { const f = r.t - q * .045; if (f < 0 || f > 1) continue; const s = sparks[n++]; s.visible = true; r.c.getPoint(f, s.position); s.position.z += .2; s.scale.setScalar((q ? .30 : .62) * (1 - q * .07)); s.material.opacity = q ? .6 - q * .06 : 1; } if (r.t >= 1) r.done(); }
    runs = runs.filter(r => r.t < 1); for (; n < sparks.length; n++) sparks[n].visible = false;
  }
};
}
