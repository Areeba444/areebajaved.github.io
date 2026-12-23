// Shared pieces for every scene: renderer, light, noise, leaf textures, bark and the character.
window.W = {};
{
const T = window.THREE, canvas = document.getElementById('world');
W.T = T;
W.calm = matchMedia('(prefers-reduced-motion: reduce)');
W.narrow = () => innerWidth < 820 && innerWidth < innerHeight * 1.1;
W.small = Math.min(innerWidth, innerHeight) < 620;
let R = null;
try { R = new T.WebGLRenderer({ canvas, antialias: !W.small, powerPreference: 'high-performance', preserveDrawingBuffer: !!window.__hold }); }
catch (e) { document.documentElement.classList.add('flat'); }
W.R = R;

let seed = 11;
W.reseed = n => { seed = n; };
const rnd = W.rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const rr = W.rr = (a, b) => a + (b - a) * rnd();
W.hex = h => new T.Color(h);
const V = W.V = (x, y, z) => new T.Vector3(x, y, z);
W.S = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
W.mix = (a, b, k) => a + (b - a) * k;

// One set of light uniforms, because only one scene is drawn at a time.
const U = W.U = {
  uT: { value: 0 }, uAmp: { value: 1 }, uGust: { value: 0 }, uAsp: { value: 1 },
  uFog: { value: W.hex('#ffffff') }, uLit: { value: W.hex('#ffffff') }, uNear: { value: 10 }, uFar: { value: 60 }
};
W.FOG = `uniform vec3 uFog,uLit;uniform float uNear,uFar;
vec3 haze(vec3 c,float d){float k=clamp((d-uNear)/(uFar-uNear),0.,1.);return mix(c*uLit,uFog,k*k*(3.-2.*k)*.96);}`;
W.NOISE = `float h2(vec2 p){p=fract(p*vec2(123.34,345.45));p+=dot(p,p+34.345);return fract(p.x*p.y);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return ns(p)*.55+ns(p*2.1+7.)*.28+ns(p*4.3+3.)*.17;}`;
W.mat = (vertexShader, fragment, o = {}) => {
  const { u, ...rest } = o;
  return new T.ShaderMaterial({ vertexShader, fragmentShader: 'precision highp float;\n' + fragment, uniforms: { ...U, ...(u || {}) }, ...rest });
};
W.tex = (w, h, draw) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'));
  const t = new T.CanvasTexture(c); t.anisotropy = 4; return t;
};
const quad = W.quad = new T.PlaneGeometry(1, 1);
W.inst = (n, attrs, base = quad) => {
  const g = new T.InstancedBufferGeometry();
  g.index = base.index;
  for (const k in base.attributes) g.setAttribute(k, base.attributes[k]);
  for (const k in attrs) g.setAttribute(k, new T.InstancedBufferAttribute(attrs[k] instanceof Float32Array ? attrs[k] : new Float32Array(attrs[k]), attrs[k].length / n));
  g.instanceCount = n; return g;
};
W.add = (scene, geo, mat, order = 1) => { const m = new T.Mesh(geo, mat); m.frustumCulled = false; m.renderOrder = order; scene.add(m); return m; };

// Left half: a spray of autumn leaves. Right half: a spray of jacaranda blossom.
W.leafT = W.tex(1024, 512, c => {
  c.scale(2, 2);
  for (let s = 0; s < 2; s++) for (let i = 0; i < (s ? 46 : 40); i++) {
    const a = rnd() * 6.28, r = Math.sqrt(rnd()) * 98, g = Math.round(rr(150, 255));
    c.save(); c.translate(128 + s * 256 + Math.cos(a) * r, 128 + Math.sin(a) * r); c.rotate(rnd() * 6.28);
    c.fillStyle = `rgb(${g},${g},${g})`;
    if (!s) {
      c.beginPath(); c.moveTo(-25, 0); c.quadraticCurveTo(-4, -15, 25, 0); c.quadraticCurveTo(-4, 15, -25, 0); c.fill();
      c.strokeStyle = 'rgba(90,90,90,.35)'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(-20, 0); c.lineTo(20, 0); c.stroke();
    } else {
      for (let k = 0; k < 5; k++) { c.rotate(1.2566); c.beginPath(); c.ellipse(9, 0, 9.5, 6.5, 0, 0, 6.29); c.fill(); }
      c.fillStyle = 'rgba(255,255,255,.9)'; c.beginPath(); c.arc(0, 0, 3.6, 0, 6.29); c.fill();
    }
    c.restore();
  }
});
W.PAL = {
  autumn: [['#a8380f', '#f79a2c'], ['#b5470f', '#ffb53a'], ['#8f2c12', '#ee6f26'], ['#b7630f', '#ffcf55']],
  spring: [['#6f55b0', '#cbb6f2'], ['#8263bd', '#ddc8f5'], ['#624da3', '#b9a4ea'], ['#8d66b6', '#ecd2f2']]
};

