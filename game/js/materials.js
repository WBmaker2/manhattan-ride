import * as THREE from 'three';
export const U = { uNight: { value: 0 }, uTime: { value: 0 }, uSun: { value: new THREE.Vector3(0, 1, 0) }, uSunCol: { value: new THREE.Color(1, 1, 1) }, uFogSun: { value: new THREE.Color(1, .9, .7) }, uGlow: { value: 0 },
  uWet: { value: 0 }, uRain: { value: 0 }, uSnow: { value: 0 }, uSeason: { value: 1 }, uBare: { value: 0 }, uOver: { value: 0 }, // weather and season (0 spring, 1 summer, 2 autumn, 3 winter)
  uPrev: { value: null }, uPrevD: { value: null }, uPrevVP: { value: new THREE.Matrix4() }, uSSR: { value: 0 }, uPom: { value: 1 } }; // last frame, for wet street reflections
THREE.ShaderChunk.fog_pars_fragment = `#ifdef USE_FOG
uniform vec3 fogColor; varying float vFogDepth; uniform float fogDensity;
#endif`;
const NOISE = `
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){return vn(p)*.5+vn(p*2.03+7.1)*.25+vn(p*4.1+3.3)*.125+vn(p*8.2)*.0625;}
`;
export { NOISE };
const WEATHER = 'uniform float uWet,uRain,uSnow,uSeason,uSSR;uniform sampler2D uPrev,uPrevD;uniform mat4 uPrevVP;\n';
/** Reflections on wet asphalt: march the previous frame's depth, fall back to the sky. */
const SSR = `
vec4 wetReflect(vec3 W,vec3 R){ float t=.45; vec4 o=vec4(0.); float pt=0.; for(int i=0;i<18;i++){ vec4 c=uPrevVP*vec4(W+R*t,1.); if(c.w<=0.) break; vec2 q=c.xy/c.w*.5+.5; if(q.x<0.||q.x>1.||q.y<0.||q.y>1.) break; float d=textureLod(uPrevD,q,0.).r,z=(.15*30000.)/(30000.-d*(30000.-.15)); if(c.w>z){ if(c.w-z<1.2+t*.45){ float a=pt,b=t; for(int k=0;k<4;k++){ float m=(a+b)*.5; vec4 e=uPrevVP*vec4(W+R*m,1.); vec2 u=e.xy/e.w*.5+.5; float y=(.15*30000.)/(30000.-textureLod(uPrevD,u,0.).r*(30000.-.15)); if(e.w>y) b=m; else { a=m; } q=u; } vec2 f=smoothstep(vec2(0.),vec2(.12,.08),q)*smoothstep(vec2(0.),vec2(.12,.08),1.-q); o=vec4(min(textureLod(uPrev,q,0.).rgb,vec3(6.)),f.x*f.y); } break; } pt=t; t*=1.36; } return o; }
float drops(vec2 p){ float r=0.; for(int i=0;i<2;i++){ vec2 c=floor(p),f=fract(p)-.5; float h=h21(c+float(i)*17.); float a=fract(uTime*1.6+h); vec2 o=(vec2(h,h21(c+3.))-.5)*.5; float d=length(f-o); r+=sin((d-a*.45)*60.)*smoothstep(.08,.0,abs(d-a*.45))*(1.-a); p=p*1.3+4.7; } return r; }
`;
function patch(mat, o) {
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, o.uniforms || {});
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + (o.vpars || '')).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + (o.vmain || ''));
    if (o.vnormal) s.vertexShader = s.vertexShader.replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n' + o.vnormal);
    let f = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uNight,uTime,uGlow;uniform vec3 uSun,uSunCol;\n' + NOISE + (o.fpars || ''));
    for (const [k, v] of Object.entries(o.f || {})) f = f.replace(`#include <${k}>`, v.includes('#include') ? v : `#include <${k}>\n${v}`);
    s.fragmentShader = f;
  };
  mat.customProgramCacheKey = () => o.key; return mat;
}
/** Size in metres of each facade layer (two bays by two floors, or two bays of a ground floor). */
export const TILE = [[4.4, 6.2], [6.4, 6.4], [6.8, 5.8], [6.4, 7.2], [6, 8], [6.4, 7.2], [6, 8], [6, 7.6], [6, 8.4], [6, 7.2], [5.8, 6.8], [6, 5.5], [4, 4], [6, 6], [7, 5], [7, 5], [7, 5], [7, 5], [7, 5], [7, 5], [6.4, 5], [4.8, 6.6], [7, 7.4], [4.4, 8.2], [4.6, 6.2], [4.8, 8], [6.4, 5.8], [7.2, 6.4], [5.6, 6.2], [6.4, 7.2], [4.4, 6.2], [5.6, 4.6], [7, 5], [7.4, 5], [7.2, 5], [5.6, 4.4], [7, 5], [3.2, 1.6], [5.6, 4.4], [5.6, 4.4]];
const SZ = `const vec2 SZ[${TILE.length}]=vec2[${TILE.length}](${TILE.map(t => `vec2(${t.map(v => v.toFixed(2))})`)});`;
export function facadeMaterial(tFac, tNor) {
  const m = new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 1, metalness: 0 });
  return patch(m, {
    key: 'facade', uniforms: { tFac: { value: tFac }, tNor: { value: tNor } },
    vpars: 'attribute vec3 aU;attribute vec4 aI;attribute vec4 aT;varying vec3 vU;flat varying vec4 vI;varying vec3 vT;varying vec3 vW;varying vec3 vWN;',
    vmain: 'vU=aU;vI=aI;vT=aT.rgb*2.;vW=(modelMatrix*vec4(position,1.)).xyz;vWN=mat3(modelMatrix)*normal;',
    fpars: SZ + 'uniform float uSnow,uOver,uPom;precision highp sampler2DArray;uniform sampler2DArray tFac,tNor;varying vec3 vU;flat varying vec4 vI;varying vec3 vT;varying vec3 vW;varying vec3 vWN;float gGlass,gMetal,gRough;vec2 gN;vec3 gEmi;float gSh;',
    f: {
      map_fragment: `
{ float L=floor(vI.x+.5),sd=vI.y; float dist=length(vViewPosition); vec3 N=normalize(vWN); gEmi=vec3(0.); gSh=1.; bool gf=L>13.5&&L<20.5||L>30.5; vec2 U=vU.xy,gx=dFdx(vU.xy),gy=dFdy(vU.xy); float ly=min(L,39.);
  // relief: the wall is stored with its depth, so sills, columns and window recesses shift and shade each other as one passes
  if(L<45.&&uPom>.5&&dist<80.&&abs(N.y)<.1){ vec3 T=vec3(N.z,0.,-N.x),V=normalize(vW-cameraPosition); float vn0=max(-dot(V,N),0.),k=(1.-smoothstep(45.,80.,dist))*smoothstep(.02,.34,vn0); vec2 sz=SZ[int(L)],dv=vec2(dot(V,T),V.y)/max(vn0,.19)*1.1*k/sz; float d=0.,h=0.,pd=0.; const float D0=.4545;
    for(int i=0;i<=22;i++){ d=float(i)/22.; vec2 q=U+dv*(d-D0); if(gf) q.y=clamp(q.y,.003,.997); h=textureLod(tNor,vec3(q.x,1.-q.y,ly),0.).a; if(d>=h) break; pd=d; }
    for(int i=0;i<5;i++){ float m=(pd+d)*.5; vec2 q=U+dv*(m-D0); if(gf) q.y=clamp(q.y,.003,.997); if(m>=textureLod(tNor,vec3(q.x,1.-q.y,ly),0.).a) d=m; else pd=m; }
    float dd=d; U+=dv*(dd-D0); if(gf) U.y=clamp(U.y,.003,.997);
    float ln=dot(uSun,N); if(ln>.03&&uNight<.5){ vec2 s=vec2(dot(uSun,T),uSun.y)/max(ln,.15)*1.1/sz; float o=0.; for(int i=1;i<=7;i++){ float e=dd*(1.-float(i)/7.5); vec2 q=U+s*(dd-e); if(gf) q.y=min(q.y,.997); o=max(o,e-textureLod(tNor,vec3(q.x,1.-q.y,ly),0.).a); } gSh=1.-smoothstep(.02,.07,o)*k; } }
  vec3 suv=vec3(U.x,1.-U.y,ly); vec4 c=textureGrad(tFac,suv,vec2(gx.x,-gx.y),vec2(gy.x,-gy.y)); c.rgb=mix(vec3(dot(c.rgb,vec3(.3,.5,.2))),c.rgb,.92)*1.16; vec3 nn=textureGrad(tNor,suv,vec2(gx.x,-gx.y),vec2(gy.x,-gy.y)).xyz;
  if(L>45.){ float n=fbm(vW.xz*.35+sd),q=vn(vW.xz*9.); vec3 b=mix(vec3(.13,.128,.125),vec3(.36,.35,.335),smoothstep(.2,.8,fract(sd*.137)))*vT; b*=.75+.4*n+.12*q; vec2 g=abs(fract(vW.xz/vec2(2.4,12.))-.5); b*=1.-.18*smoothstep(.485,.5,max(g.x,g.y))*step(dist,140.); b=mix(b,vec3(.46,.49,.54),smoothstep(.15,.6,uSnow+n*.35-.2)*step(.3,vWN.y)); diffuseColor.rgb=b; gGlass=0.; gN=vec2(0.); gRough=.93; gMetal=0.; }
  else { gGlass=nn.z; gN=nn.xy*2.-1.; bool cw=L>5.5&&L<8.5||L==27., sf=gf&&(L<19.5&&L!=18.||L==32.||L==36.); /* shop and lobby fronts, bright inside */ vec3 base=c.rgb*vT;
    float w=fbm(vec2(U.x*1.3+vW.x*.05+vW.z*.05,vW.y*.12)+sd); base*=.80+.42*w; base*=mix(.82,1.,smoothstep(0.,3.,vU.z));
    vec2 cell=gf?vec2(U.x*2.,U.y):U*2.; vec2 id=floor(cell),p=fract(cell); float r=h21(id+sd*1.37+floor(vW.xz*.01)),r2=h21(id*1.7+sd*.71+3.);
    vec3 T=vec3(N.z,0.,-N.x),V=normalize(vW-cameraPosition); vec3 d=vec3(dot(V,T),V.y,max(-dot(V,N),.02))/vec3(3.2,gf?4.6:3.4,gf?7.:4.6); 
    vec3 tt=vec3((d.x>0.?1.-p.x:p.x)/max(abs(d.x),1e-4),(d.y>0.?1.-p.y:p.y)/max(abs(d.y),1e-4),1./d.z); float tm=min(tt.x,min(tt.y,tt.z)); vec3 h=vec3(p,0.)+d*tm;
    vec3 wall=mix(vec3(.75,.68,.56),mix(vec3(.45,.52,.6),vec3(.62,.36,.26),step(.7,r2)),r2*.8); vec3 inr=wall;
    if(tm==tt.y) inr=d.y>0.?vec3(.85):vec3(.26,.19,.13); else if(tm==tt.x) inr*=.72; else { vec2 q=h.xy; float fur=step(q.y,.18+.3*h21(floor(vec2(q.x*4.,sd))+id)); inr=mix(inr,inr*vec3(.35,.3,.28),fur); if(sf){ vec2 s=floor(vec2(q.x*9.,q.y*6.)); inr=mix(inr,vec3(h21(s+id),h21(s+id+3.),h21(s+id+7.))*.9,.55*step(.1,fract(q.y*6.))); } }
    if(gf&&(L<16.5||L==32.)){ vec2 w=p+d.xy*min(tm,.9/max(d.z,.02))*.22; float ty=floor(r2*5.); vec3 hue=.5+.45*cos(6.283*(r+vec3(0.,.33,.67))); // window display, a step behind the glass
      if(ty<1.){ vec2 c=vec2(fract(w.x*3.)-.5,w.y); float bd=min(length((c-vec2(0.,.62))*vec2(1.6,1.)) -.055, max(abs(c.x)-.13+.10*abs(c.y-.45),abs(c.y-.36)-.20)); inr=mix(inr,mix(hue,vec3(.9),step(.55,w.y))*.8,smoothstep(.012,-.012,bd)); } // mannequins
      else if(ty<2.){ vec2 c=fract(vec2(w.x*2.,w.y*1.4)); float f=step(.08,c.x)*step(c.x,.92)*step(.12,c.y)*step(c.y,.86); inr=mix(inr,mix(hue,vec3(.95,.93,.88),step(.55,c.y+.2*sin(c.x*9.+r*20.)))*.85,f*.9); } // posters
      else if(ty<3.){ vec2 c=vec2(fract(w.x*7.)-.5,fract(w.y*4.)-.35); inr=mix(inr,.5+.45*cos(6.283*(h21(floor(vec2(w.x*7.,w.y*4.))+id)+vec3(0.,.3,.6))),smoothstep(.36,.30,length(c*vec2(1.,1.3)))*step(w.y,.78)); } // goods on shelves
      else if(ty<4.){ float ln=smoothstep(.02,.008,abs(length((w-vec2(.5,.68))*vec2(1.,2.1))-.26)); inr=mix(inr,hue*1.6,ln); gEmi+=gGlass*hue*ln*(.5+uNight); } // neon ring
    }
    inr*=1./(1.+h.z*1.6); float bl=(cw||sf)?0.:r*r*.95; float isb=step(1.-bl,p.y); vec3 blc=mix(vec3(.78,.74,.66),vec3(.55,.53,.5),step(.6,r2))*(.9+.1*sin(p.y*110.)*step(dist,40.));
    float lod=smoothstep(90.,240.,dist); inr=mix(inr,vec3(.36,.33,.29),lod); inr=mix(inr,blc,isb*(1.-lod*.5)); 
    float occ=h21(id*3.1+sd); float P=gf?.86:cw?.42:.36; float lit=step(occ,P)*uNight; vec3 lc=mix(vec3(1.,.70,.38),vec3(1.,.90,.74),step(.55,r2)); if(cw) lc=mix(lc,vec3(.86,.94,1.),.55);
    vec3 gl=inr*(isb>.5?.6:.24)*(sf?1.9:1.); gEmi+=gGlass*inr*lc*lit*(gf?1.25:.28+.5*r); if(sf) gEmi+=gGlass*inr*vec3(1.,.93,.80)*(.30+.20*uOver)*(1.-uNight)*step(occ,.9)*(1.-h.z*.35); 
    vec3 refl=cw?c.rgb*3.4*vT+vec3(.16,.19,.21):vec3(.30,.33,.36); gl=mix(gl,refl,cw?.62:sf?.16:.26); 
    diffuseColor.rgb=mix(base,gl,gGlass); gMetal=gGlass*(cw?.82:.35)+(1.-gGlass)*(cw?.35:0.); gRough=mix(cw?.38:.87,cw?.07+.05*r:.06,gGlass); gN+=gGlass*(vec2(r,r2)-.5)*(cw?.022:.04);
    gEmi+=base*(1.-gGlass)*vec3(1.,.66,.36)*uNight*.42*exp(-vU.z/11.)+(gf&&vI.z>.5?base*uNight*.3:vec3(0.)); }
}`,
      roughnessmap_fragment: 'roughnessFactor=gRough;', metalnessmap_fragment: 'metalnessFactor=gMetal;',
      normal_fragment_begin: `{ vec3 N=normalize(vWN); if(dot(N,vW-cameraPosition)>0.) N=-N; vec3 T=vec3(N.z,0.,-N.x); vec3 q=N; if(abs(N.y)<.5) q=normalize(T*gN.x+vec3(0,1,0)*gN.y+N*sqrt(max(.05,1.-dot(gN,gN)))); normal=normalize((viewMatrix*vec4(q,0.)).xyz); }`,
      emissivemap_fragment: 'totalEmissiveRadiance+=gEmi;',
      aomap_fragment: '{ reflectedLight.directDiffuse*=gSh; reflectedLight.directSpecular*=gSh; float o=smoothstep(-4.,48.,vU.z); reflectedLight.indirectDiffuse*=mix(.6,1.,o); reflectedLight.indirectSpecular*=mix(.4,1.,o); }',
    }
  });
}
/** Real openings in the ground (x, z, half width, half depth, cos, sin of the street grid): Rockefeller Center's sunken plaza and the two memorial pools. */
const HOLES = [[599.36, -70.86, 18.6, 11], [-2336.4, 5092.9, 27.3, 27.3], [-2328.3, 5216.2, 27.3, 27.3]];
const HOLE = HOLES.map(([x, z, a, b]) => `{ vec2 q=vW.xz-vec2(${x.toFixed(2)},${z.toFixed(2)}); if(abs(q.x*.87546-q.y*-.48328)<${a.toFixed(2)}&&abs(q.x*-.48328+q.y*.87546)<${b.toFixed(2)}) discard; }`).join('');
export function groundMaterial(map, detail) {
  const m = new THREE.MeshStandardMaterial({ map, roughness: .95, metalness: 0, alphaTest: .5 });
  if (detail) { m.polygonOffset = true; m.polygonOffsetFactor = -1; m.polygonOffsetUnits = -4; }
  return patch(m, {
    key: 'ground' + (detail ? 1 : 0), vpars: 'varying vec3 vW;', vmain: 'vW=(modelMatrix*vec4(position,1.)).xyz;', fpars: WEATHER + SSR + 'varying vec3 vW;float gW,gA,gP,gS;float bn(vec2 p,float q){float w=max(length(dFdx(p)),length(dFdy(p)))*q;return w>.75?0.:(vn(mat2(.829,.559,-.559,.829)*p*q)-.5)*(1.-smoothstep(.2,.7,w));}',
    f: {
      map_fragment: HOLE + `{ vec3 c=diffuseColor.rgb; gW=smoothstep(.05,.09,c.b-c.r)*step(c.r,.06); float l=dot(c,vec3(.33)); float gr=smoothstep(.02,.06,c.g-max(c.r,c.b)); gA=(1.-smoothstep(.15,.21,l))*(1.-gr); float d=length(vViewPosition); float k=1.-smoothstep(12.,60.,d);
 float n=fbm(vW.xz*.09),f=.5+bn(vW.xz,38.)*.6+bn(vW.xz,90.)*.4; c*=.84+.36*n; c*=mix(1.,.80+.42*vn(vW.xz*.028+4.),gA); c*=1.+k*(f-.5)*(gA>.5?.3:.22); 
 if(gr>.01){ float b=bn(vW.xz,48.)*.5+bn(vW.zx,17.)*.45+bn(vW.xz,6.)*.3; c*=1.+gr*b*.9; c=mix(c,c*vec3(1.18,1.05,.7),gr*smoothstep(.45,.75,fbm(vW.xz*.03+9.))*.6); }
 if(gr>.01){ vec3 t=uSeason<.5?vec3(.95,1.12,.8):uSeason<1.5?vec3(1.):uSeason<2.5?vec3(1.35,1.02,.66):vec3(1.25,1.0,.78); c*=mix(vec3(1.),t,gr); if(uSeason>1.5&&uSeason<2.5){ vec2 q=vW.xz*7.; float lf=step(.80,h21(floor(q)+floor(vW.zx*.7)))*smoothstep(.42,.6,fbm(vW.xz*.06+3.)); c=mix(c,mix(vec3(.42,.16,.03),vec3(.55,.36,.05),h21(floor(q)+2.)),lf*gr*smoothstep(.45,.2,length(fract(q)-.5))*(1.-smoothstep(15.,60.,d))); } }
 gS=smoothstep(.05,.55,uSnow*1.25-(gA>.5?.86:.12)-(n-.45)*.8)*(1.-gW); c=mix(c,vec3(.46,.49,.54)*(.86+.14*f),gS);
 gP=uWet>.01?smoothstep(.50,.60,fbm(vW.xz*.22+1.7)+uWet*.10-.03)*(1.-gr)*(1.-gS)*uWet:0.; float wt=uWet*(1.-gS); c*=mix(1.,gr>.3?.8:.58,wt); c*=mix(1.,.72,gP);
 diffuseColor.rgb=mix(c,vec3(.02,.05,.06),gW); }`,
      roughnessmap_fragment: 'roughnessFactor=mix(mix(.95,.8,gA),.09,gW); { float gr=smoothstep(.02,.05,diffuseColor.g-max(diffuseColor.r,diffuseColor.b)); roughnessFactor=mix(roughnessFactor,mix(mix(.42,.30,gA),.06,gP),uWet*(1.-gS)*(1.-gr)*(1.-gW)); }',
      normal_fragment_begin: '{ vec2 q=vW.xz; float e=.05; vec2 g; float d=length(vViewPosition); if(gW>.5){ vec2 t=vec2(uTime*.35,uTime*.2); g=vec2(vn(q*1.4+t+vec2(e,0))-vn(q*1.4+t-vec2(e,0)),vn(q*1.4+t+vec2(0,e))-vn(q*1.4+t-vec2(0,e)))*.8; } else { float k=(1.-smoothstep(4.,18.,d))*.07; g=vec2(vn(q*30.+vec2(.3,0))-vn(q*30.-vec2(.3,0)),vn(q*30.+vec2(0,.3))-vn(q*30.-vec2(0,.3)))*k*(1.-.95*gP); if(uRain>.05&&d<26.){ float r0=drops(q*2.2); g+=vec2(r0,drops(q.yx*2.2+5.))*.05*uRain*(gP*.8+.2)*(1.-smoothstep(10.,26.,d)); } } normal=normalize(normal-(viewMatrix*vec4(g.x,0.,g.y,0.)).xyz); }',
      emissivemap_fragment: 'totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.70,.42)*uNight*.55;',
      aomap_fragment: `reflectedLight.indirectDiffuse*=.85; float wt=uWet*(1.-gS)*(1.-gW); reflectedLight.indirectSpecular*=mix(mix(.3,.8,wt),1.,gW);
 if(uSSR>.5&&wt>.02){ vec3 V=normalize(vW-cameraPosition); vec3 N=normalize((vec4(normal,0.)*viewMatrix).xyz); vec3 Nn=normalize(mix(vec3(0.,1.,0.),N,mix(.35,.9,gP))); float ds=length(vW-cameraPosition); Nn.xz+=(vec2(vn(vW.xz*3.1),vn(vW.zx*3.3+9.))-.5)*mix(.05,.006,gP); vec3 Rf=reflect(V,normalize(Nn)); Rf.y=max(Rf.y,.02); vec4 h=wetReflect(vW+vec3(0.,.02,0.),normalize(Rf)); float F=.04+.96*pow(1.-max(dot(-V,normalize(Nn)),0.),5.); float k=h.a*wt*(1.-smoothstep(70.,160.,ds)); reflectedLight.indirectSpecular=mix(reflectedLight.indirectSpecular,h.rgb*F*mix(.55,1.,gP),k); }`
    }
  });
}
export const waterMaterial = () => patch(new THREE.MeshStandardMaterial({ color: 0x0f2a33, roughness: .16, metalness: .1 }), {
  key: 'water', vpars: 'varying vec3 vW;', vmain: 'vW=(modelMatrix*vec4(position,1.)).xyz;', fpars: 'varying vec3 vW;float wv(vec2 q){return vn(q*.05+uTime*.12)*2.2+vn(q*.21-uTime*.3)*.9+vn(q*.7+uTime*.6)*.35+vn(q*2.1-uTime)*.12;}',
  f: { map_fragment: HOLE, normal_fragment_begin: '{ float d=length(vViewPosition),e=.25+d*.002; vec2 q=vW.xz; float k=.42/(1.+d*.0016); vec2 g=vec2(wv(q+vec2(e,0))-wv(q-vec2(e,0)),wv(q+vec2(0,e))-wv(q-vec2(0,e)))/(2.*e)*k; normal=normalize((viewMatrix*vec4(-g.x,1.,-g.y,0.)).xyz); }' }
});
/** Road paint and covers from marks.js. */
export const markMaterial = () => { const m = new THREE.MeshStandardMaterial({ roughness: .8, metalness: 0, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -12, side: THREE.DoubleSide }); return patch(m, {
  key: 'mark', vpars: 'attribute vec4 aC;varying vec4 vC;varying vec3 vW;varying vec2 vQ;', vmain: 'vC=aC;vQ=uv;vW=(modelMatrix*vec4(position,1.)).xyz;', vnormal: 'objectNormal=vec3(0.,1.,0.);',
  fpars: 'uniform float uWet,uSnow;varying vec4 vC;varying vec3 vW;varying vec2 vQ;float gM,gK;float sg(vec2 p,vec2 a,vec2 b){vec2 u=p-a,v=b-a;return length(u-v*clamp(dot(u,v)/dot(v,v),0.,1.));}',
  f: { map_fragment: `{ float K=floor(vC.a*255.+.5); gK=step(8.5,K); float d=length(vViewPosition),a=1.; vec3 c=vC.rgb; vec2 q=vQ,p=q-.5; float n=fbm(vW.xz*2.3),g=vn(vW.xz*38.); gM=0.;
 if(K<.5){ a=.90*smoothstep(.12,.40,n+.30*g+.10); a=mix(a,.80,smoothstep(20.,70.,d)); c*=c*(.86+.14*g); }
 else if(K<1.5){ float r=length(p)*2.; a=smoothstep(1.,.96,r); vec2 u=fract(p*13.)-.5; float dots=smoothstep(.30,.22,length(u)); c=vec3(.055,.053,.05)*(1.+.9*dots*step(r,.80)); c=mix(c,vec3(.11,.105,.10),smoothstep(.05,.0,abs(r-.88))); c*=1.-.6*smoothstep(.03,.0,abs(r-.96)); gM=.55; }
 else if(K<2.5){ vec2 e=smoothstep(vec2(.5),vec2(.47),abs(p)+.02*(vn(vW.xz*3.)-.5)); a=.78*e.x*e.y; c=mix(vec3(.045,.045,.047),vec3(.125,.123,.12),step(.62,fract(vC.r*91.+floor(vW.x*.05+vW.z*.031)*.37)))*(1.+.35*g); float r=min(.5-abs(p.x),.5-abs(p.y)); a=max(a,.85*smoothstep(.028,.012,r)*step(0.,r)); }
 else if(K<3.5){ float w=p.x+.16*sin(p.y*7.+vW.x)+.10*(vn(vec2(p.y*16.,floor(vW.x*.1)))-.5)*2.; float br=q.y>.45?abs(p.x-.5*(q.y-.45)+.16*sin(3.2)-.02+.07*(vn(vec2(p.y*19.,3.))-.5)):1.; float l=min(abs(w),br); a=smoothstep(.0085,.002,l)*.85*(1.-smoothstep(12.,34.,d))*smoothstep(.5,.40,abs(p.y)); c=vec3(.016); }
 else if(K<4.5){ vec2 e=step(abs(p),vec2(.48)); a=e.x*e.y; float s=step(.5,fract(q.y*9.)),f=step(.42,max(abs(p.x),abs(p.y))); c=mix(vec3(.006),vec3(.10,.095,.09),max(s*step(.04,abs(p.x)),f)); gM=.5; }
 else if(K<5.5){ vec2 u=vec2(p.x,p.y*1.65); float w=.030; float s=min(abs(length(u-vec2(0.,.42))-.20),abs(length(u-vec2(0.,-.42))-.20)); s=min(s,min(sg(u,vec2(0.,-.42),vec2(.0,.10)),min(sg(u,vec2(0.,.10),vec2(0.,.42)),sg(u,vec2(-.17,.16),vec2(.17,.16))))); a=smoothstep(w+.012,w-.004,s)*.9; c*=c; }
 else if(K>9.5){ a=.72*smoothstep(.10,.55,n+.35*g+.12); a=mix(a,.62,smoothstep(20.,70.,d)); c*=c*(.8+.25*g); }
 else if(K>8.5){ vec2 u=vec2(q.y/.135,q.x/.27); u.y+=.5*mod(floor(u.x),2.); vec2 id=floor(u),f=abs(fract(u)-.5); float j=smoothstep(.5,.36,f.x)*smoothstep(.5,.43,f.y),h=h21(id),fd=1.-smoothstep(10.,45.,d); float v=mix(.72,mix(.22,.72+.62*h,j)+.18*g*j,fd); c=mix(vec3(.128,.122,.115),vec3(.165,.145,.122),h21(id+7.)*fd)*v*(.72+.5*n); a=1.; }
 else { vec2 u=p; bool st=K<6.5; float s; if(st) s=min(sg(u,vec2(0.,-.46),vec2(0.,.22)) -.055, max(abs(u.x)-.30*(.46-u.y)/.26,max(.20-u.y,u.y-.46))); else { float k=K<7.5?-1.:1.; u.x*=k; s=min(min(sg(u,vec2(-.12,-.46),vec2(-.12,.16)),sg(u,vec2(-.12,.16),vec2(.16,.16)))-.055, max(max(.12-u.x,u.x-.44),abs(u.y-.16)-.20*(.44-u.x)/.32)); } a=smoothstep(.012,-.006,s)*.88*smoothstep(.12,.4,n+.3*g+.12); c*=c; }
 a*=1.-smoothstep(.15,.6,uSnow*1.2-(n-.4)); c*=mix(1.,.72-.2*gK,uWet); diffuseColor=vec4(c,a); if(a<.02) discard; }`,
    normal_fragment_begin: 'normal=normalize(vNormal);', roughnessmap_fragment: 'roughnessFactor=mix(mix(.82,.45,gM),.25+.35*gK,uWet*.8);', metalnessmap_fragment: 'metalnessFactor=gM;', emissivemap_fragment: 'totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.72,.45)*uNight*.5;', aomap_fragment: 'reflectedLight.indirectDiffuse*=.85;reflectedLight.indirectSpecular*=1.-.75*gK;' } }); };
