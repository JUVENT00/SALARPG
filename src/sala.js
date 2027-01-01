// A sala: mesa, cadeiras, lareira, janela. A luz vem pré-calculada em 16 canais, e aqui cada chama treme por conta própria.
import * as THREE from 'three';
import { COMUM, LUZES } from './glsl.js';
import { malha, imagem, pixels, camadas } from './carrega.js';
const G = THREE.GLSL3;
const attr = (a, n, norm) => { const b = new THREE.BufferAttribute(a, n, norm); b.onUpload(function () { this.array = null; }); return b; };
const LUZ_SALA = /* glsl */`
uniform vec2 uWF; uniform float uWJ; uniform vec4 uWV[4]; uniform vec3 uCf,uCj,uCv; uniform vec3 uVp[2]; uniform float uT; uniform vec3 uVi;
// devolve luz da lareira, da janela e das velas (ja com forca)
vec3 canais(vec4 a,vec4 b,vec4 c,vec4 d){ a*=a;a*=a;b*=b;b*=b;c*=c;c*=c;d*=d;d*=d; return vec3(dot(a.xy,uWF),a.z*uWJ,a.w*uWV[0].w+dot(b,uWV[1])+dot(c,uWV[2])+dot(d,uWV[3])); }
vec3 acende(vec3 P,vec3 Ng,vec3 N,vec3 V,vec3 e,vec3 alb,float rug,float metal,float folha,out vec3 esp){
  float a=rug*rug,nv=max(dot(N,V),.03); vec3 f0=mix(vec3(.04),alb,metal); esp=vec3(0.);
  vec3 d=uLp[0]-P; float r2=dot(d,d); vec3 L=d*inversesqrt(r2); float g=dot(Ng,L),n=dot(N,L); e.x*=clamp(1.+1.55*(n-g),.15,2.4);
  float vis=s01(e.x/(uVi.x*max(g,.06)/r2+1e-5)); if(n>0.){ vec3 H=normalize(L+V); float aa=min(1.,a+.09); esp+=uCf*(uVi.x/r2*n*vis)*D_ggx(s01(dot(N,H)),aa)*V_sm(n,nv,aa)*F_sch(f0,s01(dot(V,H))); }
  d=uLp[2]-P; r2=dot(d,d); L=d*inversesqrt(r2); g=dot(Ng,L); n=dot(N,L); e.y*=clamp(1.+1.3*(n-g),.15,2.4);
  vis=s01(e.y/(uVi.y*max(g,.06)/r2*max(.1,L.x*-1.)+1e-5)); if(n>0.){ vec3 H=normalize(L+V); float aa=min(1.,a+.13); esp+=uCj*(uVi.y/r2*n*vis*.8)*D_ggx(s01(dot(N,H)),aa)*V_sm(n,nv,aa)*F_sch(f0,s01(dot(V,H))); }
  float sw=0.,sm=0.; for(int i=0;i<2;i++){ d=uVp[i]-P; r2=dot(d,d)+.0004; L=d*inversesqrt(r2); g=dot(Ng,L); n=dot(N,L); float w=1./r2; sw+=w; sm+=w*clamp(1.+1.5*(n-g),.15,2.4);
    if(n>0.){ vec3 H=normalize(L+V); esp+=uCv*(uVi.z/r2*n*smoothstep(-.02,.06,g))*D_ggx(s01(dot(N,H)),a)*V_sm(n,nv,a)*F_sch(f0,s01(dot(V,H)))*s01(e.z/(uVi.z/r2*max(g,.08)+1e-5)); } }
  e.z*=sm/sw; vec3 l=uCf*e.x+uCj*e.y+uCv*e.z; float mx=max(l.r,max(l.g,l.b)); if(mx>1.6) l*=(1.6+(mx-1.6)/(1.+(mx-1.6)*.30))/mx; return l; }
`;
const MALHA_V = COMUM + `uniform vec3 uMin,uExt; uniform vec2 uUmin,uUext; uniform mat4 viewMatrix,projectionMatrix;
in vec4 pos,nor,cor,l0,l1,l2,l3; in vec2 uv; out vec3 vP,vN; out vec2 vU; out vec4 vC,v0,v1,v2,v3; flat out float vCam;
void main(){ vP=uMin+pos.xyz*uExt; vN=nor.xyz; vU=uUmin+uv*uUext; vC=cor; v0=l0;v1=l1;v2=l2;v3=l3; vCam=floor(nor.w*127.+.5); gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`;
export const TBN = `vec3 relevo(vec3 N,vec3 P,vec2 U,vec2 n2,float f){ vec3 dx=dFdx(P),dy=dFdy(P); vec2 ux=dFdx(U),uy=dFdy(U); vec3 c1=cross(dy,N),c2=cross(N,dx); vec3 T=c1*ux.x+c2*uy.x,B=c1*ux.y+c2*uy.y; float q=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-14)); return normalize(T*q*n2.x*f+B*q*n2.y*f+N*max(.3,sqrt(s01(1.-dot(n2,n2))))); }`;
const MALHA_F = COMUM + LUZES + LUZ_SALA + TBN + /* glsl */`
uniform sampler2DArray uCor,uNr; in vec3 vP,vN; in vec2 vU; in vec4 vC,v0,v1,v2,v3; flat in float vCam; out vec4 sai;
void main(){
  vec3 N=normalize(vN),V=normalize(uCam-vP); bool folha=vCam==9.,cera=vCam==8.; if(!gl_FrontFacing&&(folha||vCam==11.)) N=-N; vec3 Ng=N;
  vec3 t=texture(uCor,vec3(vU,vCam)).rgb; t=t*t*(t*.305+.695)*4.; vec3 alb=vC.rgb*vC.rgb*t; vec3 nr=texture(uNr,vec3(vU,vCam)).xyz; N=relevo(N,vP,vU,nr.xy*2.-1.,folha?.6:1.25);
  bool metal=vC.a>.9,vidro=vC.a>.7&&!metal; float brasa=vC.a<.55?vC.a*2.:0.; float rug=clamp(nr.z,.08,1.); if(vidro) rug=.08; if(cera) rug=.42;
  vec3 e=canais(v0,v1,v2,v3); vec3 esp; vec3 l=acende(vP,Ng,N,V,e,alb,rug,metal?1.:0.,0.,esp); { float li=metal||vidro?14.:1.3*smoothstep(.0,.055,alb.g+.006),me=max(esp.r,max(esp.g,esp.b)); esp*=me>li?li/me:1.; }
  float nv=max(dot(N,V),.03); float oc=s01((e.x+e.y+e.z)*3.+.15); vec3 f0=metal?alb:vec3(.04); vec3 F=f0+(max(vec3(1.-rug),f0)-f0)*pow(1.-nv,5.); vec3 env=espelho(reflect(-V,N),rug)*F*oc*(metal?1.25:vidro?1.8:mix(.7,.25,rug));
  vec3 c=(metal?alb*l*.15:alb*l)+esp+env;
  if(folha){ c+=alb*alb*l*1.6; }
  if(cera){ for(int i=0;i<2;i++){ float d=length((uVp[i]-vec3(0.,.018,0.)-vP)*vec3(1.,.62,1.)); c+=vec3(1.,.50,.16)*vC.rgb*uVi.z*(exp(-d*62.)*1.9+exp(-d*19.)*.20); } }
  if(brasa>0.){ float q=sin(uT*1.3+vP.x*31.+sin(vP.z*23.+uT*.7)*2.)*.5+.5; float b=brasa*(.45+.75*q*q)*(.30+1.25*smoothstep(1.35,.45,t.g)); c+=vec3(1.,.20+.22*b,.02+.05*b*b)*b*b*5.5; }
  sai=vec4(min(c,vec3(30.)),1.);
}`;
export const PLANO_V = COMUM + `uniform mat4 viewMatrix,projectionMatrix; in vec3 position,normal,color; in vec2 uv,uv1; in float cam; out vec3 vP,vN,vK; out vec2 vU,vL; flat out float vCam; void main(){ vP=position; vN=normal; vK=color; vU=uv; vL=uv1; vCam=cam; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`;
const planoF = tampo => COMUM + LUZES + LUZ_SALA + TBN + /* glsl */`
uniform sampler2DArray uLm; ${tampo ? 'uniform sampler2D uTc,uTn;' : 'uniform sampler2DArray uCor,uNr;'} in vec3 vP,vN,vK; in vec2 vU,vL; flat in float vCam; out vec4 sai;
void main(){
  vec3 N=normalize(vN),V=normalize(uCam-vP),Ng=N;
  ${tampo ? 'vec3 t=texture(uTc,vU).rgb; vec3 alb=t*t*(t*.305+.695); vec3 nr=texture(uTn,vU).xyz; vec2 n2=nr.xy*2.-1.; N=normalize(vec3(n2.y*-1.05,1.,n2.x*1.05)); float rug=clamp(nr.z*.92,.14,1.);'
    : 'vec3 t=texture(uCor,vec3(vU,vCam)).rgb; t=t*t*(t*.305+.695)*4.; float gr=texture(uCor,vec3(vU*.23+.31,4.)).g; vec3 alb=vK*t*(.55+gr*.85); vec3 nr=texture(uNr,vec3(vU,vCam)).xyz; N=relevo(N,vP,vU,nr.xy*2.-1.,1.35); float rug=clamp(nr.z,.2,1.);'}
  vec3 e=canais(texture(uLm,vec3(vL,0.)),texture(uLm,vec3(vL,1.)),texture(uLm,vec3(vL,2.)),texture(uLm,vec3(vL,3.))); vec3 esp; vec3 l=acende(vP,Ng,N,V,e,alb,rug,0.,0.,esp);
  float nv=max(dot(N,V),.03); vec3 F=vec3(.04)+(max(vec3(1.-rug),vec3(.04))-.04)*pow(1.-nv,5.); vec3 env=espelho(reflect(-V,N),rug)*F*s01((e.x+e.y+e.z)*2.5+.1)*${tampo ? '.9' : '.35'};
  sai=vec4(alb*l+esp+env,1.);
}`;
// janela: noite de chuva do lado de fora
export const JAN_F = COMUM + /* glsl */`
uniform float uT,uRaio; uniform vec3 uCam; in vec3 vP; in vec2 vU; out vec4 sai;
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float a=.5,r=0.;for(int i=0;i<4;i++){r+=a*n2(p);p=p*2.03+7.1;a*=.5;}return r;}
// pinheiro: ponta fina e galho em degrau
float pinho(vec2 d,float s,float alt,float sem){ float m=0.; for(int k=-1;k<=1;k++){ float i=floor(d.x*s)+float(k),r=h11(i*1.7+sem),r2=h11(i*3.1+sem+7.); float cx=(i+.5+(r-.5)*.8)/s,H=alt*(.42+.66*r2),y=d.y/H; float g=fract(-y*(6.5+4.*r)+.15*sin(d.x*900.)); float w=(1.-y)*H*(.15+.07*r)*(.50+.62*g)+.0006; m=max(m,smoothstep(w+.0014,w-.0010,abs(d.x-cx-.004*(r2-.5)*y))*step(y,1.)*step(0.,y)); } return m; }
vec3 ceu(vec2 d){ float nuv=fb(d*vec2(7.,12.)+vec2(uT*.02,0.)); float nu2=fb(d*vec2(17.,25.)+vec2(uT*.03,3.)); float m=length(d-vec2(.262,.196)); float lua=smoothstep(.0215,.0195,m); vec3 c=mix(vec3(.010,.017,.040),vec3(.050,.075,.135),smoothstep(.25,.8,nuv*.7+nu2*.3)); c+=vec3(.55,.68,1.)*(exp(-m*17.)*.34+exp(-m*5.)*.10)*(.35+nuv); c+=vec3(1.5,1.6,1.75)*lua*(.55+.45*smoothstep(.62,.38,nuv))*(.82+.18*n2(d*110.)); c+=vec3(.55,.65,1.)*uRaio*(.20+.9*smoothstep(.35,.8,nuv));
float lo=.010+.012*n2(vec2(d.x*5.,4.)); float ar=max(pinho(d-vec2(0.,lo),34.,.088,3.),smoothstep(lo+.014,lo+.008,d.y)); c=mix(c,mix(vec3(.010,.015,.028),c,.32)*(1.+uRaio*.5),ar); float arv=max(pinho(d,15.,.168,11.),smoothstep(.016,.008,d.y)); return mix(c,vec3(.0035,.005,.009)*(1.+uRaio*3.),arv); }
void main(){
  vec3 d=normalize(vP-uCam); vec2 q=vec2(d.z,d.y)/max(.15,-d.x); vec2 g=vU*vec2(13.,15.); 
  // gotas paradas e gotas que escorrem
  vec2 id=floor(g),f=fract(g)-.5; float s=h21(id); vec2 o=vec2(h11(s*91.),h11(s*37.))-.5; float r=.06+.13*h11(s*13.); float viv=step(.45,s); vec2 df=f-o*.55; float gd=smoothstep(r,r*.2,length(df*vec2(1.,.85)))*viv*smoothstep(0.,.3,fract(s*9.+uT*.03)); vec2 nn=-df*gd*5.;
  vec2 k=vU*vec2(9.,1.7); float cx=floor(k.x); float v=.22+.35*h11(cx*7.3); float y=fract(k.y+uT*v*.16+h11(cx*3.1)); float w=(fract(k.x)-.5)+.17*sin(vU.y*23.+cx*9.)*.5; float ca=smoothstep(.10,.03,abs(w))*smoothstep(1.,.15,y)*step(.35,h11(cx*5.7)); float cb=smoothstep(.16,.03,length(vec2(w,(y-.06)*2.4)))*step(.35,h11(cx*5.7)); nn+=vec2(-w*3.,.5)*(ca*.35+cb*1.4);
  vec3 c=ceu(q+nn*.05);
  // chuva la fora
  float ch=0.; for(int i=0;i<3;i++){ float z=float(i); vec2 p=q*vec2(26.+z*22.,2.2+z*1.3); p.x+=p.y*.18; p.y+=uT*(7.+z*2.3); vec2 a=floor(p); float l=h21(a+z*17.); vec2 b=fract(p)-.5; ch+=smoothstep(.10,.0,abs(b.x+(l-.5)*.6))*smoothstep(.5,.1,abs(b.y))*step(.62,l)*(.55-.14*z); } c+=vec3(.30,.38,.55)*ch*(.10+uRaio*.5);
  c*=.80+.35*fb(vU*9.); float bo=min(min(vU.x,1.-vU.x),min(vU.y,1.-vU.y)); c*=smoothstep(-.02,.10,bo); sai=vec4(c*1.25,1.);
}`;