// Bark
W.barkM = W.mat(`attribute vec3 color;varying vec3 n,c,w;varying float d;void main(){n=normal;c=color;w=position;vec4 e=viewMatrix*vec4(position,1.);d=-e.z;gl_Position=projectionMatrix*e;}`,
`varying vec3 n,c,w;varying float d;${W.FOG}${W.NOISE}void main(){if(d<.6)discard;float l=dot(normalize(n),normalize(vec3(-.45,.5,.6)))*.5+.5;
vec3 k=c*(.52+.80*l)*(.82+.32*ns(vec2(w.x*13.+w.z*13.,w.y*2.6)));k+=vec3(.10,.06,.02)*smoothstep(.72,1.,l);gl_FragColor=vec4(haze(k,d),1.);}`);
W.bark = () => ({ p: [], n: [], c: [], i: [] });
// A tapered tube through a list of points [{p, r}].
W.tube = (B, pts, col, N = 8) => {
  const o = B.p.length / 3; let side = null;
  pts.forEach((q, j) => {
    const a = pts[Math.max(0, j - 1)].p, b = pts[Math.min(pts.length - 1, j + 1)].p, d = b.clone().sub(a).normalize();
    if (!side) side = Math.abs(d.y) > .9 ? V(1, 0, 0) : V(0, 1, 0);
    const x = side.clone().addScaledVector(d, -side.dot(d)).normalize(), y = d.clone().cross(x); side = x;
    for (let i = 0; i < N; i++) {
      const t = i / N * 6.2832, n = x.clone().multiplyScalar(Math.cos(t)).addScaledVector(y, Math.sin(t));
      B.p.push(q.p.x + n.x * q.r, q.p.y + n.y * q.r, q.p.z + n.z * q.r); B.n.push(n.x, n.y, n.z); B.c.push(col.r, col.g, col.b);
    }
  });
  for (let j = 0; j < pts.length - 1; j++) for (let i = 0; i < N; i++) {
    const k = (i + 1) % N, a = o + j * N; B.i.push(a + i, a + k, a + N + i, a + k, a + N + k, a + N + i);
  }
};
W.barkMesh = (scene, B) => {
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute(B.p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(B.n, 3));
  g.setAttribute('color', new T.Float32BufferAttribute(B.c, 3)); g.setIndex(B.i);
  const m = W.add(scene, g, W.barkM, 2); m.material.side = T.DoubleSide; return m;
};

// Grass
W.grassT = W.tex(256, 128, c => {
  for (let i = 0; i < 34; i++) {
    const x = rr(28, 228), h = rr(50, 120), l = rr(-26, 26), w = rr(4, 8), g = c.createLinearGradient(0, 128, 0, 128 - h), k = Math.round(rr(190, 255));
    g.addColorStop(0, 'rgb(120,120,120)'); g.addColorStop(1, `rgb(${k},${k},${k})`); c.fillStyle = g;
    c.beginPath(); c.moveTo(x - w, 128); c.quadraticCurveTo(x + l * .2 - w * .5, 128 - h * .6, x + l, 128 - h); c.quadraticCurveTo(x + l * .2 + w * .6, 128 - h * .6, x + w, 128); c.fill();
  }
});
}