export const kerbMaterial = () => patch(new THREE.MeshStandardMaterial({ color: 0x9a968c, roughness: .9, side: THREE.DoubleSide }), {
  key: 'kerb', vpars: 'varying vec3 vW;', vmain: 'vW=(modelMatrix*vec4(position,1.)).xyz;', fpars: 'uniform float uWet,uSnow;varying vec3 vW;',
  f: { map_fragment: '{ float n=fbm(vW.xz*3.); diffuseColor.rgb*=.72+.5*n; diffuseColor.rgb*=mix(1.,.66,uWet); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.46,.49,.54),smoothstep(.1,.6,uSnow*1.2-(n-.3))*step(.5,normalize(vNormal).y)); }', normal_fragment_begin: 'normal=normalize(vNormal);', roughnessmap_fragment: 'roughnessFactor=mix(.9,.35,uWet);', emissivemap_fragment: 'totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.70,.42)*uNight*.55;', aomap_fragment: 'reflectedLight.indirectDiffuse*=.85;' }
});
const PALETTE = `vec3 pal(float c,float s){ float r=fract(s*7.31+c*.37); if(c<2.5){ vec3 a[8]=vec3[8](vec3(.05,.06,.08),vec3(.55,.53,.5),vec3(.06,.12,.25),vec3(.42,.06,.06),vec3(.28,.22,.14),vec3(.08,.2,.14),vec3(.6,.42,.12),vec3(.18,.2,.24)); return a[int(r*7.99)]; } if(c<3.5){ vec3 a[4]=vec3[4](vec3(.03,.035,.05),vec3(.06,.09,.17),vec3(.2,.17,.12),vec3(.1,.1,.11)); return a[int(r*3.99)]; } if(c<4.5){ vec3 a[5]=vec3[5](vec3(.58,.36,.25),vec3(.42,.24,.15),vec3(.2,.1,.06),vec3(.66,.45,.33),vec3(.1,.055,.035)); return a[int(r*4.99)]; } if(c<5.5){ vec3 a[4]=vec3[4](vec3(.015,.012,.01),vec3(.09,.045,.02),vec3(.32,.2,.08),vec3(.3,.29,.28)); return a[int(r*3.99)]; } if(c<6.5) return r<.5?vec3(.6):vec3(.04); return r<.4?vec3(.05):r<.7?vec3(.3,.12,.04):vec3(.05,.1,.2);}`;
/** Everything instanced: vehicles, furniture, pedestrians. aM = rough, metal, emission code, tint code. */
export function propMaterial(ped) {
  return patch(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 0, side: ped ? THREE.FrontSide : THREE.DoubleSide }), {
    key: 'prop' + (ped ? 1 : 0),
    vpars: `attribute vec4 aM;attribute vec4 iT;varying vec4 vM;flat varying vec4 vI;${ped ? 'attribute float aPart;' : ''}`,
    vmain: `vM=aM;vI=iT;` + (ped ? `{ float a=0.,y=0.; if(aPart>.5){ float s=mod(aPart,2.)<.5?-1.:1.; bool leg=aPart<2.5; a=sin(iT.x)*s*(leg?.46:-.40)*iT.y; if(iT.z>.5&&aPart>3.5) a=-1.15; y=leg?.88:1.38; float c=cos(a),n=sin(a); vec2 q=vec2(transformed.y-y,transformed.z); transformed.y=y+q.x*c-q.y*n; transformed.z=q.x*n+q.y*c; if(leg){ float k=max(0.,-a*1.0)*smoothstep(.5,.1,transformed.y); transformed.y+=k*.2; } } transformed.y+=abs(cos(iT.x))*.03*iT.y; }` : ''),
    fpars: 'varying vec4 vM;flat varying vec4 vI;uniform float uSnow;' + PALETTE,
    f: {
      color_fragment: `{ float c=floor(vM.w+.5); if(c>.5&&c<1.5) diffuseColor.rgb=vI.rgb; else if(c>1.5) diffuseColor.rgb=pal(c,vI.w); }`,
      roughnessmap_fragment: 'roughnessFactor=vM.x/255.;', metalnessmap_fragment: 'metalnessFactor=vM.y/255.;',
      emissivemap_fragment: `{ float e=floor(vM.z+.5); vec3 c=diffuseColor.rgb; float k=0.; if(e>.5){ if(e<1.5) k=.7+1.2*uNight; else if(e<2.5) k=.02+5.*uNight; else if(e<3.5) k=.25+6.*uNight; else if(e<4.5) k=.3+2.2*uNight; else if(e<7.5){ bool on=abs(vI.w-(e-5.))<.5; k=on?4.5:0.; if(!on) diffuseColor.rgb*=.12; } else k=.25+1.*uNight; } totalEmissiveRadiance+=c*k+diffuseColor.rgb*vec3(1.,.68,.38)*uNight*.4; }`,
      aomap_fragment: 'reflectedLight.indirectDiffuse*=.72;'
    }
  });
}
export const leafMaterial = (map, imp) => {
  const m = patch(new THREE.MeshStandardMaterial({ map, alphaTest: imp ? .4 : .42, side: THREE.DoubleSide, roughness: 1, envMapIntensity: .3 }), {
    key: 'leaf' + (imp ? 1 : 0), vpars: 'varying vec3 vW;uniform float uTime;', vmain: imp ? 'vW=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;' : 'vW=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz; float sw=sin(uTime*1.3+vW.x*.4+vW.z*.3)*.05+sin(uTime*3.1+position.x*3.+vW.x)*.02; transformed.xz+=sw*smoothstep(2.,7.,position.y);',
    fpars: 'varying vec3 vW;uniform float uBare,uSnow;float gLeaf;', f: { map_fragment: `#include <map_fragment>\n{ float g=step(diffuseColor.r*1.02,diffuseColor.g),l=dot(diffuseColor.rgb,vec3(.3,.6,.1)); gLeaf=g; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(l*${imp ? '5.0' : '3.3'}),g); }\n` + '', color_fragment: '/*#include*/ diffuseColor.rgb*=mix(vec3(1.),vColor.rgb,gLeaf); ' + (imp ? 'if(uBare>.5&&vMapUv.y>.30&&(h21(floor(vMapUv*vec2(190.,64.)))<.62)) discard; if(uBare>.5) diffuseColor.rgb=mix(vec3(.15,.12,.10),vec3(.7,.73,.78),uSnow*.6*step(.5,h21(floor(vMapUv*vec2(190.,64.))+3.)));' : 'diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.46,.49,.54),uSnow*.55);'), normal_fragment_begin: 'normal=normalize(vNormal);', emissivemap_fragment: 'totalEmissiveRadiance+=diffuseColor.rgb*(uSunCol*pow(max(dot(normalize(vW-cameraPosition),uSun),0.),3.)*.25+vec3(1.,.68,.38)*uNight*.07);', aomap_fragment: imp ? 'reflectedLight.indirectDiffuse*=.8;reflectedLight.directDiffuse*=.62;' : 'reflectedLight.indirectDiffuse*=.8;reflectedLight.directSpecular*=.2;' }
  }); return m;
};
export function skyMaterial() {
  return new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { ...U, uZen: { value: new THREE.Color() }, uHor: { value: new THREE.Color() }, uCloud: { value: new THREE.Color() } },
    vertexShader: 'varying vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
    fragmentShader: `varying vec3 vD;uniform vec3 uZen,uHor,uCloud,uSun,uSunCol,uFogSun;uniform float uNight,uTime,uOver;${NOISE}
void main(){ vec3 d=normalize(vD); float y=max(d.y,0.); vec3 c=mix(uHor,uZen,1.-pow(1.-y,3.2)); float s=max(dot(d,uSun),0.); c+=uFogSun*(pow(s,6.)*.16+pow(s,48.)*.35)*(1.-uNight)*(1.-uOver*.9); c+=uSunCol*smoothstep(.99965,.99985,s)*28.*(1.-uNight)*(1.-uOver);
 if(d.y>.02){ vec2 q=d.xz/(d.y+.12); vec2 w=q*1.1+uTime*.004; float f=fbm(w*1.6+fbm(w*3.)*.9); float a=smoothstep(.46-.42*uOver,.74-.34*uOver,f)*smoothstep(.02,.22-.12*uOver,d.y); float sh=fbm(w*1.6+uSun.xz*.25+fbm(w*3.)*.9); vec3 cc=uCloud*(.72+.75*clamp(f-sh+.35,0.,1.))+uFogSun*pow(s,8.)*.5*(1.-uOver); c=mix(c,cc,a*(.82+.16*uOver));
  c+=vec3(.8,.88,1.)*step(.9975,h21(floor(d.xz/(d.y+.6)*260.)))*uNight*smoothstep(.1,.5,d.y)*(1.-a)*.55; }
 gl_FragColor=vec4(c,1.); }`
  });
}