export async function criaSala(luz, q) {
  const N16 = [...Array(16).keys()], ts = q.texSala || q.tex, leve = ts <= 512 ? 'p/' : '';
  const [m, lm, tc, tn, pano, tCor, tNr] = await Promise.all([malha('sala.bin'), imagem('luz.webp'), imagem(leve + 'tampo_c.webp'), imagem(leve + 'tampo_n.webp'), imagem('pano.png'), camadas(N16.map(i => `s${i}.webp`), ts, q.aniso), camadas(N16.map(i => `m${i}.webp`), ts, q.aniso)]);
  const cab = m.cab, L = cab.luz, grupo = new THREE.Group();
  const tex = (im, an) => { const t = new THREE.Texture(im); t.flipY = false; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = an; t.needsUpdate = true; return t; };
  // luz dos planos: 16 tiras cinza viram 4 camadas de 4 canais
  const w = lm.width, h = lm.height / 16, px = pixels(lm), d = new Uint8Array(w * h * 16); for (let c = 0; c < 16; c++) { const o = c * w * h * 4, b = (c >> 2) * w * h * 4 + (c & 3); for (let i = 0, n = w * h; i < n; i++) d[b + i * 4] = px[o + i * 4]; }
  const tLm = new THREE.DataArrayTexture(d, w, h, 4); tLm.format = THREE.RGBAFormat; tLm.minFilter = tLm.magFilter = THREE.LinearFilter; tLm.needsUpdate = true;
  // panorama do reflexo (RGBE)
  { const pw = pano.width, ph = pano.height, e = pixels(pano), f = new Float32Array(pw * ph * 4); for (let i = 0; i < pw * ph; i++) { const k = Math.pow(2, e[i * 4 + 3] - 128) / 255; f[i * 4] = e[i * 4] * k; f[i * 4 + 1] = e[i * 4 + 1] * k; f[i * 4 + 2] = e[i * 4 + 2] * k; f[i * 4 + 3] = 1; }
    const hf = new Uint16Array(f.length); for (let i = 0; i < f.length; i++) hf[i] = THREE.DataUtils.toHalfFloat(Math.min(f[i], 60000)); const t = new THREE.DataTexture(hf, pw, ph, THREE.RGBAFormat, THREE.HalfFloatType); t.wrapS = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; luz.uAmb.value = t; }
  luz.uSH.value = L.sh.map(a => new THREE.Vector3(...a));
  const v3 = a => new THREE.Vector3(...a); const un = { ...luz, uWF: { value: new THREE.Vector2() }, uWJ: { value: 0 }, uWV: { value: [0, 1, 2, 3].map(() => new THREE.Vector4()) }, uCf: { value: v3(L.cor.fogo) }, uCj: { value: v3(L.cor.jan) }, uCv: { value: v3(L.cor.vela) }, uVp: { value: [v3(cab.velas[1]), v3(cab.velas[7])] }, uT: { value: 0 }, uVi: { value: new THREE.Vector3(L.int.fogo / Math.PI, L.int.jan / Math.PI, L.int.vela / Math.PI) } };
  // malha
  const s = cab, base = new THREE.BufferGeometry(); for (const k of ['pos', 'nor', 'cor', 'l0', 'l1', 'l2', 'l3']) base.setAttribute(k, attr(m[k], 4, true)); base.setAttribute('uv', attr(m.uv, 2, true)); const idx = attr(m.idx, 1);
  const mm = new THREE.RawShaderMaterial({ glslVersion: G, vertexShader: MALHA_V, fragmentShader: MALHA_F, uniforms: { ...un, uMin: { value: s.min }, uExt: { value: s.max.map((v, i) => v - s.min[i]) }, uUmin: { value: s.umin }, uUext: { value: s.uext }, uCor: { value: tCor }, uNr: { value: tNr } }, side: THREE.DoubleSide });
  for (const g of s.grupos) { const x = new THREE.BufferGeometry(); for (const k in base.attributes) x.setAttribute(k, base.attributes[k]); x.setIndex(idx); x.setDrawRange(g.i0, g.n); const a = v3(g.min), b = v3(g.max); x.boundingBox = new THREE.Box3(a, b); x.boundingSphere = new THREE.Sphere(a.clone().add(b).multiplyScalar(.5), a.distanceTo(b) * .5); grupo.add(new THREE.Mesh(x, mm)); }
  // planos
  const faz = (lista, tampo) => { const P = [], N = [], U = [], K = [], C = [], X = [], Lm = []; lista.forEach(p => { const n = P.length / 3, lu = Math.hypot(...p.u), lv = Math.hypot(...p.v); for (const [a, b] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { for (let i = 0; i < 3; i++) P.push(p.o[i] + p.u[i] * a + p.v[i] * b); N.push(...p.n); K.push(...p.cor); if (tampo) U.push(p.uv[0][0] + (p.uv[1][0] - p.uv[0][0]) * a, p.uv[0][1] + (p.uv[1][1] - p.uv[0][1]) * b); else { const ou = p.nome === 'esq' ? p.o[2] : 0, ov = p.nome === 'esq' ? p.o[1] : 0; U.push((ou + lu * a) / p.esc, (ov + lv * b) / p.esc); } Lm.push(p.lm[0] + p.lm[2] * a, p.lm[1] + p.lm[3] * b); C.push(p.cam); }
      const e = new THREE.Vector3(...p.u).cross(new THREE.Vector3(...p.v)).dot(new THREE.Vector3(...p.n)) > 0; X.push(...(e ? [n, n + 1, n + 2, n, n + 2, n + 3] : [n, n + 2, n + 1, n, n + 3, n + 2])); });
    const g = new THREE.BufferGeometry(), f = (a, n) => new THREE.BufferAttribute(new Float32Array(a), n); g.setAttribute('position', f(P, 3)); g.setAttribute('normal', f(N, 3)); g.setAttribute('color', f(K, 3)); g.setAttribute('uv', f(U, 2)); g.setAttribute('uv1', f(Lm, 2)); g.setAttribute('cam', f(C, 1)); g.setIndex(X); return g; };
  const mp = new THREE.RawShaderMaterial({ glslVersion: G, vertexShader: PLANO_V, fragmentShader: planoF(false), uniforms: { ...un, uLm: { value: tLm }, uCor: { value: tCor }, uNr: { value: tNr } } });
  const mt = new THREE.RawShaderMaterial({ glslVersion: G, vertexShader: PLANO_V, fragmentShader: planoF(true), uniforms: { ...un, uLm: { value: tLm }, uTc: { value: tex(tc, q.aniso) }, uTn: { value: tex(tn, q.aniso) } } });
  grupo.add(new THREE.Mesh(faz(cab.planos.filter(p => p.nome !== 'tampo'), false), mp), new THREE.Mesh(faz(cab.planos.filter(p => p.nome === 'tampo'), true), mt));
  // janela
  const [W0, W1, H0, H1] = cab.jan, gj = new THREE.BufferGeometry(); gj.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-3.07, H0, W1, -3.07, H0, W0, -3.07, H1, W0, -3.07, H1, W1]), 3)); gj.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), 2)); gj.setIndex([0, 1, 2, 0, 2, 3]);
  const mj = new THREE.RawShaderMaterial({ glslVersion: G, vertexShader: 'uniform mat4 viewMatrix,projectionMatrix; in vec3 position; in vec2 uv; out vec3 vP; out vec2 vU; void main(){vP=position;vU=uv;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}', fragmentShader: JAN_F, uniforms: { uT: un.uT, uRaio: { value: 0 }, uCam: luz.uCam }, side: THREE.DoubleSide }); grupo.add(new THREE.Mesh(gj, mj));
  /** liga as chamas: f = quanto cada lado da lareira brilha; v = força das velas acesas (lobo, jogador) */
  const esc = L.esc, pi = Math.PI;
  const forca = (f0, f1, j, a0, a1, b0, b1, outras) => { un.uWF.value.set(esc[0] * L.int.fogo / pi * f0, esc[1] * L.int.fogo / pi * f1); un.uWJ.value = esc[2] * L.int.jan / pi * j; const e = esc[3] * L.int.vela / pi, W = un.uWV.value; W[0].set(0, 0, 0, e * a0); W[1].set(e * a1, e * b0, e * b1, e * (outras?.[0] || 0)); W[2].set(...[1, 2, 3, 4].map(i => e * (outras?.[i] || 0))); W[3].set(...[5, 6, 7, 8].map(i => e * (outras?.[i] || 0))); };
  return { grupo, cab, un, L, forca, mj };
}
