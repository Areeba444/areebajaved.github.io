// Between scenes, flowers grow until they fill the screen and shrink to show the next one.
if (W.R) {
const { T, U, hex, mat, add } = W, scene = new T.Scene(), cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const u = { uC: { value: 0 }, uSun: { value: 0 } };
add(scene, new T.PlaneGeometry(2, 2), mat(`varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}`,
`varying vec2 v;uniform float uC,uSun,uAsp;${W.NOISE}
void main(){vec2 p=vec2(v.x*uAsp,v.y);vec4 o=vec4(0.);
 for(int L=0;L<2;L++){float f=float(L);vec2 q=p*(uSun>.5?3.1:4.2)+f*vec2(.5,.45);vec2 i=floor(q);
  for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 k=i+vec2(float(x),float(y));float h=h2(k+f*17.+3.);vec2 c=k+.5+.34*(vec2(h2(k+5.+f),h2(k+9.+f))-.5);vec2 w=c/(uSun>.5?3.1:4.2);float lag=clamp(w.x/uAsp*.45+w.y*.35+h*.2,0.,1.);
   float g=clamp(uC*2.-lag,0.,1.);g=g*g*(3.-2.*g);if(g<=0.)continue;vec2 d=q-c;float a=atan(d.y,d.x)+h*6.28+(1.-g)*1.6,r=length(d)/(g*(uSun>.5?1.12:1.08));
   if(uSun>.5){float pet=.80+.20*abs(cos(a*8.));if(r<pet){vec3 col=mix(vec3(.96,.62,.06),vec3(1.,.82,.24),smoothstep(.35,.95,r)-.22*pow(abs(sin(a*8.)),6.));col=mix(col,mix(vec3(.36,.20,.09),vec3(.24,.12,.05),smoothstep(0.,.36,r)+.3*step(.5,h2(floor(d*46.)))),smoothstep(.38,.36,r));o=vec4(col*(.93+.09*h),1.);}}
   else{float lb=.72+.28*pow(abs(cos(a*2.5)),.5);if(r<lb){vec3 col=mix(vec3(.46,.33,.76),vec3(.76,.64,.96),smoothstep(.1,.95,r));col=mix(col,vec3(.96,.92,1.),smoothstep(.34,.20,r));col=mix(col,vec3(.30,.18,.50),smoothstep(.15,.11,r));col*=.92+.10*h+.05*cos(a*25.);o=vec4(col,1.);}}
  }}
 float full=smoothstep(.90,.985,uC);o=mix(o,vec4(o.a>.5?o.rgb:(uSun>.5?vec3(.94,.66,.10):vec3(.52,.39,.80)),1.),full);if(o.a<.01)discard;gl_FragColor=o;}`, { u, depthTest: false, depthWrite: false, transparent: true }), 0);
W.wipe = (c, sun) => { if (c <= 0) return; u.uC.value = c; u.uSun.value = sun ? 1 : 0; W.R.autoClear = false; W.R.render(scene, cam); W.R.autoClear = true; };
}
