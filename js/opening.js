// The opening: one tree. Wherever the cursor passes, autumn leaves blow off and jacaranda opens.
if (W.R) {
const { T, U, V, S, hex, rr, rnd, mat, inst, add, mix, FOG, NOISE, small } = W;
W.reseed(23);
const scene = new T.Scene(), cam = new T.PerspectiveCamera(36, 1, .1, 120);

// How far each part of the tree has turned, painted by the cursor and spreading on its own.
const GX = 56, GY = 40, X0 = -5, X1 = 8.5, Y0 = .8, Y1 = 9.2;
const field = new Float32Array(GX * GY), bytes = new Uint8Array(GX * GY * 4), fieldT = new T.DataTexture(bytes, GX, GY, T.RGBAFormat);
fieldT.magFilter = fieldT.minFilter = T.LinearFilter; fieldT.needsUpdate = true;
const u = { uF: { value: fieldT }, uAll: { value: 0 }, L: { value: W.leafT }, uSun: { value: new T.Vector2(.30, .70) }, uPan: { value: 0 } };
const FIELD = `uniform sampler2D uF;float turned(vec2 p,float th){float f=texture2D(uF,(p-vec2(${X0.toFixed(1)},${Y0.toFixed(1)}))/vec2(${(X1 - X0).toFixed(1)},${(Y1 - Y0).toFixed(1)})).r;return clamp((f*1.6-th*.6),0.,1.);}`;

// Sky: a clear blue October over orange leaves, warming to gold behind purple ones.
add(scene, new T.PlaneGeometry(2, 2), mat(`varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,.9999,1.);}`,
`varying vec2 v;uniform vec2 uSun;uniform float uAsp,uT,uAll,uPan;${NOISE}
float ridge(float x,float f,float s){return fb(vec2(x*f+s,s*3.))*.7+ns(vec2(x*f*3.+s,1.))*.18+ns(vec2(x*f*9.+s,4.))*.05;}
void main(){float y=v.y-uPan;
 float h1=smoothstep(0.,.5,uAll),h2x=smoothstep(.5,1.,uAll);vec3 top=mix(mix(vec3(.25,.62,.84),vec3(.80,.68,.90),h1),vec3(.98,.76,.38),h2x),low=mix(mix(vec3(.80,.93,.95),vec3(1.,.88,.86),h1),vec3(1.,.93,.76),h2x);
 vec3 c=mix(low,top,smoothstep(.26,1.05,y));
 vec2 p=vec2((v.x-uSun.x)*uAsp,y-uSun.y);float d=length(p);
 c=mix(c,vec3(1.,.97,.86),exp(-d*d*5.)*.55);
 vec2 q=vec2(v.x*uAsp*2.1+uT*.006,y*4.2+3.);float puff=fb(q)*.62+ns(q*7.)*.16+ns(q*14.)*.09+ns(q*3.1+5.)*.13;float under=fb(q+vec2(.05,-.16))*.62+ns(q*7.+vec2(.3,-1.))*.16+ns(q*3.1+5.)*.13+.045;
 float cl=smoothstep(.535,.60,puff)*smoothstep(.34,.55,y);c=mix(c,mix(mix(low,top,.28),vec3(1.,.99,.96),smoothstep(-.05,.13,puff-under+.05)),cl*mix(.92,.6,uAll));
 float x=v.x*uAsp;vec3 hill=mix(vec3(.33,.52,.60),vec3(.67,.50,.66),uAll);
 float a=.265+ridge(x,1.3,2.)*.20;c=mix(c,mix(hill,low,.52),smoothstep(.003,-.003,y-a));
 float b=.250+ridge(x,1.9,9.)*.135;c=mix(c,mix(hill,low,.22)*(.95+.09*ns(vec2(x*26.,y*46.))),smoothstep(.003,-.003,y-b));
 c=mix(c,low,smoothstep(.36,.24,y)*.7);gl_FragColor=vec4(c,1.);}`, { depthTest: false, depthWrite: false, u }), -10);

// Ground: a low rise with the tree on it
const lift = (x, z) => -.055 * Math.pow(Math.max(0, Math.hypot(x - 2.2, z * .8) - 1.2), 1.35) * .6;
{
  const g = new T.PlaneGeometry(70, 60, 90, 80); g.rotateX(-Math.PI / 2); g.translate(0, 0, -14);
  const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, lift(p.getX(i), p.getZ(i)));
  add(scene, g, mat(`varying vec3 w;varying float d;void main(){w=position;vec4 e=viewMatrix*vec4(w,1.);d=-e.z;gl_Position=projectionMatrix*e;}`,
  `varying vec3 w;varying float d;uniform float uAll,uT;${FOG}${NOISE}
  void main(){vec2 p=w.xz;vec3 A=mix(vec3(.80,.58,.22),vec3(.93,.72,.30),ns(p*.6)),B=mix(vec3(.42,.62,.30),vec3(.60,.76,.38),ns(p*.6));
  float k=smoothstep(0.,1.,clamp(uAll*1.5-ns(p*.8)*.5,0.,1.));vec3 c=mix(A,B,k);c*=.84+.22*fb(p*vec2(2.4,1.8));
  vec2 q=(p-vec2(2.2,.2))*vec2(.62,.95);float r=length(q);
  float sh=smoothstep(3.6,.6,r)*(.45+.75*smoothstep(.40,.62,fb(p*1.5+vec2(uT*.02,0.))));c*=1.-.46*clamp(sh,0.,1.)*vec3(.9,1.,.8);
  vec3 lit=mix(mix(vec3(.93,.42,.10),vec3(1.,.70,.20),ns(p*4.)),mix(vec3(.62,.49,.82),vec3(.80,.70,.94),ns(p*4.)),k);
  c=mix(c,lit*(1.-.32*sh),smoothstep(4.4,.8,r)*smoothstep(.36,.62,fb(p*2.3+9.))*.85);
  gl_FragColor=vec4(haze(c,d),1.);}`, { u }), 0);
}

