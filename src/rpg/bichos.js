// Os bichos da mesa: um desenho só por bicho, textura única, nove ossos. A sombra do próprio corpo vem calculada em cada ponto
// pra qualquer lado de onde a luz venha, então vela e lareira batem certo sem precisar de mapa de sombra.
import * as THREE from 'three';
import { COMUM, LUZES } from '../glsl.js'; import { TBN } from '../sala.js'; import { malha, imagem } from '../carrega.js'; import { lugar, praSala, praCadeira, MESTRE } from './lugares.js';
const G = THREE.GLSL3, attr = (a, n, norm) => { const b = new THREE.BufferAttribute(a, n, norm); b.onUpload(function () { this.array = null; }); return b; };
/** nome na tela, classe, cor do nome no chat, começo do código de volta, e quanto o olho acende */
export const ELENCO = {
  lobo: { nome: 'Lobo', classe: 'bárbaro', cor: '#b9c6d6', volta: 'LOBO', olho: .9 }, raposa: { nome: 'Raposa', classe: 'maga', cor: '#ff9a52', volta: 'RAPOSA' }, corvo: { nome: 'Corvo', classe: 'clérigo', cor: '#e5cf9f', volta: 'CORVO', olho: 2.6 },
  sapo: { nome: 'Sapo', classe: 'rei', cor: '#8fd06a', volta: 'SAPO' }, panda: { nome: 'Panda', classe: 'mercador', cor: '#ffd75a', volta: 'PANDA' }, coelho: { nome: 'Coelho', classe: 'viajante', cor: '#f2a3b8', volta: 'COELHO' },
  rato: { nome: 'Rato', classe: 'lanceiro', cor: '#e0a878', volta: 'RATO' }, tartaruga: { nome: 'Tartaruga', classe: 'monge', cor: '#f08a78', volta: 'TARTARUGA' }, lagarto: { nome: 'Lagarto', classe: 'soldado', cor: '#c3c94e', volta: 'LAGARTO' },
  gato: { nome: 'Gato', classe: 'pirata', cor: '#ff7266', volta: 'GATO' }, javali: { nome: 'Javali', classe: 'capitão', cor: '#9fe07a', volta: 'JAVALI', olho: 2.4 }, touro: { nome: 'Touro', classe: 'minotauro', cor: '#ff6a4a', volta: 'TOURO', olho: 3 }, xama: { nome: 'Lobo', classe: 'xamã', cor: '#8fd8c8', volta: 'XAMA', olho: .7 },
  mestre: { nome: 'Mestre', classe: '', cor: '#ffcf87', dado: '#4a1228', volta: 'MESTRE' },
};
export const BICHOS = Object.keys(ELENCO).filter(n => n !== 'mestre');
const V = NL => COMUM + /* glsl */`
#define NL ${NL}
uniform vec3 uMin,uExt; uniform mat4 uMundo,viewMatrix,projectionMatrix; uniform vec4 uOsso[27]; uniform vec3 uLp[NL];
in vec4 pos,nor,osso,peso,v0,v1,v2; in vec2 uv; out vec3 vP,vN,vR; out vec2 vU; out float vA,vH; out float vS[NL];
void main(){
  vec3 p=uMin+pos.xyz*uExt; vec4 a=vec4(0.),b=vec4(0.),c=vec4(0.); ivec4 o=ivec4(osso+.5); float h=0.;
  for(int i=0;i<4;i++){ float w=peso[i]; int k=o[i]*3; a+=uOsso[k]*w; b+=uOsso[k+1]*w; c+=uOsso[k+2]*w; if(o[i]<4||o[i]==6) h+=w; }
  vec4 q=vec4(p,1.); mat3 M=mat3(uMundo); vP=(uMundo*vec4(dot(a,q),dot(b,q),dot(c,q),1.)).xyz; vN=M*vec3(dot(a.xyz,nor.xyz),dot(b.xyz,nor.xyz),dot(c.xyz,nor.xyz)); vR=p; vU=uv; vA=pos.w; vH=h;
  for(int i=0;i<NL;i++){ vec3 l=normalize((uLp[i]-vP)*M); vS[i]=clamp(1.6*(v0.x+v0.y*l.y+v0.z*l.z+v0.w*l.x+v1.x*l.x*l.y+v1.y*l.y*l.z+v1.z*(3.*l.z*l.z-1.)+v1.w*l.x*l.z+v2.x*(l.x*l.x-l.y*l.y)),0.,1.); }
  gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);
}`;
const F = (NL, rel) => COMUM + LUZES.replace('uniform vec3 uLp[4]; uniform vec3 uLc[4];', `uniform vec3 uLp[${NL}]; uniform vec3 uLc[${NL}];`) + TBN + /* glsl */`
#define NL ${NL}
uniform sampler2D uC,uN; uniform vec3 uOe[6]; uniform vec4 uOl[2]; uniform vec3 uCl; uniform float uPisca,uAceso,uPrim,uSurge,uSono,uT,uNo;
in vec3 vP,vN,vR; in vec2 vU; in float vA,vH; in float vS[NL]; out vec4 sai;
float h31(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float n3(vec3 p){ vec3 i=floor(p),f=p-i; f=f*f*(3.-2.*f); return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z); }
void main(){
  if(uPrim>.5&&vH>.34) discard; float brasa=0.;
  if(uSurge<1.){ float n=n3(vR*21.)*.65+n3(vR*53.)*.35,k=uSurge*1.25-.10+(vR.y-.9)*-.25; if(n>k) discard; brasa=smoothstep(.10,.0,k-n)*(1.-uSurge*uSurge); }
  vec3 N=normalize(vN),V=normalize(uCam-vP); if(!gl_FrontFacing) N=-N; vec3 Ng=N; vec3 t=texture(uC,vU).rgb,alb=t*t*(t*.305+.695); ${rel ? 'vec3 nr=texture(uN,vU).xyz; float met=step(nr.z,.5),rug=clamp(met>.5?nr.z*2.:nr.z*2.-1.,.10,1.); N=relevo(N,vP,vU,nr.xy*2.-1.,1.);' : 'float met=0.,rug=.72;'}
  float olho=0.,pal=0.;
  for(int i=0;i<2;i++){ vec4 r=uOl[i]; if(r.x<=0.) continue; vec3 d=vR-uOe[i*3],n=uOe[i*3+1]; vec3 lat=normalize(vec3(n.z,0.,-n.x)); float a=dot(d,lat)*r.x,b=dot(d,cross(n,lat))*r.y,pr=dot(d,n); float e=a*a+b*b; if(e<1.&&pr<r.z*.45&&pr>-r.z*1.3){
      float y=mix(1.25,-.80,uPisca)+(1.-a*a)*mix(-.06,-.14,uPisca),l=smoothstep(y-.03,y+.05,b)*step(.001,uPisca)*smoothstep(1.,.93,e); olho=max(olho,smoothstep(1.,.80,e)*(1.-l)); pal=max(pal,l); if(l>0.) alb=mix(alb,uOe[i*3+2]*(.52+.48*smoothstep(y,y+.30,b)),l); } }
  rug=mix(mix(rug,.10,olho*.9),.78,pal); met*=1.-pal; if(pal>.5) N=Ng;
  if(uSono>0.){ float l=dot(alb,vec3(.3,.55,.15)); alb=mix(alb,vec3(l)*vec3(.72,.80,.95)*.62,uSono*.85); }
  float nv=max(dot(N,V),.03),a=rug*rug; vec3 f0=mix(vec3(.04),alb*1.5+.02,met),dif=vec3(0.),esp=vec3(0.);
  for(int i=0;i<NL;i++){ vec3 d=uLp[i]-vP; float r2=dot(d,d); vec3 L=d*inversesqrt(r2); float s=vS[i]; s=s*s*.35+s*.65; vec3 E=uLc[i]/r2*s; float nl=dot(N,L); dif+=E*s01((nl+.16)/1.16)*smoothstep(-.30,.20,dot(Ng,L));
    if(nl>0.){ vec3 H=normalize(L+V); float aa=i==0?max(a,.012):min(1.,a+.06); esp+=E*nl*D_ggx(s01(dot(N,H)),aa)*V_sm(nl,nv,aa)*F_sch(f0,s01(dot(V,H))); } }
  float ao=mix(.30,1.,vA)*mix(.72,1.,s01(Ng.y*.5+.5)); vec3 am=ambiente(N)*ao; vec3 Fe=f0+(max(vec3(1.-rug),f0)-f0)*pow(1.-nv,5.),env=espelho(reflect(-V,N),rug)*Fe*ao*mix(mix(.9,.35,rug),1.3,met)*(1.+olho*1.6);
  vec3 c=alb*(dif*1.12+am)*(1.-met*.88)+min(esp,vec3(9.))*mix(1.,1.,met)+env; c+=alb*(am*1.6+dif*.35)*pow(1.-nv,3.)*(1.-met)*.55;
  float luma=max(alb.r,max(alb.g,alb.b)); c+=alb*olho*uAceso*smoothstep(.05,.30,luma)*(1.+.12*sin(uT*3.1)); c+=vec3(1.,.34,.05)*brasa*7.;
  sai=vec4(clamp(c,0.,30.),1.);
}`;
const fila = new Map();
/** baixa um bicho uma vez só; quem pedir de novo ganha o mesmo */
export function carregaBicho(nome, q) {
  if (!fila.has(nome)) fila.set(nome, (async () => {
    const [m, c, n] = await Promise.all([malha(`rpg/${nome}.bin`), imagem(`rpg/${nome}_c.webp`), q.relevo ? imagem(`rpg/${nome}_n.webp`) : null]);
    const T = async im => { if (!im) return null; if (q.tex < im.width && self.createImageBitmap) { try { const k = await createImageBitmap(im, { resizeWidth: q.tex, resizeHeight: q.tex, resizeQuality: 'high' }); im.close && im.close(); im = k; } catch (e) { /* fica grande mesmo */ } } const t = new THREE.Texture(im); t.flipY = false; t.premultiplyAlpha = false; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = Math.min(4, q.aniso); t.needsUpdate = true; t.onUpdate = () => { t.onUpdate = null; }; return t; };
    const g = new THREE.BufferGeometry(); for (const [k, nn] of [['pos', 4], ['nor', 4], ['uv', 2], ['peso', 4], ['v0', 4], ['v1', 4], ['v2', 4]]) g.setAttribute(k, attr(m[k], nn, true)); g.setAttribute('osso', attr(m.osso, 4, false)); g.setIndex(attr(m.idx, 1)); return { cab: m.cab, g, c: await T(c), n: await T(n), sombra: m.sombra };
  })().catch(e => { fila.delete(nome); throw e; })); return fila.get(nome);
}
const progs = {}, guardado = {}, olha = (o, i) => o && o[i];
// continhas de ossos (vetor de 3, matriz de 9 por linha)
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], som = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], tam = a => Math.sqrt(dot(a, a)), nrm = a => { const l = tam(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }, cruz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const mv = (m, v) => [m[0] * v[0] + m[1] * v[1] + m[2] * v[2], m[3] * v[0] + m[4] * v[1] + m[5] * v[2], m[6] * v[0] + m[7] * v[1] + m[8] * v[2]], mm = (a, b) => { const r = new Array(9); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) r[i * 3 + j] = a[i * 3] * b[j] + a[i * 3 + 1] * b[3 + j] + a[i * 3 + 2] * b[6 + j]; return r; };
const rx = a => { const c = Math.cos(a), s = Math.sin(a); return [1, 0, 0, 0, c, -s, 0, s, c]; }, ry = a => { const c = Math.cos(a), s = Math.sin(a); return [c, 0, s, 0, 1, 0, -s, 0, c]; }, rz = a => { const c = Math.cos(a), s = Math.sin(a); return [c, -s, 0, s, c, 0, 0, 0, 1]; }, ID = [1, 0, 0, 0, 1, 0, 0, 0, 1];
const arco = (a, b) => { a = nrm(a); b = nrm(b); const v = cruz(a, b), c = dot(a, b), k = 1 / (1 + Math.max(c, -.999)); return [c + v[0] * v[0] * k, v[0] * v[1] * k - v[2], v[0] * v[2] * k + v[1], v[1] * v[0] * k + v[2], c + v[1] * v[1] * k, v[1] * v[2] * k - v[0], v[2] * v[0] * k - v[1], v[2] * v[1] * k + v[0], c + v[2] * v[2] * k]; };
const pr = (a, b, x) => Math.min(b, Math.max(a, x)), su = x => { x = pr(0, 1, x); return x * x * (3 - 2 * x); }, sorte = (a, b) => a + (b - a) * Math.random();
export class Bicho {
  constructor(nome, d, luz, q) {
    this.nome = nome; this.d = d; this.J = d.cab.junta; this.q = q; const NL = this.NL = q.luzes, k = NL + (q.relevo ? 'r' : ''); progs[k] = progs[k] || [V(NL), F(NL, q.relevo)]; const c = d.cab, ol = c.olhos || [];
    const Oe = [], Ol = []; for (let i = 0; i < 2; i++) { const e = ol[i]; if (e) { Oe.push(new THREE.Vector3(...e.c), new THREE.Vector3(...e.n), new THREE.Vector3(...e.cor)); Ol.push(new THREE.Vector4(1 / e.r[0], 1 / e.r[1], Math.max(...e.r), 0)); } else { Oe.push(new THREE.Vector3(), new THREE.Vector3(0, 0, 1), new THREE.Vector3()); Ol.push(new THREE.Vector4()); } }
    this.ossos = Array.from({ length: 27 }, (_, i) => new THREE.Vector4(i % 3 === 0 ? 1 : 0, i % 3 === 1 ? 1 : 0, i % 3 === 2 ? 1 : 0, 0)); this.mundo = new THREE.Matrix4(); this.Lp = Array.from({ length: NL }, () => new THREE.Vector3(0, 1, 0)); this.Lc = Array.from({ length: NL }, () => new THREE.Vector3()); this.SH = Array.from({ length: 9 }, () => new THREE.Vector3());
    this.un = { uCam: luz.uCam, uAmb: luz.uAmb, uAmbF: luz.uAmbF, uLp: { value: this.Lp }, uLc: { value: this.Lc }, uSH: { value: this.SH }, uMin: { value: c.min }, uExt: { value: c.max.map((v, i) => v - c.min[i]) }, uMundo: { value: this.mundo }, uOsso: { value: this.ossos }, uC: { value: d.c }, uN: { value: d.n }, uOe: { value: Oe }, uOl: { value: Ol }, uPisca: { value: 0 }, uAceso: { value: (ELENCO[nome] || {}).olho || 0 }, uPrim: { value: 0 }, uSurge: { value: 1 }, uSono: { value: 0 }, uT: luz.uT };
    this.mat = new THREE.RawShaderMaterial({ glslVersion: G, vertexShader: progs[k][0], fragmentShader: progs[k][1], uniforms: this.un, side: THREE.DoubleSide }); guardado[k] = guardado[k] || this.mat; this.fixo = guardado[k] === this.mat; this.raiz = new THREE.Group(); this.raiz.matrixAutoUpdate = false; const me = this.malha = new THREE.Mesh(d.g, this.mat); me.frustumCulled = false; this.raiz.add(me); if (c.brasa) this.brasas(c.brasa, luz);
    this.s = { resp: sorte(0, 9), rit: sorte(.85, 1.15), yaw: 0, pit: 0, rol: 0, vy: 0, vp: 0, alvo: null, ate: 0, pisca: sorte(1, 5), pk: 0, sem: sorte(0, 99), joga: -1, fala: 0, sono: 0, querSono: 0, surge: 1, tremor: 0, caido: 0, querCaido: 0, dano: 0 }; this.lugar = -1; this.olha = null; this.cab = [0, 1.2, 0];
    // medidas do braço
    for (const l of 'ED') { const S = this.J['braco' + l], E = this.J['ante' + l], W = this.J['mao' + l]; this['b' + l] = { S, E, W, P: this.J['ponta' + l], l1: tam(sub(E, S)), l2: tam(sub(W, E)) }; }
  }
  /** mestre: dois olhos de brasa no escuro do capuz */
  brasas(p, luz) {
    const g = new THREE.BufferGeometry(), c = [], o = [], X = []; p.forEach((e, i) => { for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { c.push(...e); o.push(a, b, i ? -1 : 1); } X.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3); }); g.setAttribute('ce', new THREE.BufferAttribute(new Float32Array(c), 3)); g.setAttribute('k', new THREE.BufferAttribute(new Float32Array(o), 3)); g.setIndex(X);
    const m = new THREE.RawShaderMaterial({ glslVersion: G, uniforms: { ...this.un }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, vertexShader: COMUM + 'uniform mat4 uMundo,viewMatrix,projectionMatrix; uniform vec4 uOsso[27]; in vec3 ce,k; out vec3 u; void main(){ vec4 q=vec4(ce,1.); vec4 v=viewMatrix*uMundo*vec4(dot(uOsso[6],q),dot(uOsso[7],q),dot(uOsso[8],q),1.); v.xy+=k.xy*.055; v.z+=.03; u=k; gl_Position=projectionMatrix*v; }',
      fragmentShader: COMUM + 'uniform float uT,uPisca,uSono,uSurge; in vec3 u; out vec4 sai; void main(){ vec2 p=u.xy; p.y+=p.x*u.z*-.34; float ab=mix(1.,.06,uPisca); float d=length(p*vec2(2.1,5.4/ab)); float n=.86+.14*sin(uT*2.3+u.z)+.06*sin(uT*9.1); float nu=exp(-d*d*1.5),ha=exp(-dot(u.xy,u.xy)*5.2)*mix(1.,.25,uPisca); vec3 c=vec3(1.,.55,.12)*nu*9.+vec3(1.,.9,.6)*nu*nu*nu*10.+vec3(1.,.24,.03)*ha*.42; c*=n*(1.-uSono*.9)*uSurge*smoothstep(1.,.7,max(abs(u.x),abs(u.y))); sai=vec4(c,1.); }' });
    const x = new THREE.Mesh(g, m); x.frustumCulled = false; x.renderOrder = 4; this.raiz.add(x);
  }
  senta(s) { this.lugar = s; const l = lugar(s), c = Math.cos(l.ry), k = Math.sin(l.ry); this.mundo.set(c, 0, k, l.x, 0, 1, 0, 0, -k, 0, c, l.z, 0, 0, 0, 1); this.cab = praSala(s, 0, this.J.cabeca[1] + .12, this.J.cabeca[2] + .05); }
  /** topo da cabeça, em pontos da sala: é onde o nome flutua */
  topo(o) { const c = su(this.s.caido); return praSala(this.lugar, 0, this.J.topo[1] + .055 + (this.desce || 0) - c * (this.J.topo[1] - .96) * .9, pr(-.2, .2, this.J.topo[2]) + c * .26, o); }
  /** levou pancada: o corpo vai pra trás num tranco */
  apanha(f = 1) { this.s.dano = Math.max(this.s.dano, f); }
  /** vida zerada: desaba por cima da mesa, e levanta quando alguém cura */
  cai(sim) { this.s.querCaido = sim ? 1 : 0; }
  surge() { this.s.surge = 0; } joga() { this.s.joga = 0; } fala(d = 1.6) { this.s.fala = Math.max(this.s.fala, d); }
  /** p = ponto da sala pra onde olhar, d = por quanto tempo */
  mira(p, d = 2) { this.s.alvo = p; this.s.ate = d; }
  passo(t, dt, roda) {
    const s = this.s, J = this.J, u = this.un; if (s.surge < 1) s.surge = Math.min(1, s.surge + dt / 1.25); u.uSurge.value = s.surge; s.sono += (s.querSono - s.sono) * (1 - Math.exp(-dt * 2.2)); if (s.sono < .003 && !s.querSono) s.sono = 0; s.caido += (s.querCaido - s.caido) * (1 - Math.exp(-dt * (s.querCaido ? 3.6 : 2.4))); if (s.caido < .003 && !s.querCaido) s.caido = 0; s.dano *= Math.exp(-dt * 4.6); const cai = su(s.caido), tr = s.dano * Math.cos((1 - s.dano) * 5); u.uSono.value = Math.max(s.sono, cai);
    // pra onde olha
    s.ate -= dt; if (s.ate < 0) { s.ate = sorte(1.6, 5.2); s.alvo = roda ? roda(this) : null; }
    let qy = 0, qp = .04; if (s.alvo) { const a = praCadeira(this.lugar, s.alvo[0], s.alvo[1], s.alvo[2]), c = J.cabeca, d = [a[0] - c[0], a[1] - c[1] - .13, a[2] - c[2] - .05], h = Math.hypot(d[0], d[2]); qy = pr(-1.02, 1.02, Math.atan2(d[0], Math.max(.05, d[2]))); qp = pr(-.34, .44, Math.atan2(-d[1], h)); }
    qy = qy * (1 - s.sono) * (1 - cai) + cai * (s.sem > 50 ? .55 : -.55); qp = (qp * (1 - s.sono) + .38 * s.sono) * (1 - cai) + .30 * cai; s.vy += ((qy - s.yaw) * 26 - s.vy * 9.2) * dt; s.vp += ((qp - s.pit) * 26 - s.vp * 9.2) * dt; s.yaw += s.vy * dt; s.pit += s.vp * dt; if (!(Math.abs(s.yaw) < 3)) s.yaw = s.vy = 0; if (!(Math.abs(s.pit) < 3)) s.pit = s.vp = 0;
    // pisca
    s.pisca -= dt; if (s.pisca < 0) { s.pk = .0001; s.pisca = Math.random() < .18 ? .28 : sorte(1.8, 6.5); } let pk = 0; if (s.pk > 0) { s.pk += dt; pk = s.pk < .07 ? su(s.pk / .07) : s.pk < .11 ? 1 : 1 - su((s.pk - .11) / .15); if (s.pk > .27) s.pk = 0; } u.uPisca.value = Math.max(pk, su(s.sono * 1.3), su(s.caido * 1.3), su(s.dano * 1.6));
    // respira
    const w = t * 1.55 * s.rit + s.resp, re = Math.sin(w) * (.9 + .1 * Math.sin(w * .31)), lento = Math.sin(t * .37 + s.sem) * .6 + Math.sin(t * .83 + s.sem * 2) * .4; s.fala = Math.max(0, s.fala - dt); const fa = su(s.fala * 2.5), ac = fa * (Math.sin(t * 7.1 + s.sem) * .5 + Math.sin(t * 4.3) * .5);
    const R1 = mm(rx(-.011 * re + .012 * lento + s.pit * .10 + .05 * s.sono + .80 * cai - .17 * tr), mm(ry(s.yaw * .17 + .012 * Math.sin(t * .29 + s.sem)), rz(.007 * lento))), jp = J.peito, jy = jp[1] + .0028 * re - .035 * cai, jz = jp[2] + .05 * cai, M1 = p => som(mv(R1, sub(p, jp)), [jp[0], jy, jz]);
    const R2 = mm(ry(s.yaw * .86), mm(rx(s.pit * .88 + .010 * re + ac * .055), rz(.030 * lento - s.yaw * .07 + fa * .03 * Math.sin(t * 2.7)))), jc = M1(J.cabeca);
    this.poe(0, ID, [0, 0, 0], [0, 0, 0]); this.poe(1, R1, jp, [jp[0], jy, jz]); this.poe(2, R2, J.cabeca, jc);
    // braços: a mão fica plantada na mesa; quando joga o dado ela pega, chacoalha e solta
    for (const l of 'ED') { const b = this['b' + l], e = l === 'E' ? 1 : -1; let W = b.W, Rm = ID;
      if (l === 'D' && s.joga >= 0) { const k = s.joga, pega = su(k / .24), sobe = su((k - .22) / .20), solta = su((k - .60) / .13), volta = su((k - .86) / .40), ch = sobe * (1 - solta) * Math.sin(k * 46) * .018; const a = [-b.W[0] * .72 + b.W[0] * .0, .012, .075].map((v, i) => i === 0 ? v * pega * .55 : v * pega); W = [b.W[0] + a[0] + ch, b.W[1] + a[1] + sobe * .165 - solta * .115, b.W[2] + a[2] - sobe * .11 + solta * .15].map((v, i) => v + (b.W[i] - v) * volta); Rm = mm(rx((-.55 * sobe + .75 * solta) * (1 - volta)), rz(.5 * sobe * (1 - solta) * (1 - volta))); }
      else if (fa > 0 && l === 'E') { const k = fa * (.55 + .45 * Math.sin(t * 2.9 + s.sem)); W = [b.W[0] + .012 * k, b.W[1] + .052 * k, b.W[2] - .015 * k]; Rm = mm(rx(-.30 * k), rz(.18 * ac)); }
      const S = M1(b.S), d = sub(W, S), L0 = tam(d), L = Math.min(L0, (b.l1 + b.l2) * .999), x = nrm(d), a = (b.l1 * b.l1 + L * L - b.l2 * b.l2) / (2 * L), h = Math.sqrt(Math.max(0, b.l1 * b.l1 - a * a)); let p = sub(b.E, b.S); const x0 = nrm(sub(b.W, b.S)); p = sub(p, x0.map(v => v * dot(p, x0))); p = sub(p, x.map(v => v * dot(p, x))); const pl = tam(p); p = pl > 1e-4 ? p.map(v => v / pl) : nrm([.6 * e, -.7, -.3]); const E = som(som(S, x, a), p, h), W2 = som(S, x, L), Ra = arco(sub(b.E, b.S), sub(E, S)), Rb = arco(sub(b.W, b.E), sub(W2, E)), i = l === 'E' ? 3 : 6; this.poe(i, Ra, b.S, S); this.poe(i + 1, Rb, b.E, E); this.poe(i + 2, Rm, b.W, W2); if (l === 'D') this.mao = som(W2, mv(Rm, sub(b.P, b.W)), .62); }
    if (s.joga >= 0) { s.joga += dt; if (s.joga > 1.3) s.joga = -1; }
  }
  poe(i, R, j, n) { const o = this.ossos, k = i * 3; for (let r = 0; r < 3; r++) o[k + r].set(R[r * 3], R[r * 3 + 1], R[r * 3 + 2], n[r] - (R[r * 3] * j[0] + R[r * 3 + 1] * j[1] + R[r * 3 + 2] * j[2])); }
  // o primeiro material de cada tipo nunca é jogado fora: é ele que mantém o programa da placa de vídeo pronto pros próximos
  solta() { if (!this.fixo) this.mat.dispose(); this.raiz.removeFromParent(); }
}
/** escolhe as luzes de cada lugar: lareira, janela e as velas mais fortes dali; o resto entra somado no ambiente */
export function ilumina(b, S, C, NL) {
  const cab = S.cab, L = cab.luz, pi = Math.PI, s = b.lugar, P = b.cab, V = L.int.vela / pi, sh = cab.prov.sh[s], K = [], pe = C.sai; const I = [...pe]; // canais: 0,1 lareira 2 janela 3..13 velas 14,15 lampiões
  const cv = L.cor.vela, cf = L.cor.fogo, cj = L.cor.jan, cl = L.cor.lamp; for (let i = 0; i < 11; i++) if (I[i] > .004) { const v = cab.velas[i], r2 = (v[0] - P[0]) ** 2 + (v[1] - P[1]) ** 2 + (v[2] - P[2]) ** 2; K.push([I[i] / r2 * (i === s ? 3 : 1), i, v, I[i] * V, cv]); } K.sort((a, c) => c[0] - a[0]);
  const fx = .13 * (C.est.lado || 0) * 2; const cand = [[0, .55, -3.8, L.int.fogo / pi * C.est.fogo, cf]]; const nv = Math.min(K.length, NL - (NL > 3 ? 2 : 1)); const lp = b.Lp, lc = b.Lc; let n = 0; const usa = (p, f, c) => { lp[n].set(p[0], p[1], p[2]); lc[n].set(c[0] * f, c[1] * f, c[2] * f); n++; };
  const w = new Array(16); w[0] = w[1] = C.est.fogo; w[2] = C.est.jan; for (let i = 0; i < 11; i++) w[3 + i] = I[i]; w[14] = C.est.l[0]; w[15] = C.est.l[1]; const q = b._q || (b._q = new Float32Array(27)); q.fill(0); for (let c = 0; c < 16; c++) { const f = w[c]; if (f < .004) continue; const m = sh[c]; for (let k = 0; k < 9; k++) for (let j = 0; j < 3; j++) q[k * 3 + j] += m[k][j] * f; }
  const junta = (p, f, c, vis) => { const d = [p[0] - P[0], p[1] - P[1], p[2] - P[2]], r2 = dot(d, d), e = nrm(d), E = f * vis / r2, x = e[0], y = e[1], z = e[2], g = [.25, .5 * y, .5 * z, .5 * x, .9375 * x * y, .9375 * y * z, .078125 * (3 * z * z - 1), .9375 * x * z, .234375 * (x * x - y * y)]; for (let k = 0; k < 9; k++) for (let j = 0; j < 3; j++) q[k * 3 + j] += g[k] * E * c[j]; };
  // a vela da própria cadeira (ou a mais forte) vem primeiro: é ela que faz o brilho no olho
  for (let i = 0; i < nv; i++) usa(K[i][2], K[i][3], cv); for (let i = nv; i < K.length; i++) junta(K[i][2], K[i][3], cv, .6);
  const longe = 1 / (1 + Math.max(0, (P[2] + 1.6)) * .28); usa([fx, .62, -3.75], L.int.fogo / pi * C.est.fogo * (s === 10 ? .55 : longe), cf); if (n < NL) usa([-2.97, 1.8, .85], L.int.jan / pi * 2 * C.est.jan * (P[0] < 0 ? .5 : 1), cj); else junta([-2.97, 1.8, .85], L.int.jan / pi * C.est.jan, cj, .6);
  for (const [i, k] of [[0, 0], [1, 1], [2, 1]]) { const v = cab.lampioes[i]; junta(v, L.int.lamp / pi * C.est.l[k], cl, .7); } while (n < NL) { lc[n].set(0, 0, 0); lp[n].set(0, 2, 0); n++; }
  for (let k = 0; k < 9; k++) b.SH[k].set(q[k * 3], q[k * 3 + 1], q[k * 3 + 2]);
}
