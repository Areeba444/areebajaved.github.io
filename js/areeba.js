// Areeba. Her eyes are drawn in the shader so they can follow the cursor.
if (W.R) {
const T = W.T, R = W.R, S = W.S, mat = W.mat, tex = W.tex;
const H=1.72,QH=600,her=new T.Group();
const cu={A:{value:null},B:{value:null},M:{value:null},blink:{value:0},look:{value:new T.Vector2()},hop:{value:0},tilt:{value:0},px:{value:1}};
const herM=mat(`varying vec2 q;void main(){q=vec2(212.+position.x*${(QH/H).toFixed(3)},600.-position.y*${(QH/H).toFixed(3)});gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
`varying vec2 q;uniform sampler2D A,B,M;uniform float uT,uAmp,uGust,blink,hop,tilt,px;uniform vec2 look;uniform vec3 uLit;
const float K=3.7453;vec2 rot(vec2 p,vec2 c,float a){p-=c;float s=sin(a),k=cos(a);return c+vec2(k*p.x+s*p.y,-s*p.x+k*p.y);}
vec4 pm(sampler2D s,vec2 p){vec2 u=(p*K+vec2(0.,65.))/vec2(1588.,2374.);if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)return vec4(0);vec4 t=texture2D(s,vec2(u.x,1.-u.y));return t;}
vec3 iris(vec3 white,vec2 p,vec2 c,float r,vec2 g){vec2 d=p-c-g*vec2(11.5,6.);float l=length(d)/r,e=1.4*px/r;float shade=clamp(dot(white,vec3(.333))/.94,0.,1.);
 vec3 col=mix(vec3(.45,.27,.12),vec3(.66,.42,.21),smoothstep(-.3,.9,d.y/r));col*=.94+.06*sin(atan(d.y,d.x)*17.);col=mix(col,vec3(.17,.09,.045),smoothstep(.84,1.,l));
 col=mix(vec3(.03,.018,.014),col,smoothstep(.57-e,.62+e,l));col*=mix(.55,1.,smoothstep(-.95,-.2,d.y/r));vec3 o=mix(white,col*shade,1.-smoothstep(1.-e,1.+e,l));
 vec2 h=p-c-g*vec2(8.,4.)-vec2(.40,-.34)*r;o=mix(o,vec3(1.),1.-smoothstep(.19-e,.23+e,length(h)/r));vec2 h2=p-c-g*vec2(8.,4.)-vec2(-.36,.42)*r;return mix(o,vec3(1.),.35*(1.-smoothstep(.05,.13,length(h2)/r)));}
void main(){vec2 s=q;s.y=600.-(600.-s.y)/(1.+hop);s.x=212.+(s.x-212.)*(1.+hop*.6);
 float up=1.-smoothstep(130.,330.,s.y);s.y+=uAmp*sin(uT*1.7)*1.4*up;
 float low=smoothstep(230.,600.,s.y);s.x+=uAmp*low*low*(sin(uT*1.15+s.y*.006)*4.+sin(uT*2.1+s.x*.03)*1.5+uGust*10.);
 float head=1.-smoothstep(82.,150.,s.y);s=rot(s,vec2(208.,125.),(tilt+sin(uT*.7)*.007*uAmp)*head);
 vec4 a=pm(A,s),b=pm(B,s);vec2 p=s*K;vec2 mu=(p-vec2(640.,130.))/vec2(260.,160.);
 if(mu.x>0.&&mu.y>0.&&mu.x<1.&&mu.y<1.){float m=texture2D(M,vec2(mu.x,1.-mu.y)).r;vec3 w=iris(iris(a.rgb,p,vec2(717.5,220.),22.6,look),p,vec2(829.5,191.5),22.9,look);a.rgb=mix(a.rgb,w,m);}
 float l1=length((s-vec2(189.6,60.5))*vec2(1.,1.3)),l2=length((s-vec2(223.5,51.5))*vec2(1.,1.3));
 float lid=max(1.-smoothstep(12.5,16.,l1),1.-smoothstep(13.,16.5,l2));vec4 c=mix(a,b,blink*lid);
 c.rgb=min(c.rgb*mix(vec3(1.),uLit,.7)*1.07,vec3(c.a));if(c.a<.01)discard;gl_FragColor=c;}`,{u:cu,transparent:true,depthWrite:false,premultipliedAlpha:true,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor});
{const g=new T.PlaneGeometry(1.5,H*1.12);g.translate(0,H*.55,0);const m=new T.Mesh(g,herM);m.renderOrder=5;her.add(m);
 const sg=new T.PlaneGeometry(1.7,.6);sg.rotateX(-Math.PI/2);const st=tex(128,64,c=>{c.scale(1,.5);const g=c.createRadialGradient(64,64,4,64,64,62);g.addColorStop(0,'rgba(60,35,30,.62)');g.addColorStop(1,'rgba(60,35,30,0)');c.fillStyle=g;c.fillRect(0,0,128,128)});
 const sh=new T.Mesh(sg,new T.MeshBasicMaterial({map:st,transparent:true,depthWrite:false}));sh.position.set(.05,.03,.02);sh.renderOrder=4;her.add(sh);
}
const load=src=>new Promise(r=>{const i=new Image;i.onload=()=>{const t=new T.Texture(i);t.premultiplyAlpha=true;t.generateMipmaps=R.capabilities.isWebGL2;t.minFilter=t.generateMipmaps?T.LinearMipmapLinearFilter:T.LinearFilter;t.anisotropy=4;t.needsUpdate=true;r(t)};i.src=src});


let look = new T.Vector2(), aim = new T.Vector2(), hiAt = -9, nextBlink = 2;
W.her = {
  group: her,
  ready: Promise.all(['a', 'b', 'm'].map(k => load(CHAR[k]))).then(([a, b, m]) => { cu.A.value = a; cu.B.value = b; cu.M.value = m; }),
  aim, hi(t) { if (t - hiAt > 2.2) hiAt = t; },
  hold(o) { nextBlink = 99; if (o.look) { look.set(...o.look); aim.copy(look); } },
  box(cam) {
    const o = her.position, k = her.scale.x, p = W.V(o.x, o.y + 1.5 * k, o.z).project(cam), q = W.V(o.x, o.y, o.z).project(cam), y = v => (1 - v) / 2 * innerHeight;
    return { x: (p.x + 1) / 2 * innerWidth, y: y(p.y), b: y(q.y), r: (y(q.y) - y(p.y)) * .36 };
  },
  frame(t, dt, cam) {
    const still = W.calm.matches;
    look.lerp(aim, still ? 1 : Math.min(1, dt * 9)); cu.look.value.copy(look);
    if (t > nextBlink + .2) nextBlink = t + 2 + Math.random() * 3;
    const w = t - hiAt, on = w >= 0 && w < 2.2, bl = Math.min(1, Math.max(0, 1 - Math.abs(t - nextBlink - .09) / .09) * 1.6);
    const happy = on ? S(.05, .17, w) * (1 - S(1.25, 1.4, w)) : 0;
    const hop = on ? -.022 * Math.sin(Math.PI * Math.min(1, w / .18)) * (w < .18) + [.02, .012].reduce((s, a, i) => { const x = (w - .18 - i * .42) / .42; return s + (x > 0 && x < 1 ? a * Math.sin(Math.PI * x) : 0); }, 0) : 0;
    cu.blink.value = Math.max(still ? 0 : bl, happy); cu.hop.value = still ? 0 : hop;
    cu.tilt.value = still ? 0 : (on ? S(.05, .5, w) * (1 - S(1.4, 2.1, w)) * .07 : 0);
    const dist = cam.position.distanceTo(her.position);
    cu.px.value = Math.max(.6, 2247 / (H * her.scale.x * R.domElement.height / (2 * Math.tan(cam.fov * Math.PI / 360) * dist)));
  }
};
}