// The tree: a leaning trunk that forks until the twigs can hold blossom
const B = W.bark(), tips = [], barkC = hex('#6a4636');
const grow = (p, dir, len, r, depth) => {
  const pts = [{ p: p.clone(), r }], bend = V(rr(-.35, .35), rr(-.05, .3), rr(-.35, .35)); let q = p.clone(), d = dir.clone(), R1 = r;
  const n = depth < 1 ? 6 : 5, end = r * (depth < 1 ? .80 : .60);
  for (let i = 1; i <= n; i++) { d.addScaledVector(bend, .22).normalize(); q = q.clone().addScaledVector(d, len / n); R1 = mix(r, end, i / n); pts.push({ p: q, r: R1 }); }
  if (depth === 0) { pts[0].r = r * 1.9; pts[1].r = r * 1.18; pts[2].r = r * 1.02; } else pts[0].r = r * 1.45;
  W.tube(B, pts, barkC, depth < 2 ? 12 : 7);
  if (depth >= 2) tips.push({ p: q, s: depth });
  if (depth >= 4) return;
  const kids = depth === 0 ? 5 : depth === 1 ? 3 : 2, a0 = rnd() * 6.28;
  for (let k = 0; k < kids; k++) {
    const a = a0 + k / kids * 6.283 + rr(-.35, .35), out = depth === 0 ? rr(1.15, 1.9) : rr(.7, 1.15);
    const e = V(Math.cos(a) * out, 1 - .12 * depth - (depth === 0 ? .15 : 0), Math.sin(a) * out * .75).normalize().lerp(d, .30).normalize();
    grow(q.clone().addScaledVector(d, depth ? -.10 : -.22 - k * .05), e, len * (depth === 0 ? 1.06 : .70) * rr(.85, 1.15), R1 * (depth === 0 ? .60 : .66), depth + 1);
  }
};
grow(V(2.45, -.12, 0), V(-.05, 1, 0).normalize(), 2.1, .30, 0);
W.barkMesh(scene, B);

