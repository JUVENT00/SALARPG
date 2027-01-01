// O que se mexe na sala: labareda, chama de vela, faísca, poeira no ar e pelo solto do lobo.
import * as THREE from 'three';
import { COMUM } from './glsl.js';
const G = THREE.GLSL3;
export const RUIDO = /* glsl */`
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float a=.53,r=0.;for(int i=0;i<4;i++){r+=a*n2(p);p=mat2(1.62,1.18,-1.18,1.62)*p+5.3;a*=.5;}return r;}
`;
// cartaz que gira só em pé: a chama não deita quando a câmera olha de cima
export const CARTAZ_V = COMUM + /* glsl */`
uniform mat4 viewMatrix,projectionMatrix; uniform vec3 uCam; in vec2 canto; in vec3 pe; in vec3 tam; out vec2 q; flat out float sd;
void main(){ vec3 d=uCam-pe; vec3 x=normalize(vec3(d.z,0.,-d.x)); vec3 f=normalize(vec3(d.x,0.,d.z)); float in_=clamp(d.y/max(.05,length(d.xz)),-.9,.9);
  vec3 P=pe+x*canto.x*tam.x*.5+vec3(0.,canto.y*tam.y,0.)-f*(canto.y*tam.y*in_*.30); q=canto; sd=tam.z; gl_Position=projectionMatrix*viewMatrix*vec4(P,1.); }`;
export const LABAREDA_F = COMUM + RUIDO + /* glsl */`
uniform float uT; uniform vec2 uF; in vec2 q; flat in float sd; out vec4 sai;
void main(){
  float y=q.y,t=uT*1.05+sd*7.; vec2 p=q; 
  p.x+=(fb(vec2(q.x*1.5+sd*3.,y*1.5-t*1.15))-.5)*.80*smoothstep(.02,.8,y)+.09*sin(t*1.7+y*4.+sd)*y;
  float lado=mix(uF.x,uF.y,s01(q.x*.5+.5))*2.;
  float corpo=1.-smoothstep(.30,1.02,abs(p.x));
  float lingua=smoothstep(.22,.86,n2(vec2(p.x*4.6+sd*5.,t*.62)))*.95+n2(vec2(p.x*9.3-sd*3.,t*1.25))*.26;   // cada lingua sobe e desce sozinha
  float alt=corpo*(.10+.98*lingua)*(.55+.45*lado);
  float n=fb(vec2(p.x*4.2+sd*2.,y*2.1-t*2.5)),m=fb(vec2(p.x*9.5+sd,y*3.6-t*3.9));
  float f=alt-y*1.02+(n-.5)*(.14+.80*y)+(m-.5)*.15;
  float k=smoothstep(.0,.34,f); float fio=.35+1.3*smoothstep(.28,.72,m); float oco=mix(1.,.30,smoothstep(.06,.50,f)*smoothstep(.42,.0,y));
  vec3 c=vec3(1.,.120,.006)*k*fio*.66+vec3(1.,.255,.020)*k*k*fio*oco*.95+vec3(1.,.46,.085)*pow(k,6.)*oco*fio*.95;
  float b=smoothstep(1.,.82,abs(q.x))*smoothstep(1.,.80,y)*smoothstep(0.,.05,y); sai=vec4(c*b*lado,1.);
}`;
const VELA_F = COMUM + RUIDO + /* glsl */`
uniform float uT; uniform vec4 uV[2]; in vec2 q; flat in float sd; out vec4 sai;
void main(){
  vec4 v=uV[int(sd+.5)]; if(v.w<.01) discard; float y=(q.y-.07)/(.80*v.z); float x=q.x*1.02;   // v: x=tombo, y=treme, z=altura, w=forca
  float h=s01(y); x-=v.x*h*h*.9+v.y*.10*sin(h*6.-uT*9.+sd*3.)*h*h; 
  float w=.40*pow(h,.55)*pow(1.-h,.72)*1.62; w=max(w,1e-4); float d=abs(x)/w; float dentro=(1.-smoothstep(.62,1.06,d))*step(0.,y)*step(y,1.);
  float nuc=1.-smoothstep(.0,.78,d);
  vec3 c=vec3(1.,.36,.055)*dentro*3.2+vec3(1.,.70,.28)*nuc*dentro*smoothstep(.10,.42,h)*13.+vec3(1.,.86,.55)*pow(nuc,2.)*smoothstep(.22,.45,h)*smoothstep(1.,.60,h)*9.;
  c*=mix(.30,1.,smoothstep(.05,.34,h+d*.12));                                                       // miolo escuro em volta do pavio
  c+=vec3(.05,.16,1.)*dentro*smoothstep(.26,.02,h)*(.35+.9*smoothstep(.35,.95,d))*1.3;                // azul no pé
  float r=length(vec2(q.x*.5,(q.y-.45)*1.2)); c+=vec3(1.,.48,.14)*exp(-r*r*16.)*.30*smoothstep(1.,.5,abs(q.x))*smoothstep(.0,.15,q.y)*smoothstep(1.,.8,q.y);
  sai=vec4(c*v.w,1.);
}`;
export const FAISCA_V = COMUM + /* glsl */`
uniform mat4 viewMatrix,projectionMatrix; uniform float uT,uEsc; in vec4 s; out float br; out float ve;
void main(){ float per=1.5+s.x*2.6; float k=uT/per+s.y*9.; float n=floor(k),f=fract(k); float a=h11(n*1.7+s.z*91.),b=h11(n*3.1+s.w*57.),c=h11(n*5.3+s.x*33.);
  vec3 P=vec3((a-.5)*.52,.20+f*(.55+.75*b),-3.88+(c-.5)*.20); P.x+=sin(f*7.+a*20.)*.05*f+sin(f*17.+b*20.)*.018; P.z+=sin(f*9.+c*20.)*.04*f+f*f*(b-.6)*.22;
  br=smoothstep(0.,.06,f)*pow(1.-f,1.4)*(.55+.45*sin(uT*31.*(.6+a)+b*40.))*step(.30,h11(n*7.7+s.w*13.)); ve=a; vec4 q=viewMatrix*vec4(P,1.); gl_Position=projectionMatrix*q; gl_PointSize=max(1.4,uEsc*(.0035+.0045*c)/-q.z); }`;
