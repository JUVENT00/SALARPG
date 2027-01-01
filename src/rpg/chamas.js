// Tudo que é fogo: a lareira, as onze velas (cada uma acende e apaga sozinha, com faísca), os lampiões, e a poeira que passa na luz.
import * as THREE from 'three';
import { COMUM } from '../glsl.js'; import { CARTAZ_V, LABAREDA_F, FAISCA_V, FAISCA_F, POEIRA_F, RUIDO, ru, h1 } from '../fogo.js';
const G = THREE.GLSL3;
const VELA_F = COMUM + RUIDO + /* glsl */`
uniform float uT; uniform vec4 uV[14]; in vec2 q; flat in float sd; out vec4 sai;
void main(){
  vec4 v=uV[int(sd+.5)]; if(v.w<.01) discard; float y=(q.y-.07)/(.80*v.z); float x=q.x*1.02;
  float h=s01(y); x-=v.x*h*h*.9+v.y*.10*sin(h*6.-uT*9.+sd*3.)*h*h;
  float w=.40*pow(h,.55)*pow(1.-h,.72)*1.62; w=max(w,1e-4); float d=abs(x)/w; float dentro=(1.-smoothstep(.62,1.06,d))*step(0.,y)*step(y,1.); float nuc=1.-smoothstep(.0,.78,d);
  vec3 c=vec3(1.,.36,.055)*dentro*3.2+vec3(1.,.70,.28)*nuc*dentro*smoothstep(.10,.42,h)*13.+vec3(1.,.86,.55)*pow(nuc,2.)*smoothstep(.22,.45,h)*smoothstep(1.,.60,h)*9.;
  c*=mix(.30,1.,smoothstep(.05,.34,h+d*.12)); c+=vec3(.05,.16,1.)*dentro*smoothstep(.26,.02,h)*(.35+.9*smoothstep(.35,.95,d))*1.3;
  float r=length(vec2(q.x*.5,(q.y-.45)*1.2)); c+=vec3(1.,.48,.14)*exp(-r*r*16.)*.30*smoothstep(1.,.5,abs(q.x))*smoothstep(.0,.15,q.y)*smoothstep(1.,.8,q.y);
  sai=vec4(c*v.w,1.);
}`;
const POEIRA_V = COMUM + /* glsl */`
uniform mat4 viewMatrix,projectionMatrix; uniform float uT,uEsc; uniform vec4 uVp[3]; in vec4 s; out vec3 co;
void main(){ vec3 P=vec3(-1.5+3.*s.x,.80+1.0*fract(s.y+uT*.0035*(s.w-.35)),-2.3+4.6*s.z); P+=vec3(sin(uT*.21+s.w*40.),sin(uT*.17+s.x*50.)*.6,cos(uT*.19+s.y*60.))*.075;
  vec3 l=vec3(0.); for(int i=0;i<3;i++){ vec3 d=uVp[i].xyz-P; l+=vec3(1.,.57,.225)*.020*uVp[i].w/(dot(d,d)+.006); } vec3 d=vec3(0.,.55,-3.8)-P; l+=vec3(1.,.43,.145)*.42/dot(d,d); d=vec3(-2.97,1.8,.85)-P; l+=vec3(.36,.52,1.)*.05/dot(d,d);
  vec4 q=viewMatrix*vec4(P,1.); float z=-q.z; float tam=uEsc*(.0009+.0014*s.w*s.w)/z; float g=max(tam,1.5); co=l*(.30+.70*sin(uT*.6*(.4+s.x)+s.z*50.)*sin(uT*.6*(.4+s.x)+s.z*50.))*min(1.,tam*tam/(g*g)*2.2)*smoothstep(.12,.45,z)*.5; gl_PointSize=min(g,9.); gl_Position=projectionMatrix*q; }`;
