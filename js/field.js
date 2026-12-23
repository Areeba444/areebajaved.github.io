// Contact: a field of sunflowers whose heads turn to follow the cursor.
if (W.R) {
const { T, U, V, S, hex, rr, rnd, mat, inst, add, mix, FOG, NOISE, small } = W;
W.reseed(31);
const scene = new T.Scene(), cam = new T.PerspectiveCamera(36, 1, .1, 120), uAt = { value: V(0, 2, 6) };
const rise = z => -.030 * Math.max(0, z + 3) - .012 * Math.max(0, -z - 6);
add(scene, new T.PlaneGeometry(2, 2), mat(`varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,.9999,1.);}`,
`varying vec2 v;uniform float uAsp,uT;${NOISE}float ridge(float x,float f,float s){return fb(vec2(x*f+s,s*3.))*.7+ns(vec2(x*f*3.+s,1.))*.18+ns(vec2(x*f*9.+s,4.))*.05;}
void main(){float y=v.y;vec3 low=vec3(.90,.97,.95),top=vec3(.22,.60,.85);vec3 c=mix(low,top,smoothstep(.40,1.1,y));vec2 q=vec2(v.x*uAsp*1.9+uT*.006,y*4.+7.);float puff=fb(q)*.62+ns(q*7.)*.16+ns(q*14.)*.09+ns(q*3.1+5.)*.13;c=mix(c,vec3(1.,.995,.97),smoothstep(.52,.60,puff)*smoothstep(.5,.66,y)*.92);
 float x=v.x*uAsp;float a=.47+ridge(x,1.4,5.)*.17;c=mix(c,vec3(.52,.71,.78),smoothstep(.003,-.003,y-a));float b=.45+ridge(x,2.,12.)*.12;c=mix(c,vec3(.44,.66,.60),smoothstep(.003,-.003,y-b));gl_FragColor=vec4(c,1.);}`, { depthTest: false, depthWrite: false }), -10);
{
  const g = new T.PlaneGeometry(90, 60, 1, 60); g.rotateX(-Math.PI / 2); g.translate(0, 0, -22); const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, rise(p.getZ(i)));
  add(scene, g, mat(`varying vec3 w;varying float d;void main(){w=position;vec4 e=viewMatrix*vec4(w,1.);d=-e.z;gl_Position=projectionMatrix*e;}`, `varying vec3 w;varying float d;${FOG}${NOISE}void main(){vec3 c=mix(vec3(.30,.48,.20),vec3(.48,.64,.27),fb(w.xz*1.4));gl_FragColor=vec4(haze(c,d),1.);}`), 0);
}
const L = [], n = small ? 330 : 860;
for (let i = 0; i < n; i++) { const z = mix(3.9, -26, Math.pow(rnd(), 1.25)), x = rr(-1, 1) * (3.4 + (9 - z) * .62) + .4; if (z > .2 && z < 3.1 && Math.abs(x - 2.1 - (z - .6) * .02) < (z > 2.4 ? .75 : .62)) continue; L.push([x, z]); }
L.sort((a, b) => a[1] - b[1]);
const H = { a: [], b: [] }; for (const [x, z] of L) { const s = rr(.42, .62), h = rr(1.05, 1.6) * mix(1, .62, S(.4, 3.6, z)); H.a.push(x, rise(z) + h, z, s); H.b.push(h, rnd() * 6.28, rnd(), rr(.9, 1.08)); }
const stemT = W.tex(128, 256, c => {
  c.strokeStyle = '#5f8a2c'; c.lineWidth = 8; c.lineCap = 'round'; c.beginPath(); c.moveTo(64, 0); c.quadraticCurveTo(70, 130, 64, 256); c.stroke();
  const lf = (x, y, a, l) => { c.save(); c.translate(x, y); c.rotate(a); const g = c.createLinearGradient(0, 0, l, 0); g.addColorStop(0, '#477324'); g.addColorStop(1, '#8db645'); c.fillStyle = g; c.beginPath(); c.moveTo(0, 0); c.quadraticCurveTo(l * .5, -l * .5, l, 0); c.quadraticCurveTo(l * .5, l * .34, 0, 0); c.fill(); c.restore(); };
  lf(66, 150, -.5, 58); lf(64, 185, 3.6, 60); lf(66, 95, -.7, 44); lf(64, 110, 3.8, 42);
});
add(scene, inst(L.length, H), mat(`attribute vec4 a,b;uniform float uT,uAmp,uGust;varying vec2 v;varying float d;void main(){v=uv;float w=uAmp*(sin(uT*1.2+a.x+a.z*.6)*.03+uGust*.08)*uv.y*uv.y;vec4 e=viewMatrix*vec4(a.x+w,a.y-b.x*(1.-uv.y),a.z-.05,1.);e.x+=position.x*b.x*.5;d=-e.z;gl_Position=projectionMatrix*e;}`,
`uniform sampler2D F;varying vec2 v;varying float d;${FOG}void main(){vec4 t=texture2D(F,v);if(t.a<.5||d<1.)discard;gl_FragColor=vec4(haze(t.rgb*(.62+.45*v.y),d),1.);}`, { u: { F: { value: stemT } } }), 1);
const headT = W.tex(512, 512, c => {
  c.translate(256, 256);
  for (let r = 0; r < 3; r++) for (let i = 0; i < 21; i++) { c.save(); c.rotate(i / 21 * 6.283 + r * .1); const e = [250, 226, 196][r], g = c.createLinearGradient(70, 0, e, 0); g.addColorStop(0, ['#dd7f06', '#ee9a10', '#f7ad1c'][r]); g.addColorStop(1, ['#ffb921', '#ffca33', '#ffdc58'][r]); c.fillStyle = g; c.beginPath(); c.moveTo(66, 0); c.quadraticCurveTo(150, -40, e, 0); c.quadraticCurveTo(150, 40, 66, 0); c.fill(); c.strokeStyle = 'rgba(190,100,0,.28)'; c.lineWidth = 2; c.beginPath(); c.moveTo(90, 0); c.lineTo(e - 14, 0); c.stroke(); c.restore(); }
  const g = c.createRadialGradient(-18, -20, 8, 0, 0, 108); g.addColorStop(0, '#9a6630'); g.addColorStop(.55, '#643a17'); g.addColorStop(1, '#3d200d'); c.fillStyle = g; c.beginPath(); c.arc(0, 0, 104, 0, 6.29); c.fill();
  for (let i = 0; i < 330; i++) { const a = i * 2.39996, r = 5.6 * Math.sqrt(i); c.fillStyle = i % 3 ? 'rgba(224,154,64,.6)' : 'rgba(40,20,8,.6)'; c.beginPath(); c.arc(Math.cos(a) * r, Math.sin(a) * r, 2.7, 0, 6.29); c.fill(); }
});
const disc = new T.RingGeometry(.0001, .5, small ? 14 : 22, 4);
{ const p = disc.attributes.position; for (let i = 0; i < p.count; i++) { const r = Math.hypot(p.getX(i), p.getY(i)) / .5; p.setZ(i, r < .42 ? .045 * (1 - r * r / .18) + .0 : -.02 + .11 * (r - .42)); } }
add(scene, inst(L.length, H, disc), mat(`attribute vec4 a,b;uniform float uT,uAmp,uGust;uniform vec3 uAt;varying vec2 v;varying float d,l,k;void main(){v=uv;k=b.w;vec3 c=a.xyz;c.x+=uAmp*(sin(uT*1.2+a.x+a.z*.6)*.03+uGust*.08);
 vec3 D=normalize(normalize(uAt-c)+vec3(sin(b.y)*.10,cos(b.y)*.08+.05,.30));vec3 X=normalize(cross(vec3(0.,1.,0.),D)),Y=cross(D,X);float r=b.y;vec2 q=vec2(cos(r)*position.x-sin(r)*position.y,sin(r)*position.x+cos(r)*position.y);
 vec3 w=c+(X*q.x+Y*q.y+D*(position.z+.06))*a.w*1.25;l=clamp(dot(D,normalize(vec3(-.3,.75,.6)))*.5+.5+q.y*.35,0.,1.);vec4 e=viewMatrix*vec4(w,1.);d=-e.z;gl_Position=projectionMatrix*e;}`,
`uniform sampler2D F;varying vec2 v;varying float d,l,k;${FOG}void main(){vec4 t=texture2D(F,v);if(t.a<.5||d<1.)discard;vec3 c=t.rgb*(.66+.44*l)*k;if(!gl_FrontFacing)c=vec3(.40,.56,.20)*(.6+.5*l);gl_FragColor=vec4(haze(c,d),1.);}`, { u: { F: { value: headT }, uAt }, side: T.DoubleSide }), 2);