export const FAISCA_F = COMUM + `in float br; in float ve; out vec4 sai; void main(){ float d=length(gl_PointCoord-.5)*2.; float k=smoothstep(1.,.1,d); sai=vec4(mix(vec3(1.,.22,.03),vec3(1.,.62,.22),br)*k*br*16.,1.); }`;
// poeira: só aparece onde a luz pega
const POEIRA_V = COMUM + /* glsl */`
uniform mat4 viewMatrix,projectionMatrix; uniform float uT,uEsc; uniform vec3 uVp[2]; uniform vec3 uCam; in vec4 s; out vec3 co;
void main(){ vec3 P=vec3(-1.5+2.1*s.x,.80+.95*fract(s.y+uT*.0035*(s.w-.35)),-2.0+3.0*s.z); P+=vec3(sin(uT*.21+s.w*40.),sin(uT*.17+s.x*50.)*.6,cos(uT*.19+s.y*60.))*.075;
  vec3 l=vec3(0.); for(int i=0;i<2;i++){ vec3 d=uVp[i]-P; float r=dot(d,d); l+=vec3(1.,.57,.225)*.020/(r+.006); } vec3 d=vec3(0.,.55,-3.8)-P; l+=vec3(1.,.43,.145)*.42/dot(d,d); d=vec3(-2.97,1.8,.85)-P; l+=vec3(.36,.52,1.)*.05/dot(d,d);
  vec4 q=viewMatrix*vec4(P,1.); float z=-q.z; float tam=uEsc*(.0009+.0014*s.w*s.w)/z; float g=max(tam,1.5); co=l*(.30+.70*sin(uT*.6*(.4+s.x)+s.z*50.)*sin(uT*.6*(.4+s.x)+s.z*50.))*min(1.,tam*tam/(g*g)*2.2)*smoothstep(.12,.45,z)*.55; gl_PointSize=min(g,9.); gl_Position=projectionMatrix*q; }`;
