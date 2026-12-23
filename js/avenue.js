// Experience: one road with autumn on the left and jacaranda on the right.
if (W.R) {
const { T, U, V, S, hex, rr, rnd, mat, inst, add, mix, FOG, NOISE, small } = W;
W.reseed(77);
const scene = new T.Scene(), cam = new T.PerspectiveCamera(40, 1, .1, 120), u = { L: { value: W.leafT } };
add(scene, new T.PlaneGeometry(2, 2), mat(`varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,.9999,1.);}`,
`varying vec2 v;uniform float uAsp,uT;${NOISE}void main(){vec2 p=vec2((v.x-.5)*uAsp,v.y-.42);vec3 c=mix(vec3(1.,.95,.78),vec3(.45,.76,.90),smoothstep(.0,.62,length(p*vec2(.8,1.))));
 float q=fb(vec2(v.x*uAsp*2.1+uT*.006,v.y*4.4));c=mix(c,vec3(1.,.99,.95),smoothstep(.52,.62,q)*smoothstep(.45,.7,v.y)*.8);gl_FragColor=vec4(c,1.);}`, { depthTest: false, depthWrite: false }), -10);
{
  const g = new T.PlaneGeometry(90, 120); g.rotateX(-Math.PI / 2); g.translate(0, 0, -50);
  add(scene, g, mat(`varying vec3 w;varying float d;void main(){w=position;vec4 e=viewMatrix*vec4(w,1.);d=-e.z;gl_Position=projectionMatrix*e;}`,
  `varying vec3 w;varying float d;uniform float uT;${FOG}${NOISE}void main(){vec2 p=w.xz;float side=smoothstep(-.35,.35,p.x+(ns(p*1.2)-.5)*.9);
   vec3 g=mix(mix(vec3(.80,.55,.20),vec3(.94,.70,.28),ns(p*.6)),mix(vec3(.42,.62,.30),vec3(.60,.77,.38),ns(p*.6)),side);g*=.82+.2*fb(p*vec2(2.4,1.4));
   vec3 r=mix(vec3(.94,.76,.55),vec3(.90,.84,.88),side)*(.93+.1*fb(p*vec2(1.6,.9)));float e=abs(p.x)+(ns(vec2(p.y*.8,p.x))-.5)*.34;float k=smoothstep(1.92,1.66,e);vec3 c=mix(g,r,k);
   vec3 drop=mix(mix(vec3(.93,.42,.10),vec3(1.,.70,.20),ns(p*4.)),mix(vec3(.62,.49,.84),vec3(.82,.72,.95),ns(p*4.)),side);c=mix(c,drop,smoothstep(.40,.66,fb(p*vec2(1.1,.7)+3.))*smoothstep(.5,2.2,abs(p.x))*(1.-smoothstep(5.,10.,abs(p.x)))*.85);
   c*=1.-.24*smoothstep(.44,.66,fb(p*vec2(.55,.9)+4.+uT*.02));gl_FragColor=vec4(haze(c,d),1.);}`), 0);
}
const SUN = V(-.2, .85, .5).normalize(), A = { a: [], b: [], c1: [], c2: [] }, B = W.bark();
const tree = (x, z, kind, s) => {
  const col = hex(kind ? '#6e5450' : '#6b4632'), side = x < 0 ? 1 : -1, pal = W.PAL[kind ? 'spring' : 'autumn'], ends = [];
  let p = V(x, -.1, z); const trunk = [{ p, r: .32 * s }]; for (let i = 0; i < 4; i++) { p = p.clone().add(V(side * rr(-.02, .16) * s, rr(.6, .78) * s, rr(-.1, .1))); trunk.push({ p, r: (.24 - i * .025) * s }); } W.tube(B, trunk, col, 9);
  for (let i = 0; i < 6; i++) { const an = i / 6 * 6.28 + rr(-.3, .3), out = rr(1, 1.8) * s, q = p.clone().add(V(Math.cos(an) * out + side * .5 * s, rr(1, 1.9) * s, Math.sin(an) * out * .8)), m = p.clone().lerp(q, .5).add(V(Math.cos(an) * .14, -.12, 0)); W.tube(B, [{ p: p.clone().add(V(0, -.2, 0)), r: .16 * s }, { p: m, r: .10 * s }, { p: q, r: .035 * s }], col, 7); ends.push(q); ends.push(q.clone().add(V(rr(-.7, .7), rr(.3, .9), rr(-.7, .7)))); }
  ends.push(p.clone().add(V(side * .3, 2.3 * s, 0)));
  for (const e of ends) {
    const R0 = rr(.72, 1.12) * s, pc = pal[Math.floor(rnd() * 4)].map(hex);
    for (let i = 0; i < (small ? 30 : 50); i++) { const y = rnd() * 2 - 1, t = rnd() * 6.283, h = Math.sqrt(1 - y * y), n = V(h * Math.cos(t), y, h * Math.sin(t)), R1 = R0 * Math.pow(rnd(), .28); A.a.push(e.x + n.x * R1 * 1.25, e.y + n.y * R1 * .82, e.z + n.z * R1 * 1.1, rr(.5, .82) * s * (small ? 1.2 : 1)); A.b.push(rnd() * 6.28, .08 + .5 * (n.dot(SUN) * .5 + .5) + .32 * S(2.6, 6.6 * s, e.y + n.y * R1) + rr(-.08, .08), kind, 0); A.c1.push(pc[0].r, pc[0].g, pc[0].b); A.c2.push(pc[1].r, pc[1].g, pc[1].b); }
  }
};
for (let i = 0; i < 11; i++) for (const s of [-1, 1]) { const z = 1 - i * 4.4 - (s > 0 ? 2 : 0); tree(s * rr(3.6, 4.2), z + rr(-.6, .6), s > 0 ? 1 : 0, rr(.95, 1.15)); if (i % 2) tree(s * rr(8.5, 10.5), z + rr(-1.5, 1.5), s > 0 ? 1 : 0, rr(.95, 1.2)); }
W.barkMesh(scene, B);
add(scene, inst(A.a.length / 4, A), mat(`attribute vec4 a,b;attribute vec3 c1,c2;uniform float uT,uAmp,uGust;varying vec2 v;varying vec3 lo,hi;varying float sh,d,at;
void main(){v=uv;lo=c1;hi=c2;sh=b.y;at=b.z;vec3 p=a.xyz;float w=uT*1.1+p.x*.7+p.z*.5;p.x+=uAmp*(sin(w)*.05+uGust*.16*sin(w*2.+p.y))*smoothstep(1.5,6.,p.y);p.y+=uAmp*sin(w*1.3+b.x)*.03;
 vec4 e=viewMatrix*vec4(p,1.);float r=b.x+uAmp*sin(w*1.7+b.x*9.)*.09;vec2 q=position.xy*a.w;e.xy+=vec2(cos(r)*q.x-sin(r)*q.y,sin(r)*q.x+cos(r)*q.y);d=-e.z;gl_Position=projectionMatrix*e;}`,
`uniform sampler2D L;varying vec2 v;varying vec3 lo,hi;varying float sh,d,at;${FOG}void main(){vec4 t=texture2D(L,vec2((v.x+at)*.5,v.y));if(t.a<.45||d<.9)discard;float k=clamp(sh+(t.r-.80)*.75,0.,1.);vec3 c=mix(lo,hi,k);c+=smoothstep(.84,1.,k)*.10;gl_FragColor=vec4(haze(c,d),1.);}`, { u }), 1);
// Leaves in the air: autumn from the left, petals from the right. The cursor pushes them across.
{
  const n = small ? 90 : 240, D = { a: [], b: [] }; for (let i = 0; i < n; i++) { D.a.push(rnd(), rnd(), rnd(), rr(.07, .15)); D.b.push(rnd() * 6.28, rnd(), rr(.6, 1.4), 0); }
  add(scene, inst(n, D), mat(`attribute vec4 a,b;uniform float uT,uAmp,uPush;varying vec2 v;varying vec3 c;varying float d,at;void main(){v=uv*2.-1.;float t=uT*uAmp;at=step(.5,a.x);
   c=at>.5?mix(vec3(.58,.45,.84),vec3(.88,.79,.98),b.y):mix(vec3(.86,.30,.07),vec3(1.,.76,.26),b.y);vec3 p=vec3(a.x*13.-6.5+sin(t*.7*b.z+b.x)*.8+uPush*(1.4+b.y*2.),6.2-mod(a.y*6.4+t*.42*b.z,6.4),a.z*14.-10.);
   vec4 e=viewMatrix*vec4(p,1.);d=-e.z;float r=b.x+t*b.z+uPush*2.;vec2 q=position.xy*a.w;q.y*=.25+.75*abs(cos(t*1.7*b.z+b.x));e.xy+=vec2(cos(r)*q.x-sin(r)*q.y,sin(r)*q.x+cos(r)*q.y);gl_Position=projectionMatrix*e;}`,
  `varying vec2 v;varying vec3 c;varying float d,at;${FOG}void main(){if(d<1.4)discard;float r=at>.5?length(v)-.62-.28*abs(cos(atan(v.y,v.x)*2.5)):abs(v.y)-.55*(1.-v.x*v.x);if(r>0.)discard;gl_FragColor=vec4(haze(c*(.92+.12*v.x),d),1.);}`, { u: { uPush: W.push = { value: 0 } }, side: T.DoubleSide }), 3);
}
let push = 0;
W.avenue = {
  scene, cam, lay() { cam.aspect = innerWidth / innerHeight; cam.fov = W.narrow() ? 50 : 40; cam.updateProjectionMatrix(); },
  frame(t, dt, p, mx = 0) {
    push += (mx * .9 - push) * Math.min(1, dt * 1.6); W.push.value = W.calm.matches ? 0 : push;
    U.uFog.value.setRGB(1, .93, .82); U.uLit.value.setRGB(1, .99, .96); U.uNear.value = 14; U.uFar.value = 50;
    cam.position.set(push * .35, 1.75 + p * .6, 6.4 - p * 1.2); cam.lookAt(push * .1, 2.25 + p * .2, -8); cam.updateMatrixWorld();
  }
};
}
