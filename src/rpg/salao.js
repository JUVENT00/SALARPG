// A sala do RPG: a mesma taverna, enxuta. A luz vem pronta em 16 canais (lareira em dois lados, janela, onze velas, lampiões),
// então cada vela acende sozinha, e o corpo de quem senta faz sombra na cadeira e na mesa.
import * as THREE from 'three';
import { COMUM, LUZES } from '../glsl.js'; import { TBN, JAN_F, PLANO_V } from '../sala.js';
import { malha, imagem, pixels, camadas } from '../carrega.js';
const G = THREE.GLSL3, attr = (a, n, norm) => { const b = new THREE.BufferAttribute(a, n, norm); b.onUpload(function () { this.array = null; }); return b; };
export const LUGAR = /* glsl */`
uniform float uOc[11]; uniform vec4 uVe[11];
int cadeira(vec3 P){ return P.z<-2.05?10:int(clamp(floor((P.z+1.9)/.76),0.,4.))+(P.x>0.?5:0); }
vec3 naCadeira(vec3 P,int s){ if(s==10) return vec3(P.x,P.y,P.z+2.5); float z=P.z+1.52-.76*float(s>4?s-5:s); return P.x<0.?vec3(-z,P.y,P.x+.86):vec3(z,P.y,.86-P.x); }
`;
const LUZ = /* glsl */`
uniform vec4 uW[4]; uniform vec3 uCf,uCj,uCv; uniform vec4 uVp[3]; uniform float uT; uniform vec3 uVi;
vec4 q4(vec4 a){ a*=a; return a*a; }
vec3 acende(vec3 P,vec3 Ng,vec3 N,vec3 V,vec3 e,vec3 alb,float rug,float metal,out vec3 esp){
  float a=rug*rug,nv=max(dot(N,V),.03); vec3 f0=mix(vec3(.04),alb,metal); esp=vec3(0.);
  vec3 d=uLp[0]-P; float r2=dot(d,d); vec3 L=d*inversesqrt(r2); float g=dot(Ng,L),n=dot(N,L); e.x*=clamp(1.+1.55*(n-g),.15,2.4);
  float vis=s01(e.x/(uVi.x*max(g,.06)/r2+1e-5)); if(n>0.){ vec3 H=normalize(L+V); float aa=min(1.,a+.09); esp+=uCf*(uVi.x/r2*n*vis)*D_ggx(s01(dot(N,H)),aa)*V_sm(n,nv,aa)*F_sch(f0,s01(dot(V,H))); }
  float sw=1e-4,sm=1e-4; for(int i=0;i<3;i++){ float k=uVp[i].w; if(k<.01) continue; d=uVp[i].xyz-P; r2=dot(d,d)+.0004; L=d*inversesqrt(r2); g=dot(Ng,L); n=dot(N,L); float w=k/r2; sw+=w; sm+=w*clamp(1.+1.5*(n-g),.15,2.4);
    if(n>0.){ vec3 H=normalize(L+V); float I=uVi.z*k/r2; esp+=uCv*(I*n*smoothstep(-.02,.06,g))*D_ggx(s01(dot(N,H)),a)*V_sm(n,nv,a)*F_sch(f0,s01(dot(V,H)))*s01(e.z/(I*max(g,.08)+1e-5)); } }
  e.z*=sm/sw; vec3 l=uCf*e.x+uCj*e.y+uCv*e.z; float mx=max(l.r,max(l.g,l.b)); if(mx>1.6) l*=(1.6+(mx-1.6)/(1.+(mx-1.6)*.30))/mx; return l; }
`;
const MALHA_V = COMUM + LUGAR + /* glsl */`
uniform vec3 uMin,uExt; uniform vec2 uUmin,uUext; uniform vec4 uW[4]; uniform mat4 viewMatrix,projectionMatrix;
in vec4 pos,nor,cor,l0,l1,l2,l3; in vec2 uv; out vec3 vP,vN,vE; out vec2 vU; out vec4 vC; flat out float vCam;
vec4 q4(vec4 a){ a*=a; return a*a; }
void main(){ vP=uMin+pos.xyz*uExt; vN=nor.xyz; vU=uUmin+uv*uUext; vC=cor; vCam=floor(nor.w*127.+.5);
  vec4 a=q4(l0)*uW[0]; vec3 e=vec3(a.x+a.y,a.z,a.w+dot(q4(l1),uW[1])+dot(q4(l2),uW[2])+dot(q4(l3),uW[3]));
  // corpo de quem senta: uma pilula que tapa a luz do encosto e do assento
  float ax=abs(vP.x); if((ax>.56&&ax<1.34&&abs(vP.z)<1.95)||vP.z<-2.05&&ax<.5&&vP.z>-3.){ int s=cadeira(vP); float o=uOc[s]; if(o>0.){ vec3 q=naCadeira(vP,s),n=s==10?vN:vec3(vP.x<0.?-vN.z:vN.z,vN.y,vP.x<0.?vN.x:-vN.x); vec3 d=vec3(0.,.52+.60*clamp((q.y-.52)/.60,0.,1.),-.03)-q; float r=length(d); e*=1.-.92*o*clamp(dot(n,d)/r*.75+.35,0.,1.)*min(1.,.046/(r*r)); } }
  vE=e; gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`;
