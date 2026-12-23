// The stage: nine pictures rendered in Blender, with Areeba standing in front of them.
// One fragment shader draws everything. Each scene comes with a small grey "map" image that holds
// depth, plants, water, floating things and the grass in front of her, so the picture can move.
const Stage = (() => {
  const FW = 1920, FH = 1080, FEET = [1691, 995], UNIT = 699 / 600, OCC = [1440, 780, 480, 270];
  const canvas = document.querySelector('#stage canvas'), still = document.querySelector('#stage img');
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  // Light on her: [lit side], [shaded side] for each scene.
  const LIGHT = {
    s1: [[1.05, 1.01, .95], [.93, .96, 1.0]], s2: [[1.05, 1.02, .97], [.94, .97, 1.0]], s3: [[1.07, 1.01, .9], [.9, .93, .92]],
    s4: [[1.05, 1.03, .99], [.94, .98, 1.02]], s5: [[1.06, .95, .83], [.84, .84, .88]], s6: [[1.06, 1.0, .91], [.92, .94, .94]],
    s7: [[1.07, .98, .86], [.9, .9, .89]], s8: [[1.05, 1.02, .99], [.95, .96, .99]], s9: [[.98, .8, .66], [.56, .64, .74]]
  };
  let gl, U = {}, W = 0, H = 0, dpr = 1, scale = 1, ox = 0, oy = 0, ready = false, visible = true;
  const tex = {}, state = { cur: null, next: null, want: 's1', t: 0 };
  const aim = [0, 0], look = [0, 0], par = [0, 0], parAim = [0, 0], spot = [0, 0, 1, 0], spotAim = [0, 0, 1, 0];
  let dolly = 0, pan = 0, panAim = 0, tall = false, hopAt = -9, nextBlink = 2, onLayout = () => {}, onScene = () => {};

  const VS = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
  const FS = `precision highp float;
uniform sampler2D c0,m0,c1,m1,hA,hB,hM;uniform vec4 map;uniform vec2 res,par,look;uniform float T,amp,mixT,blink,hop,tilt,px;uniform vec4 spot;uniform vec3 litA,shA,litB,shB;
const vec2 F0=vec2(1920.,1080.);const vec2 FEET=vec2(1691.,995.);const float DH=.476;
float part(sampler2D m,vec2 u,vec2 o,vec2 s){vec2 e=vec2(.8/960.,.8/1080.);return texture2D(m,o+clamp(u,vec2(0.),vec2(1.))*(s-2.*e)+e).r;}
vec3 world(sampler2D c,sampler2D m,vec2 F,out float occ){
 vec2 u=F/F0;float d=part(m,u,vec2(0.),vec2(1.,.5));vec2 p=F-par*(d-DH);d=part(m,p/F0,vec2(0.),vec2(1.,.5));p=F-par*(d-DH);u=p/F0;
 float leaf=part(m,u,vec2(0.,.5),vec2(.5,.25)),wet=part(m,u,vec2(.5,.5),vec2(.5,.25)),fl=part(m,u,vec2(0.,.75),vec2(.5,.25));
 float gust=.6+.4*sin(T*.35+p.x*.0016);
 p.x+=amp*leaf*gust*(1.+4.*d)*(sin(T*1.25+p.x*.011+p.y*.019)*.8+sin(T*2.3+p.x*.031-p.y*.013)*.45);
 p+=amp*wet*vec2(sin(p.y*.31+T*1.5)*1.5,sin(p.x*.012+T*.9)*.9);
 p+=amp*fl*vec2(cos(T*.42+p.y*.006)*3.,sin(T*.75+p.x*.009+p.y*.004)*5.);
 vec2 q=p-spot.xy;float s=spot.w*(1.-smoothstep(.55,1.,length(q)/spot.z));p-=q*s*.13;
 vec3 o=texture2D(c,p/F0).rgb;o*=1.+amp*fl*.05*sin(T*1.6+p.x*.02);o=min(o*(1.+.10*s),1.);
 vec2 w=(p-vec2(${OCC[0]}.,${OCC[1]}.))/vec2(${OCC[2]}.,${OCC[3]}.);occ=(w.x>0.&&w.y>0.&&w.x<1.&&w.y<1.)?part(m,w,vec2(.5,.75),vec2(.5,.25)):0.;return o;}
const float K=3.7453;vec2 rot(vec2 p,vec2 c,float a){p-=c;float s=sin(a),k=cos(a);return c+vec2(k*p.x+s*p.y,-s*p.x+k*p.y);}
vec4 pm(sampler2D s,vec2 p){vec2 u=(p*K+vec2(0.,65.))/vec2(1588.,2374.);if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)return vec4(0.);return texture2D(s,u);}
vec3 iris(vec3 white,vec2 p,vec2 c,float r,vec2 g){vec2 d=p-c-g*vec2(11.5,6.);float l=length(d)/r,e=1.4*px/r;float shade=clamp(dot(white,vec3(.333))/.94,0.,1.);
 vec3 col=mix(vec3(.45,.27,.12),vec3(.66,.42,.21),smoothstep(-.3,.9,d.y/r));col*=.94+.06*sin(atan(d.y,d.x)*17.);col=mix(col,vec3(.17,.09,.045),smoothstep(.84,1.,l));
 col=mix(vec3(.03,.018,.014),col,smoothstep(.57-e,.62+e,l));col*=mix(.55,1.,smoothstep(-.95,-.2,d.y/r));vec3 o=mix(white,col*shade,1.-smoothstep(1.-e,1.+e,l));
 vec2 h=p-c-g*vec2(8.,4.)-vec2(.40,-.34)*r;o=mix(o,vec3(1.),1.-smoothstep(.19-e,.23+e,length(h)/r));vec2 h2=p-c-g*vec2(8.,4.)-vec2(-.36,.42)*r;return mix(o,vec3(1.),.35*(1.-smoothstep(.05,.13,length(h2)/r)));}
vec4 her(vec2 F,vec3 lit,vec3 sh){
 vec2 s=vec2(212.,600.)+(F-FEET)/${UNIT.toFixed(5)};if(s.x<-10.||s.x>434.||s.y<-30.||s.y>640.)return vec4(0.);
 s.y=600.-(600.-s.y)/(1.+hop);s.x=212.+(s.x-212.)*(1.+hop*.6);
 float up=1.-smoothstep(130.,330.,s.y);s.y+=amp*sin(T*1.7)*1.4*up;
 float low=smoothstep(230.,600.,s.y);s.x+=amp*low*low*(sin(T*1.15+s.y*.006)*4.+sin(T*2.1+s.x*.03)*1.5);
 float head=1.-smoothstep(82.,150.,s.y);s=rot(s,vec2(208.,125.),(tilt+sin(T*.7)*.007*amp)*head);
 vec4 a=pm(hA,s),b=pm(hB,s);vec2 p=s*K;vec2 mu=(p-vec2(640.,130.))/vec2(260.,160.);
 if(mu.x>0.&&mu.y>0.&&mu.x<1.&&mu.y<1.){float m=texture2D(hM,mu).r;vec3 w=iris(iris(a.rgb,p,vec2(717.5,220.),22.6,look),p,vec2(829.5,191.5),22.9,look);a.rgb=mix(a.rgb,w,m);}
 float l1=length((s-vec2(189.6,60.5))*vec2(1.,1.3)),l2=length((s-vec2(223.5,51.5))*vec2(1.,1.3));
 float lid=max(1.-smoothstep(12.5,16.,l1),1.-smoothstep(13.,16.5,l2));vec4 c=mix(a,b,blink*lid);
 float side=smoothstep(330.,110.,s.x+s.y*.05);c.rgb=min(c.rgb*mix(sh,lit,side)*1.04,vec3(c.a));return c;}
void main(){
 vec2 F=vec2(gl_FragCoord.x,res.y-gl_FragCoord.y)/map.x+map.yz;float o0,o1=0.,m=0.;vec3 a=world(c0,m0,F,o0);
 if(mixT>0.){float r=length((F-vec2(1691.,760.))*vec2(1.,1.25))/2150.;float n=sin(atan(F.y-760.,F.x-1691.)*9.)*.012+sin(F.x*.013+F.y*.017)*.012;m=1.-smoothstep(mixT*1.22-.2,mixT*1.22,r+n);
  if(m>0.){vec3 b=world(c1,m1,F,o1);a=mix(a,b,m)+vec3(.10,.085,.05)*m*(1.-m)*4.*.6;}}
 vec4 h=her(F,mix(litA,litB,mixT),mix(shA,shB,mixT))*(1.-mix(o0,o1,m));
 gl_FragColor=vec4(a*(1.-h.a)+h.rgb,1.);}`;

  // Fetched first, so the pictures can still be used in WebGL when the page runs inside a sandboxed frame.
  const load = src => fetch(src).then(r => { if (!r.ok) throw new Error(src); return r.blob(); }).then(b => URL.createObjectURL(b), () => src).then(url => new Promise((ok, no) => {
    const i = new Image(), done = () => { if (url !== src) URL.revokeObjectURL(url); };
    i.onload = () => (i.decode ? i.decode().catch(() => {}) : Promise.resolve()).then(() => { done(); ok(i); }); i.onerror = e => { done(); no(e); }; i.src = url;
  }));
  function texture(img, { alpha = false, mip = false } = {}) {
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, alpha); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    const f = alpha ? gl.RGBA : gl.RGB; gl.texImage2D(gl.TEXTURE_2D, 0, f, f, gl.UNSIGNED_BYTE, img);
    const two = window.WebGL2RenderingContext && gl instanceof WebGL2RenderingContext;
    if (mip && two) gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip && two ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t;
  }
  const scene = id => tex[id] || (tex[id] = Promise.all([load(`img/film/${id}.webp`), load(`img/film/${id}-a.webp`)]).then(([c, m]) => (tex[id] = { c: texture(c, { mip: true }), m: texture(m) })).catch(() => { delete tex[id]; }));
  const has = id => tex[id] && tex[id].c;

  // On an upright screen the view starts on the things in the scene and moves across to her as you scroll.
  const panned = w => { const her = Math.min(FW * .982 - w, 1700 - w * .62), a = Math.max(FW * .018, Math.min(her, 1130 - w / 2)); return a + (her - a) * pan; };
  function layout() {
    W = canvas.clientWidth; H = canvas.clientHeight; if (!W || !H) return;
    tall = W / H < 1.15; scale = Math.max(W / FW, H / FH) * 1.035;
    const w = W / scale, h = H / scale;
    ox = tall ? panned(w) : (FW - w) * (w < FW * .9 ? .92 : .5); oy = Math.min(FH - h - 8, (FH - h) * .92);
    dpr = Math.min(devicePixelRatio || 1, W * H > 1.6e6 ? 1.25 : 1.75) * quality;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr); onLayout();
  }
  const toScreen = (x, y) => [(x - ox) * scale, (y - oy) * scale];
  let quality = 1, slow = 0, last = 0;

  function frame(now) {
    if (ready && visible) requestAnimationFrame(frame); else { running = false; return; }
    const t = now / 1000, dt = Math.min(.05, t - last || .016), raw = t - last; last = t; draw(t, dt);
    if (raw > .034 && raw < .3) { if (++slow > 45 && quality > .55) { quality *= .8; slow = 0; layout(); } } else slow = Math.max(0, slow - .5);
  }
  let running = false;
  const start = () => { if (ready && visible && !running) { running = true; last = performance.now() / 1000; requestAnimationFrame(frame); } };

  const ease = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
  function draw(t, dt) {
    const c = calm.matches, k = c ? 1 : Math.min(1, dt * 9), j = c ? 1 : Math.min(1, dt * 3.2);
    for (const i of [0, 1]) { look[i] += (aim[i] - look[i]) * k; par[i] += (parAim[i] - par[i]) * j; }
    if (tall && Math.abs(panAim - pan) > .0005) { pan += (panAim - pan) * (c ? 1 : Math.min(1, dt * 6)); ox = panned(W / scale); onLayout(); }
    if (spotAim[3] && !spot[3]) { spot[0] = spotAim[0]; spot[1] = spotAim[1]; spot[2] = spotAim[2]; }
    for (let i = 0; i < 4; i++) spot[i] += (spotAim[i] - spot[i]) * (c ? 1 : Math.min(1, dt * 11)); if (!spotAim[3] && spot[3] < .01) spot[3] = 0;
    if (state.next) { state.t += c ? 1 : dt / 1.25; if (state.t >= 1) { state.cur = state.next; state.next = null; state.t = 0; onScene(state.cur); } }
    if (!state.next && state.want !== state.cur && has(state.want)) { state.next = state.want; state.t = 0; }
    if (t > nextBlink + .2) nextBlink = t + 2 + Math.random() * 3;
    const w = t - hopAt, on = w >= 0 && w < 2.2, bl = c ? 0 : Math.min(1, Math.max(0, 1 - Math.abs(t - nextBlink - .09) / .09) * 1.6);
    const happy = on ? ease(.05, .17, w) * (1 - ease(1.25, 1.4, w)) : 0;
    const hop = on ? -.022 * Math.sin(Math.PI * Math.min(1, w / .18)) * (w < .18) + [.02, .012].reduce((s, a, i) => { const x = (w - .18 - i * .42) / .42; return s + (x > 0 && x < 1 ? a * Math.sin(Math.PI * x) : 0); }, 0) : 0;
    const A = tex[state.cur], B = state.next ? tex[state.next] : A, LA = LIGHT[state.cur], LB = LIGHT[state.next || state.cur], s = scale * dpr, e = ease(0, 1, state.t);
    gl.viewport(0, 0, canvas.width, canvas.height);
    [A.c, A.m, B.c, B.m].forEach((x, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, x); });
    gl.uniform4f(U.map, s, ox, oy, 0); gl.uniform2f(U.res, canvas.width, canvas.height); gl.uniform2f(U.par, c ? 0 : par[0] * 46, c ? 0 : par[1] * 16 + dolly); gl.uniform2f(U.look, look[0], look[1]);
    gl.uniform1f(U.T, t % 3600); gl.uniform1f(U.amp, c ? 0 : 1); gl.uniform1f(U.mixT, state.next ? Math.max(.0001, e) : 0); gl.uniform1f(U.blink, Math.max(bl, happy)); gl.uniform1f(U.hop, c ? 0 : hop);
    gl.uniform1f(U.tilt, c ? 0 : on ? ease(.05, .5, w) * (1 - ease(1.4, 2.1, w)) * .07 : 0); gl.uniform1f(U.px, Math.max(.6, 3.7453 / (1.165 * s))); gl.uniform4f(U.spot, ...spot);
    gl.uniform3f(U.litA, ...LA[0]); gl.uniform3f(U.shA, ...LA[1]); gl.uniform3f(U.litB, ...LB[0]); gl.uniform3f(U.shB, ...LB[1]);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }

  async function init(first) {
    state.want = first;
    const o = { alpha: false, antialias: false, powerPreference: 'high-performance' };
    gl = canvas.getContext('webgl2', o) || canvas.getContext('webgl', o); if (!gl) throw new Error('no webgl');
    const sh = (k, src) => { const s = gl.createShader(k); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; };
    const P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, FS)); gl.bindAttribLocation(P, 0, 'p'); gl.linkProgram(P); if (!gl.getProgramParameter(P, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(P)); gl.useProgram(P);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    for (const n of ['map', 'res', 'par', 'look', 'T', 'amp', 'mixT', 'blink', 'hop', 'tilt', 'px', 'spot', 'litA', 'shA', 'litB', 'shB']) U[n] = gl.getUniformLocation(P, n);
    ['c0', 'm0', 'c1', 'm1', 'hA', 'hB', 'hM'].forEach((n, i) => gl.uniform1i(gl.getUniformLocation(P, n), i));
    const [a, b, m] = await Promise.all([load('img/her/open.webp'), load('img/her/blink.webp'), load('img/her/eyes.webp'), scene(first)]);
    [[a, { alpha: true, mip: true }], [b, { alpha: true, mip: true }], [m, {}]].forEach(([i, q], n) => { const x = texture(i, q); gl.activeTexture(gl.TEXTURE4 + n); gl.bindTexture(gl.TEXTURE_2D, x); gl.activeTexture(gl.TEXTURE0); });
    if (!has(first)) throw new Error('scene missing');
    state.cur = first; ready = true; layout(); draw(performance.now() / 1000, .016); canvas.classList.add('on'); onScene(first); start();
  }
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); ready = false; canvas.classList.remove('on'); });
  addEventListener('resize', () => { if (ready) { layout(); if (!running) draw(performance.now() / 1000, .016); } });
  document.addEventListener('visibilitychange', () => { visible = !document.hidden; start(); });

  return {
    init, layout, toScreen, calm, draw,
    set onLayout(f) { onLayout = f; }, set onScene(f) { onScene = f; },
    get scale() { return scale; }, get current() { return state.cur; }, get ready() { return ready; },
    want(id) { state.want = id; if (ready) scene(id); else still.src = `img/film/still-${id}.webp`; },
    preload(id) { if (ready && id) scene(id); },
    point(x, y) { // cursor in page pixels
      if (!ready) return;
      const [ex, ey] = toScreen(FEET[0] - 5, FEET[1] - 545 * UNIT), dx = x - ex, dy = y - ey, l = Math.hypot(dx, dy) || 1, r = Math.min(1, l / (H * .32));
      aim[0] = dx / l * r; aim[1] = dy / l * r; parAim[0] = -(x / W - .5); parAim[1] = -(y / H - .5);
    },
    rest() { aim[0] = aim[1] = 0; parAim[0] = parAim[1] = 0; },
    dolly(v) { dolly = v * 14; },
    pan(v) { panAim = v; if (!ready || !tall) pan = v; },
    spot(x, y, r) { if (x == null) spotAim[3] = 0; else { spotAim[0] = x; spotAim[1] = y; spotAim[2] = r; spotAim[3] = 1; } },
    hop() { const t = performance.now() / 1000; if (t - hopAt > 2.2) hopAt = t; },
    herBox() { const [x0, y0] = toScreen(FEET[0] - 150, FEET[1] - 715), [x1, y1] = toScreen(FEET[0] + 150, FEET[1]); return { x: x0, y: y0, w: x1 - x0, h: y1 - y0 }; }
  };
})();