// estalo: sai do pavio na hora que a vela acende
const ESTALO_V = COMUM + /* glsl */`
uniform mat4 viewMatrix,projectionMatrix; uniform float uT,uEsc; uniform vec4 uE[4]; in vec4 s; out float br; out float ve;
void main(){ vec4 e=uE[int(s.w*3.99)]; float t=(uT-e.w)/(.5+.8*s.x); br=0.; ve=s.y; vec3 P=e.xyz; if(t>0.&&t<1.){ float a=s.y*6.2832; vec3 v=vec3(cos(a),1.1+1.3*s.z,sin(a))*(.10+.16*s.x); P+=v*t*.9-vec3(0.,.16*t*t,0.); br=pow(1.-t,1.6)*smoothstep(0.,.05,t); }
  vec4 q=viewMatrix*vec4(P,1.); gl_Position=br>0.?projectionMatrix*q:vec4(2.,2.,2.,1.); gl_PointSize=max(1.6,uEsc*(.0028+.003*s.z)/-q.z); }`;
export function criaChamas(luz, S, q) {
  const grupo = new THREE.Group(), un = S.un, uT = un.uT, uF = { value: new THREE.Vector2(.5, .5) }, uV = { value: Array.from({ length: 14 }, () => new THREE.Vector4(0, 0, 1, 0)) }, uEsc = { value: 700 }, uE = { value: Array.from({ length: 4 }, () => new THREE.Vector4(0, 0, 0, -99)) };
  const soma = { blending: THREE.AdditiveBlending, transparent: true, depthWrite: false }, mat = (v, f, u) => new THREE.RawShaderMaterial({ glslVersion: G, vertexShader: v, fragmentShader: f, uniforms: { uCam: luz.uCam, uT, ...u }, side: THREE.DoubleSide, ...soma });
  const poe = (g, m, o) => { const x = new THREE.Mesh(g, m); x.frustumCulled = false; x.renderOrder = o; grupo.add(x); return x; };
  const cartazes = l => { const c = [], p = [], t = [], X = []; l.forEach(([pe, tam], i) => { for (const [a, b] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { c.push(a, b); p.push(...pe); t.push(...tam); } X.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3); }); const g = new THREE.BufferGeometry(), f = (a, n) => new THREE.BufferAttribute(new Float32Array(a), n); g.setAttribute('canto', f(c, 2)); g.setAttribute('pe', f(p, 3)); g.setAttribute('tam', f(t, 3)); g.setIndex(X); return g; };
  poe(cartazes([[[.06, .10, -4.02], [1.12, .94, .13]], [[.02, .11, -3.93], [1.02, .82, .47]], [[.09, .10, -3.84], [.90, .62, .81]], [[.03, .09, -3.77], [.72, .38, .29]]]), mat(CARTAZ_V, LABAREDA_F, { uF }), 5);
  const vs = S.cab.velas, ls = S.cab.lampioes; poe(cartazes([...vs.map((p, i) => [[p[0], p[1] - .0215, p[2]], [.034, .062, i]]), ...ls.map((p, i) => [[p[0], p[1] - .045, p[2]], [.050, .092, 11 + i]])]), mat(CARTAZ_V, VELA_F, { uV }), 6);
  const sorte = (n, sem) => { const a = new Float32Array(n * 4); for (let i = 0; i < a.length; i++) a[i] = h1(i * 1.37 + sem); return a; };
  const pontos = (n, v, f, u, sem) => { const g = new THREE.BufferGeometry(); g.setAttribute('s', new THREE.BufferAttribute(sorte(n, sem), 4)); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); const p = new THREE.Points(g, mat(v, f, u)); p.frustumCulled = false; p.renderOrder = 7; grupo.add(p); return p; };
  pontos(54, FAISCA_V, FAISCA_F, { uEsc }, 3.1); pontos(q.poeira ?? 220, POEIRA_V, POEIRA_F, { uEsc, uVp: un.uVp }, 8.7); pontos(96, ESTALO_V, FAISCA_F, { uEsc, uE }, 12.9);
  const quer = new Float32Array(11), tem = new Float32Array(11), sai = new Float32Array(11), est = { humor: 0, raio: 0, prox: 9, serie: [], fogo: 1, l: [1, 1] }; let prox = 0, t = 0;
  /** acende ou apaga a vela de um lugar. ja = sem esperar */
  const acende = (i, sim, ja) => { const v = sim ? 1 : 0; if (quer[i] === v && !ja) return; quer[i] = v; if (ja) { tem[i] = v; return; } if (sim) { const p = vs[i]; uE.value[prox].set(p[0], p[1] - .012, p[2], t + .02); prox = (prox + 1) % 4; } };
  /** 1: todas as chamas sobem com faísca. -1: quase apagam e voltam */
  const humor = v => { est.humor = v; if (v > 0) { const l = [...Array(11).keys()].filter(i => quer[i]).sort(() => Math.random() - .5).slice(0, 4); l.forEach((i, k) => { const p = vs[i]; uE.value[k].set(p[0], p[1] - .012, p[2], t + .05 + k * .09); }); } };
  /** anda um passo. devolve true quando cai um raio */
  function anda(t_, dt, raio) {
    t = t_; uT.value = t; const g = 1 + .11 * ru(t * .9, 1) + .09 * ru(t * 2.7, 2) + .06 * ru(t * 7.3, 3), l = .17 * ru(t * 1.6, 4) + .12 * ru(t * 4.1, 5) + .05 * ru(t * 9.7, 6), fa = .5 * g * (1 + l), fb = .5 * g * (1 - l); uF.value.set(fa, fb); est.fogo = g; est.lado = fb - fa; est.humor *= Math.exp(-dt * (est.humor > 0 ? 1.25 : .95)); if (Math.abs(est.humor) < .01) est.humor = 0; const hu = est.humor > 0 ? 1 + .75 * est.humor : 1 + .80 * est.humor;
    for (let i = 0; i < 14; i++) { const vela = i < 11, s = 20 + i * 7.3; let k = 1; if (vela) { tem[i] += (quer[i] - tem[i]) * (1 - Math.exp(-dt * (quer[i] > tem[i] ? 5.5 : 9))); if (Math.abs(quer[i] - tem[i]) < .004) tem[i] = quer[i]; k = tem[i]; }
      k *= hu; if (k <= 0) { uV.value[i].w = 0; if (vela) sai[i] = 0; continue; }
      const so = Math.max(0, ru(t * .23, s + 9) - .45) * 1.6, b = 1 + .035 * ru(t * 2.1, s) + .03 * ru(t * 6.3, s + 1) + so * .28 * ru(t * 8.5, s + 2), h = .17 * ru(t * .8, s + 3) + .09 * ru(t * 3.3, s + 4) + so * .7 * ru(t * 6.1, s + 5); uV.value[i].set(h * .9, .25 + so * 1.6, (.94 + .07 * ru(t * 1.7, s + 6) + .05 * ru(t * 5.2, s + 7) - so * .10) * (.35 + .65 * Math.min(1.35, k)), b * Math.min(1.3, k)); if (vela) sai[i] = b * k; else est.l[i - 11 > 0 ? 1 : 0] = b; }
    let caiu = false; if (raio === undefined) { est.prox -= dt; if (est.prox < 0) { est.prox = 16 + 26 * Math.random(); const f = .7 + .6 * Math.random(); est.serie = [[t, f], [t + .11 + .07 * Math.random(), f * .55], [t + .30 + .12 * Math.random(), f * .9]]; caiu = true; } }
    let r = 0; for (const [t0, f] of est.serie) { const d = t - t0; if (d >= 0 && d < 2) r += f * Math.exp(-d * 13) * (1 - Math.exp(-d * 90)); } if (raio > 0) r = raio; est.raio = r; est.jan = .92 + .08 * ru(t * .3, 60) + r * 9;
    S.forca(fa, fb, est.jan, sai, est.l[0], est.l[1]); S.mj.uniforms.uRaio.value = r * 1.3; return caiu;
  }
  /** as velas acesas mais perto de um ponto viram o brilho da mesa e da poeira */
  const perto = (x, z) => { const o = vs.map((v, i) => [sai[i] > .01 ? Math.hypot(v[0] - x, v[2] - z) : 9 + i, i]).sort((a, b) => a[0] - b[0]); for (let k = 0; k < 3; k++) { const i = o[k][1], v = vs[i]; un.uVp.value[k].set(v[0], v[1], v[2], sai[i]); } };
  return { grupo, anda, acende, humor, perto, est, sai, quer, tem, uEsc };
}