const MALHA_F = COMUM + LUZES + LUGAR + LUZ + TBN + /* glsl */`
uniform sampler2DArray uCor,uNr; in vec3 vP,vN,vE; in vec2 vU; in vec4 vC; flat in float vCam; out vec4 sai;
void main(){
  vec3 N=normalize(vN),V=normalize(uCam-vP); bool folha=vCam==9.,cera=vCam==8.,pano=vCam==16.; if(!gl_FrontFacing&&(folha||vCam==11.)) N=-N; vec3 Ng=N;
  vec3 t=texture(uCor,vec3(vU,vCam)).rgb; t=t*t*(t*.305+.695)*4.; vec3 alb=vC.rgb*vC.rgb*t; vec3 nr=texture(uNr,vec3(vU,vCam)).xyz; N=relevo(N,vP,vU,nr.xy*2.-1.,folha?.6:1.25);
  bool metal=vC.a>.9,vidro=vC.a>.7&&!metal; float brasa=vC.a<.55?vC.a*2.:0.; float rug=clamp(nr.z,.08,1.); if(vidro) rug=.08; if(cera) rug=.42;
  vec3 e=max(vE,0.); vec3 esp; vec3 l=acende(vP,Ng,N,V,e,alb,rug,metal?1.:0.,esp); { float li=metal||vidro?14.:1.3*smoothstep(.0,.055,alb.g+.006),me=max(esp.r,max(esp.g,esp.b)); esp*=me>li?li/me:1.; }
  float nv=max(dot(N,V),.03); float oc=s01((e.x+e.y+e.z)*3.+.15); vec3 f0=metal?alb:vec3(.04); vec3 F=f0+(max(vec3(1.-rug),f0)-f0)*pow(1.-nv,5.); vec3 env=espelho(reflect(-V,N),rug)*F*oc*(metal?1.25:vidro?1.8:mix(.7,.25,rug));
  vec3 c=(metal?alb*l*.15:alb*l)+esp+env; if(folha) c+=alb*alb*l*1.6; if(pano) c+=alb*l*pow(1.-nv,3.)*.6;
  if(cera){ int s=vP.z<-1.7&&vP.x>0.?10:int(clamp(floor((vP.z+(vP.x<0.?1.469:1.699))/.76),0.,4.))+(vP.x>0.?5:0); vec4 v=uVe[s]; if(v.w>.01){ float d=length((v.xyz-vec3(0.,.018,0.)-vP)*vec3(1.,.62,1.)); c+=vec3(1.,.50,.16)*vC.rgb*uVi.z*v.w*(exp(-d*62.)*1.9+exp(-d*19.)*.20); } }
  if(brasa>0.){ float q=sin(uT*1.3+vP.x*31.+sin(vP.z*23.+uT*.7)*2.)*.5+.5; float b=brasa*(.45+.75*q*q)*(.30+1.25*smoothstep(1.35,.45,t.g)); c+=vec3(1.,.20+.22*b,.02+.05*b*b)*b*b*5.5; }
  sai=vec4(clamp(c,0.,30.),1.);
}`;
const planoF = tampo => COMUM + LUZES + LUGAR + LUZ + TBN + /* glsl */`
uniform sampler2DArray uLm; ${tampo ? 'uniform sampler2D uTc,uTn; uniform sampler2DArray uSo; uniform vec4 uDs[12];' : 'uniform sampler2DArray uCor,uNr;'} in vec3 vP,vN,vK; in vec2 vU,vL; flat in float vCam; out vec4 sai;
void main(){
  vec3 N=normalize(vN),V=normalize(uCam-vP),Ng=N;
  ${tampo ? 'vec3 t=texture(uTc,vU).rgb; vec3 alb=t*t*(t*.305+.695); vec3 nr=texture(uTn,vU).xyz; vec2 n2=nr.xy*2.-1.; N=normalize(vec3(n2.y*-1.05,1.,n2.x*1.05)); float rug=clamp(nr.z*.92,.14,1.);'
    : 'vec3 t=texture(uCor,vec3(vU,vCam)).rgb; t=t*t*(t*.305+.695)*4.; float gr=texture(uCor,vec3(vU*.23+.31,4.)).g; vec3 alb=vK*t*(.55+gr*.85); vec3 nr=texture(uNr,vec3(vU,vCam)).xyz; N=relevo(N,vP,vU,nr.xy*2.-1.,1.35); float rug=clamp(nr.z,.2,1.);'}
  mat4 M=mat4(q4(texture(uLm,vec3(vL,0.)))*uW[0],q4(texture(uLm,vec3(vL,1.)))*uW[1],q4(texture(uLm,vec3(vL,2.)))*uW[2],q4(texture(uLm,vec3(vL,3.)))*uW[3]);
  ${tampo ? `{ // sombra de quem senta: o alto todo (r) e a vela dele (g ou b)
    int s=vP.z<-1.9?10:cadeira(vP); vec3 q=naCadeira(vP,s); vec3 so=texture(uSo,vec3((q.x+.42)/.84,(q.z-.20)/.48,float(s))).rgb; float fa=smoothstep(0.,.03,q.z-.20)*smoothstep(.70,.64,q.z); so=mix(vec3(1.),so,fa); int c=3+s; M[c>>2][c&3]*=s<5?so.g:so.b; M*=mix(1.,so.r,.72);
    // sombra dos dados: bola macia embaixo de cada um
    float k=1.; for(int i=0;i<12;i++){ vec4 d=uDs[i]; if(d.w<=0.) continue; vec2 p=vP.xz-d.xy; float r=d.w*(1.+d.z*3.2); k*=1.-.80*exp(-dot(p,p)/(r*r)*1.35)/(1.+d.z*d.z*90.); } M*=k; }` : ''}
  vec3 e=vec3(M[0].x+M[0].y,M[0].z,M[0].w+dot(M[1],vec4(1.))+dot(M[2],vec4(1.))+dot(M[3],vec4(1.))); vec3 esp; vec3 l=acende(vP,Ng,N,V,e,alb,rug,0.,esp);
  float nv=max(dot(N,V),.03); vec3 F=vec3(.04)+(max(vec3(1.-rug),vec3(.04))-.04)*pow(1.-nv,5.); vec3 env=espelho(reflect(-V,N),rug)*F*s01((e.x+e.y+e.z)*2.5+.1)*${tampo ? '.9' : '.35'};
  sai=vec4(clamp(alb*l+esp+env,0.,30.),1.);
}`;
export async function criaSalao(luz, q) {
  const ts = q.texSala, p = ts <= 512 ? 'p/' : '', novo = { 12: 1, 16: 1 }, N17 = [...Array(17).keys()], arq = (l, i) => (novo[i] ? 'rpg/' : '') + p + l + i + '.webp';
  const [m, lm, tc, tn, pano, tCor, tNr] = await Promise.all([malha('rpg/sala.bin'), imagem('rpg/luz.webp'), imagem(p + 'tampo_c.webp'), imagem(p + 'tampo_n.webp'), imagem('rpg/pano.png'), camadas(N17.map(i => arq('s', i)), ts, q.aniso, true), camadas(N17.map(i => arq('m', i)), ts, q.aniso, true)]);
  const cab = m.cab, L = cab.luz, grupo = new THREE.Group(), v3 = a => new THREE.Vector3(...a);
  const tex = (im, an) => { const t = new THREE.Texture(im); t.flipY = false; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = an; t.needsUpdate = true; return t; };
  // luz dos planos: 16 tiras cinza viram 4 camadas de 4 canais
  const meio = q.luzMeia ? 2 : 1, w = lm.width / meio, h = lm.height / 16 / meio, px = pixels(lm, w, h * 16), d = new Uint8Array(w * h * 16); for (let c = 0; c < 16; c++) { const o = c * w * h * 4, b = (c >> 2) * w * h * 4 + (c & 3); for (let i = 0, n = w * h; i < n; i++) d[b + i * 4] = px[o + i * 4]; }
  const tLm = new THREE.DataArrayTexture(d, w, h, 4); tLm.format = THREE.RGBAFormat; tLm.minFilter = tLm.magFilter = THREE.LinearFilter; tLm.needsUpdate = true; tLm.onUpdate = () => { tLm.image.data = null; tLm.onUpdate = null; };
  // panorama do reflexo (RGBE)
  { const pw = pano.width, ph = pano.height, e = pixels(pano), hf = new Uint16Array(pw * ph * 4); for (let i = 0; i < pw * ph; i++) { const k = Math.pow(2, e[i * 4 + 3] - 128) / 255; for (let j = 0; j < 3; j++) hf[i * 4 + j] = THREE.DataUtils.toHalfFloat(Math.min(e[i * 4 + j] * k, 60000)); hf[i * 4 + 3] = 15360; } const t = new THREE.DataTexture(hf, pw, ph, THREE.RGBAFormat, THREE.HalfFloatType); t.wrapS = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; luz.uAmb.value = t; }
  // sombra de cada lugar na mesa
  const SW = 64, SH = 40, sd = new Uint8Array(SW * SH * 4 * 11).fill(255), tSo = new THREE.DataArrayTexture(sd, SW, SH, 11); tSo.format = THREE.RGBAFormat; tSo.minFilter = tSo.magFilter = THREE.LinearFilter; tSo.needsUpdate = true;
  const pi = Math.PI, un = { ...luz, uW: { value: [0, 1, 2, 3].map(() => new THREE.Vector4()) }, uOc: { value: new Float32Array(11) }, uVe: { value: cab.velas.map(a => new THREE.Vector4(...a, 0)) }, uVp: { value: [0, 1, 2].map(() => new THREE.Vector4(0, 1, 0, 0)) }, uCf: { value: v3(L.cor.fogo) }, uCj: { value: v3(L.cor.jan) }, uCv: { value: v3(L.cor.vela) }, uT: { value: 0 }, uVi: { value: new THREE.Vector3(L.int.fogo / pi, L.int.jan / pi, L.int.vela / pi) } };
  const base = new THREE.BufferGeometry(); for (const k of ['pos', 'nor', 'cor', 'l0', 'l1', 'l2', 'l3']) base.setAttribute(k, attr(m[k], 4, true)); base.setAttribute('uv', attr(m.uv, 2, true)); const idx = attr(m.idx, 1);
  const mm = new THREE.RawShaderMaterial({ glslVersion: G, vertexShader: MALHA_V, fragmentShader: MALHA_F, uniforms: { ...un, uMin: { value: cab.min }, uExt: { value: cab.max.map((v, i) => v - cab.min[i]) }, uUmin: { value: cab.umin }, uUext: { value: cab.uext }, uCor: { value: tCor }, uNr: { value: tNr } }, side: THREE.DoubleSide });
  const malhas = cab.grupos.map(g => { const x = new THREE.BufferGeometry(); for (const k in base.attributes) x.setAttribute(k, base.attributes[k]); x.setIndex(idx); x.setDrawRange(g.i0, q.miudeza === false ? g.m : g.n); const a = v3(g.min), b = v3(g.max); x.boundingBox = new THREE.Box3(a, b); x.boundingSphere = new THREE.Sphere(a.clone().add(b).multiplyScalar(.5), a.distanceTo(b) * .5); const o = new THREE.Mesh(x, mm); grupo.add(o); return [x, g]; });
  const faz = (lista, tampo) => { const P = [], N = [], U = [], K = [], C = [], X = [], Lm = []; lista.forEach(p => { const n = P.length / 3, lu = Math.hypot(...p.u), lv = Math.hypot(...p.v); for (const [a, b] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { for (let i = 0; i < 3; i++) P.push(p.o[i] + p.u[i] * a + p.v[i] * b); N.push(...p.n); K.push(...p.cor); if (tampo) U.push(p.uv[0][0] + (p.uv[1][0] - p.uv[0][0]) * a, p.uv[0][1] + (p.uv[1][1] - p.uv[0][1]) * b); else { const ou = p.nome === 'esq' ? p.o[2] : 0, ov = p.nome === 'esq' ? p.o[1] : 0; U.push((ou + lu * a) / p.esc, (ov + lv * b) / p.esc); } Lm.push(p.lm[0] + p.lm[2] * a, p.lm[1] + p.lm[3] * b); C.push(p.cam); }
      const e = new THREE.Vector3(...p.u).cross(new THREE.Vector3(...p.v)).dot(new THREE.Vector3(...p.n)) > 0; X.push(...(e ? [n, n + 1, n + 2, n, n + 2, n + 3] : [n, n + 2, n + 1, n, n + 3, n + 2])); });
    const g = new THREE.BufferGeometry(), f = (a, n) => new THREE.BufferAttribute(new Float32Array(a), n); g.setAttribute('position', f(P, 3)); g.setAttribute('normal', f(N, 3)); g.setAttribute('color', f(K, 3)); g.setAttribute('uv', f(U, 2)); g.setAttribute('uv1', f(Lm, 2)); g.setAttribute('cam', f(C, 1)); g.setIndex(X); return g; };
  const mp = new THREE.RawShaderMaterial({ glslVersion: G, vertexShader: PLANO_V, fragmentShader: planoF(false), uniforms: { ...un, uLm: { value: tLm }, uCor: { value: tCor }, uNr: { value: tNr } } }), uDs = { value: Array.from({ length: 12 }, () => new THREE.Vector4(0, 0, 0, 0)) };
  const mt = new THREE.RawShaderMaterial({ glslVersion: G, vertexShader: PLANO_V, fragmentShader: planoF(true), uniforms: { ...un, uLm: { value: tLm }, uTc: { value: tex(tc, q.aniso) }, uTn: { value: tex(tn, q.aniso) }, uSo: { value: tSo }, uDs } });
  grupo.add(new THREE.Mesh(faz(cab.planos.filter(p => p.nome !== 'tampo'), false), mp), new THREE.Mesh(faz(cab.planos.filter(p => p.nome === 'tampo'), true), mt));
  { // madeira escura por baixo das frestas do tampo: sem ela a fresta vira pontinho preto em tela pequena
    let x0 = 9, x1 = -9, z0 = 9, z1 = -9, y = 9; for (const p of cab.planos) if (p.nome === 'tampo') for (const a of [0, 1]) for (const b of [0, 1]) { const k = [0, 1, 2].map(i => p.o[i] + p.u[i] * a + p.v[i] * b); x0 = Math.min(x0, k[0]); x1 = Math.max(x1, k[0]); z0 = Math.min(z0, k[2]); z1 = Math.max(z1, k[2]); y = Math.min(y, k[1]); } const r = .018, g = new THREE.BufferGeometry(); y -= .006; g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([x0 + r, y, z0 + r, x0 + r, y, z1 - r, x1 - r, y, z1 - r, x1 - r, y, z0 + r]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    grupo.add(new THREE.Mesh(g, new THREE.RawShaderMaterial({ glslVersion: G, uniforms: { uVp: un.uVp, uW: un.uW }, side: THREE.DoubleSide, vertexShader: 'uniform mat4 viewMatrix,projectionMatrix; in vec3 position; out vec3 vP; void main(){ vP=position; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }', fragmentShader: COMUM + 'uniform vec4 uVp[3],uW[4]; in vec3 vP; out vec4 sai; void main(){ float l=.10+.16/(1.+.5*(vP.z+1.9)*(vP.z+1.9)); for(int i=0;i<3;i++){ vec3 d=uVp[i].xyz-vP; l+=uVp[i].w*.060/(dot(d,d)+.03); } sai=vec4(vec3(.30,.135,.045)*min(l,1.5)*.62,1.); }' }))); }
  const [W0, W1, H0, H1] = cab.jan, gj = new THREE.BufferGeometry(); gj.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-3.07, H0, W1, -3.07, H0, W0, -3.07, H1, W0, -3.07, H1, W1]), 3)); gj.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), 2)); gj.setIndex([0, 1, 2, 0, 2, 3]);
  const mj = new THREE.RawShaderMaterial({ glslVersion: G, vertexShader: 'uniform mat4 viewMatrix,projectionMatrix; in vec3 position; in vec2 uv; out vec3 vP; out vec2 vU; void main(){vP=position;vU=uv;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}', fragmentShader: JAN_F, uniforms: { uT: un.uT, uRaio: { value: 0 }, uCam: luz.uCam }, side: THREE.DoubleSide }); grupo.add(new THREE.Mesh(gj, mj));
  /** f = os dois lados da lareira, j = janela, v = força das onze velas, l = lampiões */
  const forca = (f0, f1, j, v, l0, l1) => { const W = un.uW.value, e = L.esc, F = L.int.fogo / pi, V = L.int.vela / pi, P = L.int.lamp / pi; W[0].set(e[0] * F * f0, e[1] * F * f1, e[2] * L.int.jan / pi * j, e[3] * V * v[0]); W[1].set(e[4] * V * v[1], e[5] * V * v[2], e[6] * V * v[3], e[7] * V * v[4]); W[2].set(e[8] * V * v[5], e[9] * V * v[6], e[10] * V * v[7], e[11] * V * v[8]); W[3].set(e[12] * V * v[9], e[13] * V * v[10], e[14] * P * l0, e[15] * P * l1); for (let i = 0; i < 11; i++) un.uVe.value[i].w = v[i]; };
  /** põe (ou tira) a sombra de alguém na mesa: s = lugar, b = bytes 64x40x3 */
  const sombra = (s, b) => { const o = s * SW * SH * 4; for (let i = 0; i < SW * SH; i++) { for (let j = 0; j < 3; j++) sd[o + i * 4 + j] = b ? b[i * 3 + j] : 255; } tSo.needsUpdate = true; };
  const enxuga = () => malhas.forEach(([x, g]) => x.setDrawRange(g.i0, g.m));
  return { grupo, cab, un, L, forca, sombra, mj, uDs, enxuga, mm, mt, mp };
}