{
  const A = { a: [], b: [], c1: [], c2: [], c3: [], c4: [] }, sun = V(-.62, .72, .42).normalize(), per = small ? 34 : 62, mid = V(2.1, 4.6, 0);
  const pals = [W.PAL.autumn, W.PAL.spring].map(P => P.map(c => c.map(hex)));
  for (const tip of tips) {
    const R0 = (tip.s > 3 ? .95 : .8) * rr(.85, 1.2), i1 = Math.floor(rnd() * 4), i2 = Math.floor(rnd() * 4);
    for (let i = 0; i < per; i++) {
      const y = rnd() * 2 - 1, t = rnd() * 6.283, h = Math.sqrt(1 - y * y), n = V(h * Math.cos(t), y, h * Math.sin(t)), R1 = R0 * Math.pow(rnd(), .33);
      const p = V(tip.p.x + n.x * R1 * 1.2, tip.p.y + .12 + n.y * R1 * .74, tip.p.z + n.z * R1), g = p.clone().sub(mid); g.y *= 1.5; g.normalize();
      A.a.push(p.x, p.y, p.z, rr(.38, .66) * (small ? 1.25 : 1));
      A.b.push(rnd() * 6.28, .02 + .34 * (n.dot(sun) * .5 + .5) + .42 * (g.dot(sun) * .5 + .5) + rr(-.09, .09), rnd(), 0);
      const a = pals[0][i1], b = pals[1][i2]; A.c1.push(a[0].r, a[0].g, a[0].b); A.c2.push(a[1].r, a[1].g, a[1].b); A.c3.push(b[0].r, b[0].g, b[0].b); A.c4.push(b[1].r, b[1].g, b[1].b);
    }
  }
  add(scene, inst(A.a.length / 4, A), mat(`attribute vec4 a,b;attribute vec3 c1,c2,c3,c4;uniform float uT,uAmp,uGust;varying vec2 v;varying vec3 lo,hi;varying float sh,d,at;${FIELD}
  void main(){v=uv;sh=b.y;vec3 p=a.xyz;float s=turned(p.xy,b.z),w=uT*1.1+p.x*.7+p.z*.5;at=step(.5,s);lo=mix(c1,c3,at);hi=mix(c2,c4,at);
   float size=a.w*mix(1.-smoothstep(.12,.5,s),smoothstep(.5,.92,s)*1.04,at);
   p.x+=uAmp*(sin(w)*.035+uGust*.14*sin(w*2.+p.y))*smoothstep(2.,6.,p.y);p.y+=uAmp*sin(w*1.3+b.x)*.022;
   vec4 e=viewMatrix*vec4(p,1.);float r=b.x+uAmp*sin(w*1.7+b.x*9.)*.09+s*2.;vec2 q=position.xy*size;e.xy+=vec2(cos(r)*q.x-sin(r)*q.y,sin(r)*q.x+cos(r)*q.y);d=-e.z;gl_Position=projectionMatrix*e;}`,
  `uniform sampler2D L;varying vec2 v;varying vec3 lo,hi;varying float sh,d,at;${FOG}
  void main(){vec4 t=texture2D(L,vec2((v.x+at)*.5,v.y));if(t.a<.45||d<.5)discard;float k=clamp(sh+(t.r-.80)*.8,0.,1.);vec3 c=mix(lo,hi,k);c+=smoothstep(.80,1.,k)*mix(vec3(.13,.11,.03),vec3(.10),at);gl_FragColor=vec4(haze(c,d),1.);}`, { u }), 1);
  W.treeCards = A.a.length / 4;
}

// Smaller trees along the foot of the hills, turning as the big one does
{
  const A = { a: [], b: [] }, tb = W.bark(), bc = hex('#7d6458');
  for (let i = 0; i < 26; i++) {
    const x = -17 + i * 1.42 + rr(-.5, .5), z = rr(-21, -13), y = lift(x, z) - .1, h = rr(1.3, 2.3), th = rnd();
    W.tube(tb, [{ p: V(x, y, z), r: .1 }, { p: V(x + rr(-.1, .1), y + h, z), r: .05 }], bc, 5);
    for (let k = 0; k < 26; k++) { const t = rnd() * 6.28, q = Math.sqrt(rnd()), oy = rr(-.55, .65); A.a.push(x + Math.cos(t) * q * 1.05, y + h + .45 + oy, z + Math.sin(t) * q, rr(.75, 1.25)); A.b.push(rnd() * 6.28, .38 + oy * .42 - Math.cos(t) * q * .12, th * .85, rnd()); }
  }
  W.barkMesh(scene, tb);
  add(scene, inst(A.a.length / 4, A), mat(`attribute vec4 a,b;uniform float uAll;varying vec2 v;varying float sh,d,at,k;void main(){v=uv;sh=b.y;k=b.w;float s=clamp(uAll*1.8-b.z*.8,0.,1.);at=step(.5,s);vec4 e=viewMatrix*vec4(a.xyz,1.);vec2 q=position.xy*a.w*(1.-.9*smoothstep(.34,.5,s)*(1.-smoothstep(.5,.72,s)));e.xy+=vec2(cos(b.x)*q.x-sin(b.x)*q.y,sin(b.x)*q.x+cos(b.x)*q.y);d=-e.z;gl_Position=projectionMatrix*e;}`,
  `uniform sampler2D L;varying vec2 v;varying float sh,d,at,k;${FOG}void main(){vec4 t=texture2D(L,vec2((v.x+at)*.5,v.y));if(t.a<.45)discard;float q=clamp(sh+(t.r-.8)*.8,0.,1.);vec3 c=mix(mix(vec3(.70,.24,.07),mix(vec3(.98,.62,.18),vec3(1.,.78,.32),k),q),mix(vec3(.46,.36,.70),mix(vec3(.80,.71,.95),vec3(.90,.80,.96),k),q),at);gl_FragColor=vec4(haze(c,d),1.);}`, { u }), 1);
}