export const POEIRA_F = COMUM + `in vec3 co; out vec4 sai; void main(){ float d=length(gl_PointCoord-.5)*2.; sai=vec4(co*smoothstep(1.,.0,d),1.); }`;
// pelo solto: larga do pescoço ou do braço, desce rodando e some na mesa
const SOLTO_V = COMUM + /* glsl */`
uniform mat4 viewMatrix,projectionMatrix; uniform float uT,uPx; uniform vec3 uCam; uniform vec3 uVp[2]; in vec2 k; in vec4 s; out vec4 co;
void main(){ float per=11.+s.x*9.,c=uT/per+s.y; float n=floor(c),f=fract(c); float a=h11(n*2.3+s.z*71.),b=h11(n*4.1+s.w*43.),e=h11(n*6.7+s.x*29.);
  vec3 O=vec3(-.70+.22*a,1.16+.10*b,-1.02+.52*e); float cai=f*f*(.35)+f*.65; vec3 P=O+vec3(.14*a+.05,-.40-.10*b,0.)*cai; P.y=max(P.y,.764); float ar=smoothstep(.764,.80,P.y); P+=vec3(sin(f*9.+a*20.),0.,cos(f*7.+b*20.))*.045*ar*f;
  float w1=uT*(.5+.5*a)*ar+a*30.+c*2.,w2=uT*(.35+.4*b)*ar+b*30.; vec3 T=normalize(vec3(cos(w1),sin(w2)*.75*ar,sin(w1))),B=normalize(cross(T,vec3(.1,1.,.2))),N=cross(B,T); float L=.014+.020*s.w; float x=k.x-.5; float cu=(.6+1.2*s.x);
  vec3 q=P+T*x*L+N*(.25-x*x)*L*cu*.55+B*sin(x*5.)*L*.10; vec3 dq=T+N*(-2.*x)*cu*.55; vec3 V=uCam-q; float d=length(V); vec3 S=normalize(cross(dq,V)); float w=.00006*(1.-pow(abs(x)*2.,3.)*.8),m=uPx*d*.9; float wf=max(w,m); q+=S*k.y*wf*.5;
  vec3 l=vec3(.010,.011,.016); for(int i=0;i<2;i++){ vec3 g=uVp[i]-q; l+=vec3(1.,.57,.225)*.16/(dot(g,g)+.01); } vec3 g=vec3(0.,.55,-3.8)-q; l+=vec3(1.,.43,.145)*2.6/dot(g,g);
  co=vec4(l*mix(vec3(.10,.085,.07),vec3(.62,.56,.46),s.z),min(1.,w/wf*1.6)*smoothstep(0.,.05,f)*smoothstep(1.,.9,f)); gl_Position=projectionMatrix*viewMatrix*vec4(q,1.); }`;
const SOLTO_F = COMUM + `in vec4 co; out vec4 sai; void main(){ sai=co; }`;

/** ruído liso de uma dimensão, -1..1 */
export const h1 = n => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
export const ru = (x, s = 0) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return (h1(i + s * 57.3) * (1 - u) + h1(i + 1 + s * 57.3) * u) * 2 - 1; };

