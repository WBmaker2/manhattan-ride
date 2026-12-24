import * as THREE from 'three';
export const U = { uNight: { value: 0 }, uTime: { value: 0 }, uSun: { value: new THREE.Vector3(0, 1, 0) }, uSunCol: { value: new THREE.Color(1, 1, 1) }, uFogSun: { value: new THREE.Color(1, .9, .7) }, uGlow: { value: 0 } };
THREE.ShaderChunk.fog_pars_fragment = `#ifdef USE_FOG
uniform vec3 fogColor; varying float vFogDepth; uniform float fogDensity;
#endif`;
const NOISE = `
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){return vn(p)*.5+vn(p*2.03+7.1)*.25+vn(p*4.1+3.3)*.125+vn(p*8.2)*.0625;}
`;
export { NOISE };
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
export function facadeMaterial(tFac, tNor) {
  const m = new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 1, metalness: 0 });
  return patch(m, {
    key: 'facade', uniforms: { tFac: { value: tFac }, tNor: { value: tNor } },
    vpars: 'attribute vec3 aU;attribute vec4 aI;attribute vec4 aT;varying vec3 vU;flat varying vec4 vI;varying vec3 vT;varying vec3 vW;varying vec3 vWN;',
    vmain: 'vU=aU;vI=aI;vT=aT.rgb*2.;vW=(modelMatrix*vec4(position,1.)).xyz;vWN=mat3(modelMatrix)*normal;',
    fpars: 'precision highp sampler2DArray;uniform sampler2DArray tFac,tNor;varying vec3 vU;flat varying vec4 vI;varying vec3 vT;varying vec3 vW;varying vec3 vWN;float gGlass,gMetal,gRough;vec2 gN;vec3 gEmi;',
    f: {
      map_fragment: `
{ float L=floor(vI.x+.5),sd=vI.y; float dist=length(vViewPosition); vec3 suv=vec3(vU.x,1.-vU.y,min(L,20.));
  vec4 c=texture(tFac,suv); c.rgb=mix(vec3(dot(c.rgb,vec3(.3,.5,.2))),c.rgb,L==0.||L==11.||L==12.?.74:.88)*1.16; vec3 nn=texture(tNor,suv).xyz; vec3 N=normalize(vWN); gEmi=vec3(0.);
  if(L>20.5){ float n=fbm(vW.xz*.35+sd),q=vn(vW.xz*9.); vec3 b=mix(vec3(.13,.128,.125),vec3(.36,.35,.335),smoothstep(.2,.8,fract(sd*.137)))*vT; b*=.75+.4*n+.12*q; vec2 g=abs(fract(vW.xz/vec2(2.4,12.))-.5); b*=1.-.18*smoothstep(.485,.5,max(g.x,g.y))*step(dist,140.); diffuseColor.rgb=b; gGlass=0.; gN=vec2(0.); gRough=.93; gMetal=0.; }
  else { gGlass=nn.z; gN=nn.xy*2.-1.; bool cw=L>5.5&&L<8.5, gf=L>13.5; vec3 base=c.rgb*vT;
    float w=fbm(vec2(vU.x*1.3+vW.x*.05+vW.z*.05,vW.y*.12)+sd); base*=.80+.42*w; base*=mix(.82,1.,smoothstep(0.,3.,vU.z));
    vec2 cell=gf?vec2(vU.x*2.,vU.y):vU.xy*2.; vec2 id=floor(cell),p=fract(cell); float r=h21(id+sd*1.37+floor(vW.xz*.01)),r2=h21(id*1.7+sd*.71+3.);
    vec3 T=vec3(N.z,0.,-N.x),V=normalize(vW-cameraPosition); vec3 d=vec3(dot(V,T),V.y,max(-dot(V,N),.02))/vec3(3.2,gf?4.6:3.4,gf?7.:4.6); 
    vec3 tt=vec3((d.x>0.?1.-p.x:p.x)/max(abs(d.x),1e-4),(d.y>0.?1.-p.y:p.y)/max(abs(d.y),1e-4),1./d.z); float tm=min(tt.x,min(tt.y,tt.z)); vec3 h=vec3(p,0.)+d*tm;
    vec3 wall=mix(vec3(.75,.68,.56),mix(vec3(.45,.52,.6),vec3(.62,.36,.26),step(.7,r2)),r2*.8); vec3 inr=wall;
    if(tm==tt.y) inr=d.y>0.?vec3(.85):vec3(.26,.19,.13); else if(tm==tt.x) inr*=.72; else { vec2 q=h.xy; float fur=step(q.y,.18+.3*h21(floor(vec2(q.x*4.,sd))+id)); inr=mix(inr,inr*vec3(.35,.3,.28),fur); if(gf){ vec2 s=floor(vec2(q.x*9.,q.y*6.)); inr=mix(inr,vec3(h21(s+id),h21(s+id+3.),h21(s+id+7.))*.9,.55*step(.1,fract(q.y*6.))); } }
    inr*=1./(1.+h.z*1.6); float bl=(cw||gf)?0.:r*r*.95; float isb=step(1.-bl,p.y); vec3 blc=mix(vec3(.78,.74,.66),vec3(.55,.53,.5),step(.6,r2))*(.9+.1*sin(p.y*110.)*step(dist,40.));
    float lod=smoothstep(90.,240.,dist); inr=mix(inr,vec3(.36,.33,.29),lod); inr=mix(inr,blc,isb*(1.-lod*.5)); 
    float occ=h21(id*3.1+sd); float P=gf?.86:cw?.42:.36; float lit=step(occ,P)*uNight; vec3 lc=mix(vec3(1.,.70,.38),vec3(1.,.90,.74),step(.55,r2)); if(cw) lc=mix(lc,vec3(.86,.94,1.),.55);
    vec3 gl=inr*(isb>.5?.6:.24)*(gf?1.9:1.); gEmi=gGlass*inr*lc*lit*(gf?1.25:.28+.5*r); 
    vec3 refl=cw?c.rgb*3.4*vT+vec3(.16,.19,.21):vec3(.30,.33,.36); gl=mix(gl,refl,cw?.62:.22); 
    diffuseColor.rgb=mix(base,gl,gGlass); gMetal=gGlass*(cw?.82:.35)+(1.-gGlass)*(cw?.35:0.); gRough=mix(cw?.38:.87,cw?.07+.05*r:.06,gGlass); gN+=gGlass*(vec2(r,r2)-.5)*(cw?.022:.04);
    gEmi+=base*(1.-gGlass)*vec3(1.,.66,.36)*uNight*.42*exp(-vU.z/11.)+(gf&&vI.z>.5?base*uNight*.3:vec3(0.)); }
}`,
      roughnessmap_fragment: 'roughnessFactor=gRough;', metalnessmap_fragment: 'metalnessFactor=gMetal;',
      normal_fragment_begin: `{ vec3 N=normalize(vWN); if(dot(N,vW-cameraPosition)>0.) N=-N; vec3 T=vec3(N.z,0.,-N.x); vec3 q=N; if(abs(N.y)<.5) q=normalize(T*gN.x+vec3(0,1,0)*gN.y+N*sqrt(max(.05,1.-dot(gN,gN)))); normal=normalize((viewMatrix*vec4(q,0.)).xyz); }`,
      emissivemap_fragment: 'totalEmissiveRadiance+=gEmi;',
      aomap_fragment: '{ float o=smoothstep(-4.,48.,vU.z); reflectedLight.indirectDiffuse*=mix(.6,1.,o); reflectedLight.indirectSpecular*=mix(.4,1.,o); }',
    }
  });
}
export function groundMaterial(map, detail) {
  const m = new THREE.MeshStandardMaterial({ map, roughness: .95, metalness: 0, alphaTest: .5 });
  if (detail) { m.polygonOffset = true; m.polygonOffsetFactor = -1; m.polygonOffsetUnits = -4; }
  return patch(m, {
    key: 'ground' + (detail ? 1 : 0), vpars: 'varying vec3 vW;', vmain: 'vW=(modelMatrix*vec4(position,1.)).xyz;', fpars: 'varying vec3 vW;float gW,gA;float bn(vec2 p,float q){float w=max(length(dFdx(p)),length(dFdy(p)))*q;return w>.75?0.:(vn(mat2(.829,.559,-.559,.829)*p*q)-.5)*(1.-smoothstep(.2,.7,w));}',
    f: {
      map_fragment: `{ vec3 c=diffuseColor.rgb; gW=smoothstep(.05,.09,c.b-c.r)*step(c.r,.06); float l=dot(c,vec3(.33)); gA=1.-smoothstep(.07,.13,l); float gr=smoothstep(.02,.06,c.g-max(c.r,c.b)); float d=length(vViewPosition); float k=1.-smoothstep(12.,60.,d);
 float n=fbm(vW.xz*.09),f=.5+bn(vW.xz,38.)*.6+bn(vW.xz,90.)*.4; c*=.84+.36*n; c*=1.+k*(f-.5)*(gA>.5?.3:.22); 
 if(gr>.01){ float b=bn(vW.xz,48.)*.5+bn(vW.zx,17.)*.45+bn(vW.xz,6.)*.3; c*=1.+gr*b*.9; c=mix(c,c*vec3(1.18,1.05,.7),gr*smoothstep(.45,.75,fbm(vW.xz*.03+9.))*.6); }
 diffuseColor.rgb=mix(c,vec3(.02,.05,.06),gW); }`,
      roughnessmap_fragment: 'roughnessFactor=mix(mix(.95,.8,gA),.09,gW);',
      normal_fragment_begin: '{ vec2 q=vW.xz; float e=.05; vec2 g; float d=length(vViewPosition); if(gW>.5){ vec2 t=vec2(uTime*.35,uTime*.2); g=vec2(vn(q*1.4+t+vec2(e,0))-vn(q*1.4+t-vec2(e,0)),vn(q*1.4+t+vec2(0,e))-vn(q*1.4+t-vec2(0,e)))*.8; } else { float k=(1.-smoothstep(4.,18.,d))*.07; g=vec2(vn(q*30.+vec2(.3,0))-vn(q*30.-vec2(.3,0)),vn(q*30.+vec2(0,.3))-vn(q*30.-vec2(0,.3)))*k; } normal=normalize(normal-(viewMatrix*vec4(g.x,0.,g.y,0.)).xyz); }',
      emissivemap_fragment: 'totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.70,.42)*uNight*.55;',
      aomap_fragment: 'reflectedLight.indirectDiffuse*=.85;reflectedLight.indirectSpecular*=mix(.3,1.,gW);'
    }
  });
}
export const waterMaterial = () => patch(new THREE.MeshStandardMaterial({ color: 0x0f2a33, roughness: .16, metalness: .1 }), {
  key: 'water', vpars: 'varying vec3 vW;', vmain: 'vW=(modelMatrix*vec4(position,1.)).xyz;', fpars: 'varying vec3 vW;float wv(vec2 q){return vn(q*.05+uTime*.12)*2.2+vn(q*.21-uTime*.3)*.9+vn(q*.7+uTime*.6)*.35+vn(q*2.1-uTime)*.12;}',
  f: { normal_fragment_begin: '{ float d=length(vViewPosition),e=.25+d*.002; vec2 q=vW.xz; float k=.42/(1.+d*.0016); vec2 g=vec2(wv(q+vec2(e,0))-wv(q-vec2(e,0)),wv(q+vec2(0,e))-wv(q-vec2(0,e)))/(2.*e)*k; normal=normalize((viewMatrix*vec4(-g.x,1.,-g.y,0.)).xyz); }' }
});
const PALETTE = `vec3 pal(float c,float s){ float r=fract(s*7.31+c*.37); if(c<2.5){ vec3 a[8]=vec3[8](vec3(.05,.06,.08),vec3(.55,.53,.5),vec3(.06,.12,.25),vec3(.42,.06,.06),vec3(.28,.22,.14),vec3(.08,.2,.14),vec3(.6,.42,.12),vec3(.18,.2,.24)); return a[int(r*7.99)]; } if(c<3.5){ vec3 a[4]=vec3[4](vec3(.03,.035,.05),vec3(.06,.09,.17),vec3(.2,.17,.12),vec3(.1,.1,.11)); return a[int(r*3.99)]; } if(c<4.5){ vec3 a[5]=vec3[5](vec3(.58,.36,.25),vec3(.42,.24,.15),vec3(.2,.1,.06),vec3(.66,.45,.33),vec3(.1,.055,.035)); return a[int(r*4.99)]; } if(c<5.5){ vec3 a[4]=vec3[4](vec3(.015,.012,.01),vec3(.09,.045,.02),vec3(.32,.2,.08),vec3(.3,.29,.28)); return a[int(r*3.99)]; } if(c<6.5) return r<.5?vec3(.6):vec3(.04); return r<.4?vec3(.05):r<.7?vec3(.3,.12,.04):vec3(.05,.1,.2);}`;
/** Everything instanced: vehicles, furniture, pedestrians. aM = rough, metal, emission code, tint code. */
export function propMaterial(ped) {
  return patch(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 0, side: ped ? THREE.FrontSide : THREE.DoubleSide }), {
    key: 'prop' + (ped ? 1 : 0),
    vpars: `attribute vec4 aM;attribute vec4 iT;varying vec4 vM;flat varying vec4 vI;${ped ? 'attribute float aPart;' : ''}`,
    vmain: `vM=aM;vI=iT;` + (ped ? `{ float a=0.,y=0.; if(aPart>.5){ float s=mod(aPart,2.)<.5?-1.:1.; bool leg=aPart<2.5; a=sin(iT.x)*s*(leg?.55:-.45)*iT.y; y=leg?.88:1.38; float c=cos(a),n=sin(a); vec2 q=vec2(transformed.y-y,transformed.z); transformed.y=y+q.x*c-q.y*n; transformed.z=q.x*n+q.y*c; if(leg){ float k=max(0.,-a*1.0)*smoothstep(.5,.1,transformed.y); transformed.y+=k*.2; } } transformed.y+=abs(cos(iT.x))*.03*iT.y; }` : ''),
    fpars: 'varying vec4 vM;flat varying vec4 vI;' + PALETTE,
    f: {
      color_fragment: `{ float c=floor(vM.w+.5); if(c>.5&&c<1.5) diffuseColor.rgb=vI.rgb; else if(c>1.5) diffuseColor.rgb=pal(c,vI.w); }`,
      roughnessmap_fragment: 'roughnessFactor=vM.x/255.;', metalnessmap_fragment: 'metalnessFactor=vM.y/255.;',
      emissivemap_fragment: `{ float e=floor(vM.z+.5); vec3 c=diffuseColor.rgb; float k=0.; if(e>.5){ if(e<1.5) k=.7+1.2*uNight; else if(e<2.5) k=.02+5.*uNight; else if(e<3.5) k=.25+6.*uNight; else if(e<4.5) k=.3+2.2*uNight; else if(e<7.5){ bool on=abs(vI.w-(e-5.))<.5; k=on?4.5:0.; if(!on) diffuseColor.rgb*=.12; } else k=.25+1.*uNight; } totalEmissiveRadiance+=c*k+diffuseColor.rgb*vec3(1.,.68,.38)*uNight*.4; }`,
      aomap_fragment: 'reflectedLight.indirectDiffuse*=.72;'
    }
  });
}
export const leafMaterial = (map, imp) => {
  const m = patch(new THREE.MeshStandardMaterial({ map, alphaTest: imp ? .4 : .42, side: THREE.DoubleSide, roughness: .9, envMapIntensity: .55 }), {
    key: 'leaf' + (imp ? 1 : 0), vpars: 'varying vec3 vW;uniform float uTime;', vmain: imp ? 'vW=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;' : 'vW=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz; float sw=sin(uTime*1.3+vW.x*.4+vW.z*.3)*.05+sin(uTime*3.1+position.x*3.+vW.x)*.02; transformed.xz+=sw*smoothstep(2.,7.,position.y);',
    fpars: 'varying vec3 vW;', f: { normal_fragment_begin: 'normal=normalize(vNormal);', emissivemap_fragment: 'totalEmissiveRadiance+=diffuseColor.rgb*(uSunCol*pow(max(dot(normalize(vW-cameraPosition),uSun),0.),3.)*.35+vec3(1.,.68,.38)*uNight*.07);', aomap_fragment: imp ? 'reflectedLight.indirectDiffuse*=.8;reflectedLight.directDiffuse*=.62;' : 'reflectedLight.indirectDiffuse*=.95;' }
  }); return m;
};
export function skyMaterial() {
  return new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { ...U, uZen: { value: new THREE.Color() }, uHor: { value: new THREE.Color() }, uCloud: { value: new THREE.Color() } },
    vertexShader: 'varying vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
    fragmentShader: `varying vec3 vD;uniform vec3 uZen,uHor,uCloud,uSun,uSunCol,uFogSun;uniform float uNight,uTime;${NOISE}
void main(){ vec3 d=normalize(vD); float y=max(d.y,0.); vec3 c=mix(uHor,uZen,1.-pow(1.-y,3.2)); float s=max(dot(d,uSun),0.); c+=uFogSun*(pow(s,6.)*.16+pow(s,48.)*.35)*(1.-uNight); c+=uSunCol*smoothstep(.99965,.99985,s)*28.*(1.-uNight);
 if(d.y>.02){ vec2 q=d.xz/(d.y+.12); vec2 w=q*1.1+uTime*.004; float f=fbm(w*1.6+fbm(w*3.)*.9); float a=smoothstep(.46,.74,f)*smoothstep(.02,.22,d.y); float sh=fbm(w*1.6+uSun.xz*.25+fbm(w*3.)*.9); vec3 cc=uCloud*(.72+.75*clamp(f-sh+.35,0.,1.))+uFogSun*pow(s,8.)*.5; c=mix(c,cc,a*.82);
  c+=vec3(.8,.88,1.)*step(.9975,h21(floor(d.xz/(d.y+.6)*260.)))*uNight*smoothstep(.1,.5,d.y)*(1.-a)*.55; }
 gl_FragColor=vec4(c,1.); }`
  });
}