// Leaves already on the grass, and the grass itself
{
  const n = small ? 700 : 1700, A = { a: [], b: [] };
  for (let i = 0; i < n; i++) { const r = Math.sqrt(rnd()) * 6.4 + .3, t = rnd() * 6.283, x = 2.2 + Math.cos(t) * r * 1.25, z = Math.sin(t) * r * .95 + .6; A.a.push(x, lift(x, z) + .03, z, rr(.06, .13)); A.b.push(rnd() * 6.28, rnd(), rnd(), rr(-.5, .5)); }
  add(scene, inst(n, A), mat(`attribute vec4 a,b;uniform float uAll;varying vec2 v;varying vec3 c;varying float d,at;void main(){v=uv*2.-1.;at=step(b.z,uAll*1.1-.05);c=at>.5?mix(vec3(.53,.42,.78),vec3(.82,.72,.96),b.y):mix(vec3(.78,.26,.06),vec3(1.,.72,.22),b.y);
   vec2 q=position.xy*a.w;vec3 p=a.xyz+vec3(cos(b.x)*q.x-sin(b.x)*q.y,(q.x+q.y)*b.w,sin(b.x)*q.x+cos(b.x)*q.y);vec4 e=viewMatrix*vec4(p,1.);d=-e.z;gl_Position=projectionMatrix*e;}`,
  `varying vec2 v;varying vec3 c;varying float d,at;${FOG}void main(){float r=at>.5?length(v)-.62-.28*abs(cos(atan(v.y,v.x)*2.5)):abs(v.y)-.55*(1.-v.x*v.x);if(r>0.)discard;gl_FragColor=vec4(haze(c*(.88+.15*v.x),d),1.);}`, { u, side: T.DoubleSide }), 1);

  const m = small ? 1500 : 3800, L = []; for (let i = 0; i < m; i++) { const z = mix(6.5, -16, Math.pow(rnd(), 1.5)); L.push([rr(-1, 1) * (6 + (7 - z) * .75) + .4, z]); } L.sort((a, b) => a[1] - b[1]);
  const G = { a: [], b: [] }, ca = ['#b98330', '#dca544', '#c98a3a'].map(hex), cb = ['#5f9145', '#86b558', '#74a35c'].map(hex);
  for (const [x, z] of L) { G.a.push(x, lift(x, z) - .02, z, rr(.28, .56)); G.b.push(Math.floor(rnd() * 3), rnd(), rnd() < .5 ? -1 : 1, rr(.9, 1.12)); }
  add(scene, inst(m, G), mat(`attribute vec4 a,b;uniform float uT,uAmp,uGust,uAll;varying vec2 v;varying vec3 c;varying float d;void main(){v=vec2(b.z>0.?uv.x:1.-uv.x,uv.y);float k=smoothstep(0.,1.,clamp(uAll*1.6-b.y*.6,0.,1.));
   vec3 A=b.x<.5?vec3(${ca[0].toArray()}):b.x<1.5?vec3(${ca[1].toArray()}):vec3(${ca[2].toArray()}),B=b.x<.5?vec3(${cb[0].toArray()}):b.x<1.5?vec3(${cb[1].toArray()}):vec3(${cb[2].toArray()});c=mix(A,B,k)*b.w;
   vec4 e=viewMatrix*vec4(a.x+uAmp*uv.y*uv.y*(sin(uT*1.5+a.x*1.3+a.z)*.045+uGust*.10),a.y+(position.y+.5)*a.w*.55,a.z,1.);e.x+=position.x*a.w;d=-e.z;gl_Position=projectionMatrix*e;}`,
  `uniform sampler2D G;varying vec2 v;varying vec3 c;varying float d;${FOG}void main(){vec4 t=texture2D(G,v);if(t.a<.5||d<1.2)discard;gl_FragColor=vec4(haze(c*(.62+.52*t.r*smoothstep(-.1,.8,v.y)),d),1.);}`, { u: { ...u, G: { value: W.grassT } } }), 1);
}