export function criaFogo(luz, S, q) {
  const grupo = new THREE.Group(), uT = S.un.uT, uF = { value: new THREE.Vector2(.5, .5) }, uV = { value: [new THREE.Vector4(0, 0, 1, 1), new THREE.Vector4(0, 0, 1, 1)] }, uEsc = { value: 700 }, uPx = { value: .001 };
  const soma = { blending: THREE.AdditiveBlending, transparent: true, depthWrite: false };
  const mat = (v, f, u, ex) => new THREE.RawShaderMaterial({ glslVersion: G, vertexShader: v, fragmentShader: f, uniforms: { uCam: luz.uCam, uT, ...u }, side: THREE.DoubleSide, ...ex });
  const poe = (g, m, o) => { const x = new THREE.Mesh(g, m); x.frustumCulled = false; x.renderOrder = o; grupo.add(x); return x; };
  const cartazes = l => { const c = [], p = [], t = [], X = []; l.forEach(([pe, tam], i) => { for (const [a, b] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { c.push(a, b); p.push(...pe); t.push(...tam); } X.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3); }); const g = new THREE.BufferGeometry(), f = (a, n) => new THREE.BufferAttribute(new Float32Array(a), n); g.setAttribute('canto', f(c, 2)); g.setAttribute('pe', f(p, 3)); g.setAttribute('tam', f(t, 3)); g.setIndex(X); return g; };
  const labareda = poe(cartazes([[[.06, .10, -4.02], [1.12, .94, .13]], [[.02, .11, -3.93], [1.02, .82, .47]], [[.09, .10, -3.84], [.90, .62, .81]], [[.03, .09, -3.77], [.72, .38, .29]]]), mat(CARTAZ_V, LABAREDA_F, { uF }, soma), 5);
  const vp = [S.cab.velas[1], S.cab.velas[7]].map(a => new THREE.Vector3(...a));
  const vela = poe(cartazes(vp.map((p, i) => [[p.x, p.y - .0215, p.z], [.034, .062, i]])), mat(CARTAZ_V, VELA_F, { uV }, soma), 6);
  const sorte = (n, sem) => { const a = new Float32Array(n * 4); for (let i = 0; i < a.length; i++) a[i] = h1(i * 1.37 + sem); return a; };
  const pontos = (n, v, f, u, sem) => { const g = new THREE.BufferGeometry(); g.setAttribute('s', new THREE.BufferAttribute(sorte(n, sem), 4)); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); const p = new THREE.Points(g, mat(v, f, u, soma)); p.frustumCulled = false; p.renderOrder = 7; grupo.add(p); return p; };
  const faisca = pontos(54, FAISCA_V, FAISCA_F, { uEsc }, 3.1), poeira = pontos(q.poeira ?? 220, POEIRA_V, POEIRA_F, { uEsc, uVp: S.un.uVp }, 8.7);
  // pelos soltos
  { const n = 16, K = 7, k = [], s = [], X = [], r = sorte(n, 5.5); for (let i = 0; i < n; i++) for (let j = 0; j < K; j++) { for (const l of [-1, 1]) { k.push(j / (K - 1), l); s.push(r[i * 4], r[i * 4 + 1], r[i * 4 + 2], r[i * 4 + 3]); } if (j) { const a = (i * K + j) * 2; X.push(a - 2, a - 1, a, a - 1, a + 1, a); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('k', new THREE.BufferAttribute(new Float32Array(k), 2)); g.setAttribute('s', new THREE.BufferAttribute(new Float32Array(s), 4)); g.setIndex(X); poe(g, mat(SOLTO_V, SOLTO_F, { uPx, uVp: S.un.uVp }, { transparent: true, depthWrite: false }), 4); }

  const base = { lp: luz.uLp.value.map(v => v.clone()), lc: luz.uLc.value.map(v => v.clone()) };
  const est = { raio: 0, prox: 9, serie: [] };
  /** anda um passo: treme cada chama e, de vez em quando, um relâmpago. devolve true quando cai um raio */
  function anda(t, dt, opc = {}) {
    uT.value = t;
    // lareira: respira devagar, estala rápido, e os dois lados brigam entre si
    const g = 1 + .11 * ru(t * .9, 1) + .09 * ru(t * 2.7, 2) + .06 * ru(t * 7.3, 3), l = .17 * ru(t * 1.6, 4) + .12 * ru(t * 4.1, 5) + .05 * ru(t * 9.7, 6);
    const fa = .5 * g * (1 + l), fb = .5 * g * (1 - l); uF.value.set(fa, fb);
    const chama = (i, s) => { const so = Math.max(0, ru(t * .23, s + 9) - .45) * 1.6; const b = 1 + .035 * ru(t * 2.1, s) + .03 * ru(t * 6.3, s + 1) + so * .28 * ru(t * 8.5, s + 2), h = .17 * ru(t * .8, s + 3) + .09 * ru(t * 3.3, s + 4) + so * .7 * ru(t * 6.1, s + 5); uV.value[i].set(h * .9, .25 + so * 1.6, .94 + .07 * ru(t * 1.7, s + 6) + .05 * ru(t * 5.2, s + 7) - so * .10, b); return [.5 * b * (1 + h * 1.3), .5 * b * (1 - h * 1.3)]; };
    const a = chama(0, 20), b = chama(1, 40); // a vela de quem senta acende na hora
    const ac = opc.acesa ?? 1; if (ac < 1) { const k = ac * ac * (3 - 2 * ac); a[0] *= k; a[1] *= k; uV.value[0].w *= k; uV.value[0].z *= .35 + .65 * k; }
    // relâmpago
    let caiu = false; if (opc.raio !== false) { est.prox -= dt; if (est.prox < 0) { est.prox = 16 + 26 * Math.random(); const f = .7 + .6 * Math.random(); est.serie = [[t, f], [t + .11 + .07 * Math.random(), f * .55], [t + .30 + .12 * Math.random(), f * .9]]; caiu = true; } }
    let r = 0; for (const [t0, f] of est.serie) { const d = t - t0; if (d >= 0) r += f * Math.exp(-d * 13) * (1 - Math.exp(-d * 90)); } if (opc.raio > 0) r = opc.raio; est.raio = r;
    S.forca(fa, fb, .92 + .08 * ru(t * .3, 60) + r * 9, a[0], a[1], b[0], b[1]); S.mj.uniforms.uRaio.value = r * 1.3;
    const P = luz.uLp.value, C = luz.uLc.value; P[0].copy(base.lp[0]).x += (fb - fa) * .30; C[0].copy(base.lc[0]).multiplyScalar(fa + fb); P[1].copy(base.lp[1]); P[1].z -= (a[1] - a[0]) * .018; P[1].x += (a[1] - a[0]) * .014; C[1].copy(base.lc[1]).multiplyScalar(a[0] + a[1]); C[2].copy(base.lc[2]).multiplyScalar(.95 + r * 9); C[3].copy(base.lc[3]).multiplyScalar(b[0] + b[1]);
    return caiu;
  }
  return { grupo, anda, est, uEsc, uPx, labareda, vela, faisca, poeira };
}