const goal = V(0, 2, 6), ray = V(0, 0, 0);
W.field = {
  scene, cam, lay() { cam.aspect = innerWidth / innerHeight; cam.fov = W.narrow() ? 46 : 36; cam.updateProjectionMatrix(); },
  point(cx, cy) { ray.set(cx / innerWidth * 2 - 1, 1 - cy / innerHeight * 2, .5).unproject(cam).sub(cam.position).normalize(); goal.copy(cam.position).addScaledVector(ray, 5.2); },
  snap() { uAt.value.copy(goal); },
  frame(t, dt) {
    const narrow = W.narrow(); uAt.value.lerp(goal, W.calm.matches ? 1 : 1 - Math.exp(-dt * 3.2));
    U.uFog.value.setRGB(.86, .95, .90); U.uLit.value.setRGB(1, 1, .97); U.uNear.value = 14; U.uFar.value = 44;
    cam.position.set(narrow ? 2.0 : .55, 1.7, narrow ? 8.2 : 7.4); cam.lookAt(narrow ? 2.0 : .55, narrow ? 1.95 : 2.05, 0); cam.updateMatrixWorld();
    const h = W.her.group; h.position.set(2.1, rise(.6) - .02, .6); h.scale.setScalar(1.18); if (h.parent !== scene) scene.add(h);
  }
};
}