// Daisies come up once the grass turns green
{
  const n = small ? 90 : 240, D = { a: [], b: [] }; for (let i = 0; i < n; i++) { const z = mix(6, -9, Math.pow(rnd(), 1.3)), x = rr(-1, 1) * (5 + (7 - z) * .7) + .4; D.a.push(x, lift(x, z), z, rr(.16, .30)); D.b.push(rnd(), rnd() * 6, 0, 0); }
  const dT = W.tex(64, 128, c => { c.strokeStyle = '#5d8f3e'; c.lineWidth = 4; c.beginPath(); c.moveTo(32, 128); c.quadraticCurveTo(38, 80, 32, 34); c.stroke(); c.translate(32, 32); c.fillStyle = '#fff'; for (let i = 0; i < 12; i++) { c.rotate(.5236); c.beginPath(); c.ellipse(17, 0, 12, 4.6, 0, 0, 6.29); c.fill(); } c.fillStyle = '#ffc629'; c.beginPath(); c.arc(0, 0, 8.5, 0, 6.29); c.fill(); });
  add(scene, inst(n, D), mat(`attribute vec4 a,b;uniform float uT,uAmp,uAll;varying vec2 v;varying float d;void main(){v=uv;float g=smoothstep(b.x*.6+.2,b.x*.6+.4,uAll)*a.w;vec4 e=viewMatrix*vec4(a.x+uAmp*uv.y*sin(uT*1.4+b.y)*.02,a.y+(position.y+.5)*g*2.,a.z,1.);e.x+=position.x*g;d=-e.z;gl_Position=projectionMatrix*e;}`,
  `uniform sampler2D D;varying vec2 v;varying float d;${FOG}void main(){vec4 t=texture2D(D,v);if(t.a<.5||d<1.5)discard;gl_FragColor=vec4(haze(t.rgb,d),1.);}`, { u: { ...u, D: { value: dT } } }), 1);
}

// Leaves that the cursor knocks loose
const N = small ? 160 : 420, fa = new Float32Array(N * 4), fb = new Float32Array(N * 4), P = [];
for (let i = 0; i < N; i++) P.push({ x: 0, y: -99, z: 0, vx: 0, vy: 0, vz: 0, r: 0, vr: 0, life: 0, s: .1, k: 0, at: 0 });
const fly = inst(N, { a: fa, b: fb }), flyA = fly.attributes.a, flyB = fly.attributes.b; let next = 0;
add(scene, fly, mat(`attribute vec4 a,b;varying vec2 v;varying vec3 c;varying float d,at;void main(){v=uv*2.-1.;at=b.z;c=at>.5?mix(vec3(.58,.45,.84),vec3(.88,.79,.98),b.y):mix(vec3(.86,.30,.07),vec3(1.,.76,.26),b.y);vec4 e=viewMatrix*vec4(a.xyz,1.);d=-e.z;
 vec2 q=position.xy*a.w;q.y*=.3+.7*abs(cos(b.x*1.7));e.xy+=vec2(cos(b.x)*q.x-sin(b.x)*q.y,sin(b.x)*q.x+cos(b.x)*q.y);gl_Position=projectionMatrix*e;}`,
`varying vec2 v;varying vec3 c;varying float d,at;${FOG}void main(){float r=at>.5?length(v)-.62-.28*abs(cos(atan(v.y,v.x)*2.5)):abs(v.y)-.55*(1.-v.x*v.x);if(r>0.)discard;gl_FragColor=vec4(haze(c*(.92+.12*v.x),d),1.);}`, { side: T.DoubleSide }), 3);
const loose = (x, y, vx, vy, at) => { const q = P[next = (next + 1) % N]; Object.assign(q, { x, y, z: Math.random() * 2.4 - .4, vx: vx + (Math.random() - .5) * 1.6, vy: vy + Math.random() * 1.2, vz: Math.random() * 1.1, r: Math.random() * 6, vr: (Math.random() - .5) * 7, life: 5 + Math.random() * 3, s: .10 + Math.random() * .10, k: Math.random(), at }); };

// Her name stands behind the leaves
const nameC = document.createElement('canvas'), nameT = new T.CanvasTexture(nameC); nameC.width = 2048; nameC.height = 1024;
const nameM = new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ map: nameT, transparent: true, depthWrite: false })); nameM.renderOrder = -1; scene.add(nameM);
const drawName = () => {
  const c = nameC.getContext('2d'); c.clearRect(0, 0, 2048, 1024); c.fillStyle = '#35184a'; c.textBaseline = 'alphabetic'; c.font = '700 520px Kalnia, Georgia, serif';
  const w = c.measureText('Areeba').width, k = 1960 / w; c.save(); c.scale(k, k); c.fillText('Areeba', 6, 470 / k); c.fillText('Javed', 6, 930 / k); c.restore(); nameT.needsUpdate = true;
};
drawName(); if (document.fonts) document.fonts.load('700 100px Kalnia').then(drawName);

// Air: a few leaves always falling
let aimTurn = 1, last = null, all = 0, touched = false, drift = 0;
const at = (x, y) => { const i = Math.round((x - X0) / (X1 - X0) * GX - .5), j = Math.round((y - Y0) / (Y1 - Y0) * GY - .5); return i < 0 || j < 0 || i >= GX || j >= GY ? -1 : j * GX + i; };
const ray = new T.Vector3();
const paint = (cx, cy, power = 1) => {
  ray.set(cx / innerWidth * 2 - 1, 1 - cy / innerHeight * 2, .5).unproject(cam).sub(cam.position); const k = -cam.position.z / ray.z, x = cam.position.x + ray.x * k, y = cam.position.y + ray.y * k;
  const vx = last ? Math.max(-6, Math.min(6, (x - last.x) * 14)) : 0, vy = last ? Math.max(-4, Math.min(4, (y - last.y) * 14)) : 0;
  const steps = last ? Math.min(8, Math.ceil(Math.hypot(x - last.x, y - last.y) / .4)) : 1;
  for (let s = 1; s <= steps; s++) stamp(last ? mix(last.x, x, s / steps) : x, last ? mix(last.y, y, s / steps) : y, vx, vy, power);
  last = { x, y };
};
const stamp = (x, y, vx, vy, power) => {
  const rx = 1.15, cw = (X1 - X0) / GX, ch = (Y1 - Y0) / GY;
  for (let j = Math.floor((y - rx - Y0) / ch); j <= (y + rx - Y0) / ch; j++) for (let i = Math.floor((x - rx - X0) / cw); i <= (x + rx - X0) / cw; i++) {
    if (i < 0 || j < 0 || i >= GX || j >= GY) continue; const gx = X0 + (i + .5) * cw, gy = Y0 + (j + .5) * ch, f = 1 - Math.hypot(gx - x, gy - y) / rx; if (f <= 0) continue;
    const o = j * GX + i, was = field[o], to = was + (aimTurn - was) * Math.min(1, f * .55 * power); field[o] = to;
    if (mask[o] && Math.abs(to - was) > .05 && Math.random() < .42) { loose(gx, gy, vx * .5, vy * .3, aimTurn ? 0 : 1); touched = true; }
  }
};
const mask = new Uint8Array(GX * GY); let count = 0;
for (const t of tips) for (let j = -3; j <= 3; j++) for (let i = -4; i <= 4; i++) { const o = at(t.p.x + i * .24, t.p.y + j * .21); if (o >= 0 && !mask[o]) { mask[o] = 1; count++; } }

const spread = (dt, force) => {
  let sum = 0;
  for (let j = 0; j < GY; j++) for (let i = 0; i < GX; i++) {
    const o = j * GX + i; let v = field[o];
    if (touched || force) {
      const l = field[i ? o - 1 : o], r = field[i < GX - 1 ? o + 1 : o], d = field[j ? o - GX : o], q = field[j < GY - 1 ? o + GX : o], m = (l + r + d + q) / 4;
      v += (m - v) * Math.min(.5, dt * 1.6); v += (aimTurn - v) * dt * (aimTurn ? S(.16, .7, v) : S(.16, .7, 1 - v)) * .75; if (force) v += (force - v) * Math.min(1, dt * 1.8) * (v < force ? 1 : 0);
    }
    field[o] = v; bytes[o * 4] = Math.max(0, Math.min(255, v * 255)); bytes[o * 4 + 3] = 255; if (mask[o]) sum += v;
  }
  all = sum / count; fieldT.needsUpdate = true;
  if (aimTurn && all > .985) aimTurn = 0, touched = false; else if (!aimTurn && all < .015) aimTurn = 1, touched = false;
};

const lay = () => {
  const narrow = W.narrow(), a = innerWidth / innerHeight; cam.aspect = a; cam.fov = narrow ? 44 : 36; cam.updateProjectionMatrix();
};
W.opening = {
  scene, cam, lay, paint, lift() { last = null; },
  // One stroke along the right side of the tree, so it starts to turn even before anyone touches it.
  sweep(k) { const q = V(6.6 - k * 1.7, 5.3 - k * 1.5, 0).project(cam); paint((q.x + 1) / 2 * innerWidth, (1 - q.y) / 2 * innerHeight, .8); },
  set(v) { field.fill(v); touched = v > 0 && v < 1; },
  frame(t, dt, p) {
    const narrow = W.narrow(), still = W.calm.matches, a = innerWidth / innerHeight;
    U.uFog.value.setRGB(mix(.86, 1, all), mix(.93, .91, all), mix(.93, .80, all)); U.uLit.value.setRGB(1, mix(.97, .98, all), mix(.92, 1, all)); U.uNear.value = 13; U.uFar.value = 46;
    // Scrolling lifts the camera into the leaves.
    const k = still ? 0 : S(0, 1, p), cx = narrow ? 2.15 : .1, cz = narrow ? 22 : 11.6, cy = narrow ? 3.2 : 2.15, ly = narrow ? 2.7 : 3.05;
    cam.position.set(mix(cx, 1.6, k), mix(cy, 4.9, k), mix(cz, 4.6, k)); cam.lookAt(mix(cx, 1.6, k), mix(ly, 5.1, k), 0); cam.updateMatrixWorld();
    spread(dt, p > .02 ? S(.02, .55, p) : 0); u.uAll.value += (S(.12, .9, all) - u.uAll.value) * (dt ? Math.min(1, dt * 2.5) : 1);
    // Name: fixed to the lower left of the frame, just behind the canopy
    const z = -.9, dist = cz - z, hh = Math.tan(cam.fov * Math.PI / 360) * dist, hw = hh * a, w = narrow ? Math.min(hw * 1.18, hh * .66) : Math.min(hw * .84, hh * 1.26), h = w / 2;
    nameM.scale.set(w, h, 1); nameM.position.set(cx - hw + w / 2 + hw * .11, narrow ? ly + hh * .83 - h / 2 : ly + hh * .22, z);
    W.her.group.position.set(narrow ? 4.0 : 3.45, lift(3.2, 2.4) - .02, narrow ? 3.4 : 2.3); W.her.group.scale.setScalar(narrow ? 1.6 : 1.2); if (W.her.group.parent !== scene) scene.add(W.her.group);
    // Loose leaves
    drift += dt; if (!still && drift > .22) { drift = 0; const tip = tips[Math.floor(Math.random() * tips.length)].p, o = at(tip.x, tip.y); loose(tip.x, tip.y, .3 + U.uGust.value * 2, -.4, o >= 0 && field[o] > .5 ? 1 : 0); }
    for (let i = 0; i < N; i++) {
      const q = P[i]; if (q.life > 0) {
        q.life -= dt; q.vx += (.35 + U.uGust.value * 2.2 - q.vx) * dt * 1.1 + Math.sin(t * 2.3 + i) * dt * 1.4; q.vy += (-.85 - q.vy) * dt * 1.6; q.vz *= 1 - dt; q.x += q.vx * dt; q.y += q.vy * dt; q.z += q.vz * dt; q.r += q.vr * dt * .6; const g = lift(q.x, q.z) + .04; if (q.y < g) { q.y = g; q.vx = q.vy = q.vr = 0; }
      }
      const e = q.life > 0 ? Math.min(1, q.life) : 0; fa.set([q.x, q.y, q.z, q.s * e], i * 4); fb.set([q.r, q.k, q.at, 0], i * 4);
    }
    flyA.needsUpdate = flyB.needsUpdate = true;
  },
  get turned() { return all; }
};
}
