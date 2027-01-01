// O lobo: corpo e roupa, pelo fio a fio, olhos. Tudo no esqueleto que os outros bichos vão usar.
import * as THREE from 'three';
import { COMUM, LUZES, OSSOS } from './glsl.js';
import { malha, imagem, camadas } from './carrega.js';
const G = THREE.GLSL3;

// ---------------- material de pele, pano, couro, metal, unha e nariz
const SOLIDO_V = COMUM + OSSOS + /* glsl */`
uniform vec3 uMin,uExt; uniform vec2 uUmin,uUext; uniform float uBoca;
in vec4 pos; in vec4 nor; in vec2 uv; in vec4 cor; in vec4 vis; in vec4 osso; in vec4 dob;
uniform mat4 viewMatrix, projectionMatrix;
out vec3 vP; out vec3 vN; out vec3 vB; out vec2 vU; out vec4 vC; out vec4 vV; flat out float vCam;
void main(){
  vec3 p=uMin+pos.xyz*uExt; vec3 o=vec3(osso.xy*255.,osso.z);
  vP=(uMundo*vec4(peleP(p,o),1.)).xyz; vN=mat3(uMundo)*peleV(nor.xyz,o); vB=mat3(uMundo)*peleV(dob.xyz,o);
  vU=uUmin+uv*uUext; vC=cor; vV=vis*mix(1.,uBoca,osso.w); vCam=floor(nor.w*127.+.5); // osso.w marca o que fica dentro da boca: so pega luz quando ela abre
  gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);
}`;
const SOLIDO_F = COMUM + LUZES + /* glsl */`
uniform sampler2DArray uCor; uniform sampler2DArray uNr;
in vec3 vP; in vec3 vN; in vec3 vB; in vec2 vU; in vec4 vC; in vec4 vV; flat in float vCam; out vec4 sai;
void main(){
  vec3 N=normalize(vN), V=normalize(uCam-vP); 
  vec3 t=texture(uCor,vec3(vU,vCam)).rgb; t=t*t*(t*.305+.695)*4.; vec3 alb=vC.rgb*vC.rgb*t;
  vec3 nr=texture(uNr,vec3(vU,vCam)).xyz; 
  // base tangente pelas derivadas
  vec3 dx=dFdx(vP),dy=dFdy(vP); vec2 ux=dFdx(vU),uy=dFdy(vU); vec3 c1=cross(dy,N),c2=cross(N,dx); vec3 T=c1*ux.x+c2*uy.x,B=c1*ux.y+c2*uy.y; float q=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-12));
  vec2 n2=nr.xy*2.-1.; float sg=gl_FrontFacing?1.:-1.; 
  vec3 Ng=N; N=normalize(T*q*n2.x*1.15+B*q*n2.y*1.15+N*max(.25,sqrt(s01(1.-dot(n2,n2)))));
  bool metal=vC.a>.7; float molh=metal?0.:vC.a*2.; float rug=clamp(mix(nr.z,.16,molh*.85),.06,1.);
  bool pano=vCam<2.5||vCam==5.||vCam==6.; bool nariz=vCam==9.; bool pele=vCam==10.;
  float ao=vV.x; ao=ao*ao*.45+ao*.55;
  vec3 f0=metal?alb:vec3(nariz?.05:.04); float nv=max(dot(N,V),.02); float a=rug*rug;
  vec3 dif=vec3(0.),esp=vec3(0.);
  for(int i=0;i<4;i++){
    vec3 d=uLp[i]-vP; float r2=dot(d,d); vec3 L=d*inversesqrt(r2); float s=i==0?vV.y:i==1?vV.z:i==2?vV.w:vV.x*vV.x*(.35+.65*vV.z); vec3 E=uLc[i]/r2*s;
    float nl=dot(N,L); float w=pano?.22:pele?.18:0.; float df=s01((nl+w)/(1.+w)); df*=mix(1.,smoothstep(-.25,.25,dot(Ng,L)),.8);
    dif+=E*df; 
    if(nl>0.){ vec3 H=normalize(L+V); float nh=s01(dot(N,H)),vh=s01(dot(V,H)); float aa=i==0?min(1.,a+.10):i==2?min(1.,a+.12):a;
      esp+=E*nl*D_ggx(nh,aa)*V_sm(nl,nv,aa)*F_sch(f0,vh)*(a*a)/(aa*aa+1e-5)*(aa*aa/(a*a+1e-5)); 
      if(pano) esp+=E*nl*.10*pow(1.-nh*nh,2.)*alb*4.; }
    if(pano) dif+=E*s01(-nl*.5+.1)*.10;
  }
  vec3 am=ambiente(normalize(mix(N,vB,.45)))*ao; vec3 R=reflect(-V,N); float oe=s01(pow(nv+ao,2.*rug+.5)-1.+ao);
  vec3 F=f0+(max(vec3(1.-rug),f0)-f0)*pow(1.-nv,5.); vec3 env=espelho(R,rug)*F*oe*(metal?1.:mix(1.,.55,rug));
  vec3 c=(metal?vec3(0.):alb*(dif+am))+esp+env; if(pano) c+=alb*am*pow(1.-nv,3.)*.8;
  sai=vec4(c,1.);
}`;

// ---------------- pelo: cada fio é uma fita fina que vira pra câmera
const PELO_V = COMUM + OSSOS + /* glsl */`
uniform vec3 uMin,uExt,uCam,uInercia; uniform float uPx,uGrosso,uMinPx,uT; uniform mat4 viewMatrix, projectionMatrix;
in vec4 pos; in vec4 tang; in vec4 cor; in vec4 nor; in vec4 inf; in vec4 vis;
out vec3 vP; out vec3 vT; out vec3 vN; out vec4 vC; out vec4 vV; out vec3 vI;
void main(){
  vec3 p=uMin+pos.xyz*uExt; vec3 o=vec3(inf.yz*255.,inf.w); float t=cor.a;
  vec3 P=(uMundo*vec4(peleP(p,o),1.)).xyz; vec3 T=normalize(mat3(uMundo)*peleV(tang.xyz,o)); vN=normalize(mat3(uMundo)*peleV(nor.xyz,o));
  float mole=t*t*pos.w; P+=uInercia*mole*.9; P+=vec3(sin(uT*1.7+p.y*.35+p.x*.2),sin(uT*1.3+p.z*.3)*.5,cos(uT*1.5+p.y*.3))*mole*.0011;
  vec3 V=uCam-P; float d=length(V); V/=d; vec3 S=cross(T,V); float sl=length(S); S/=max(sl,1e-3);
  float w=inf.x*.0015*uGrosso*pow(1.-t,.55)*1.0; float mn=uPx*d*uMinPx; float wf=max(w,mn*(1.-t*t*.6)); 
  P+=S*tang.w*wf*.5; 
  vP=P; vT=T; vC=cor; vV=vis; vI=vec3(s01(w/wf),nor.w*.5+.5,smoothstep(.08,.55,sl));
  gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);
}`;
const PELO_F = COMUM + LUZES + /* glsl */`
in vec3 vP; in vec3 vT; in vec3 vN; in vec4 vC; in vec4 vV; in vec3 vI; out vec4 sai;
void main(){
  vec3 T=normalize(vT),V=normalize(uCam-vP),N=normalize(vN); float t=vC.a; vec3 alb=vC.rgb*vC.rgb; 
  float raiz=mix(.34,1.,smoothstep(.0,.75,t)); float ao=vV.x*raiz;
  vec3 T1=normalize(T-N*(.10+.10*vI.y)),T2=normalize(T+N*(.14+.10*vI.y)); float nv=dot(N,V); vec3 c=vec3(0.);
  for(int i=0;i<4;i++){
    vec3 d=uLp[i]-vP; float r2=dot(d,d); vec3 L=d*inversesqrt(r2); float s=i==0?vV.y:i==1?vV.z:i==2?vV.w:vV.x*vV.x*(.35+.65*vV.z); vec3 E=uLc[i]/r2*s;
    float nl=dot(N,L),tl=dot(T,L); float sn=sqrt(max(0.,1.-tl*tl)); float w=s01((nl+.42)/1.42); w=w*w*.35+w*.65;
    float oc=exp(-(1.-t)*.95/(.30+s01(nl)));           // luz que atravessa o pelo ate a raiz
    vec3 H=normalize(L+V); float h1=dot(T1,H),h2=dot(T2,H); float e1=pow(max(0.,1.-h1*h1),60.),e2=pow(max(0.,1.-h2*h2),16.); float lim=smoothstep(-.15,.35,nl);
    c+=E*(alb*w*mix(.72,1.05,sn)*mix(oc,1.,.25)*1.15 + (e1*.085+alb*e2*.34)*lim*oc*sn*vI.z);
    // contraluz: o fio acende na beirada
    float ct=pow(s01(dot(-L,V)*.5+.5),5.)*pow(1.-abs(nv),1.5)*t; c+=E*alb*ct*.95;
  }
  c+=alb*ambiente(normalize(N+T*.25))*ao*1.10;
  sai=vec4(c,mix(.45,1.,vI.x));
}`;

// ---------------- olho: córnea molhada, íris funda com refração, pálpebra que pisca
const OLHO_V = COMUM + OSSOS + /* glsl */`
uniform vec3 uOlho; uniform mat3 uBase; uniform vec3 uMira; uniform float uRaio; uniform mat4 viewMatrix, projectionMatrix;
in vec3 position; out vec3 vP; out vec3 vL; out vec3 vG; out float vBoj;
void main(){ vec3 d=normalize(position); float c=dot(d,uMira); float b=smoothstep(.76,1.,c); vBoj=b; vec3 q=d*uRaio*(1.+.055*b*(1.-.35*b)); vL=d; vG=d;
  vec3 p=uOlho+uBase*q; vP=(uMundo*vec4(ossoP(p,3.),1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`;
const OLHO_F = COMUM + LUZES + OSSOS + /* glsl */`
uniform sampler2D uIris; uniform mat3 uBase; uniform vec3 uMira; uniform float uPisca,uPupila; uniform vec3 uVis; in vec3 vP; in vec3 vL; in vec3 vG; in float vBoj; out vec4 sai;
float _h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float ruido(vec2 p){ vec2 i=floor(p),f=p-i; f=f*f*(3.-2.*f); return mix(mix(_h(i),_h(i+vec2(1.,0.)),f.x),mix(_h(i+vec2(0.,1.)),_h(i+vec2(1.,1.)),f.x),f.y); }
void main(){
  vec3 d=normalize(vL); mat3 M=mat3(uMundo)*mat3(uOsso[9].x,uOsso[10].x,uOsso[11].x,uOsso[9].y,uOsso[10].y,uOsso[11].y,uOsso[9].z,uOsso[10].z,uOsso[11].z)*uBase; M[0]=normalize(M[0]);M[1]=normalize(M[1]);M[2]=normalize(M[2]);
  vec3 Vw=normalize(uCam-vP),V=Vw*M; // V no referencial do olho
  // base do olhar
  vec3 z=uMira,x=normalize(cross(vec3(0.,1.,0.),z)),y=cross(z,x); vec3 g=vec3(dot(d,x),dot(d,y),dot(d,z)),vg=vec3(dot(V,x),dot(V,y),dot(V,z));
  // fenda da palpebra, a mesma conta da escultura
  float hx=clamp(d.x/1.073,-1.25,1.25); float yu=.515*(1.-pow(abs(hx),2.3))*(1.-.16*hx),yl=-.412*(1.-hx*hx)*(1.+.24*hx); float borda=min(yu-d.y,d.y-yl);
  float yb=mix(yu+.14,yl-.02,uPisca);
  vec3 nl0=vec3(g.xy*mix(1.,1.30,vBoj),g.z); vec3 n=normalize(nl0); 
  float r=length(g.xy); vec3 col; float ri=.66; 
  // refracao ate o plano da iris
  vec3 rf=refract(-vg,n,.75); float h=(g.z*1.03-.735)/max(.12,-rf.z); vec2 q=(g.xy+rf.xy*h)/ri; float rr=length(q);
  vec4 ir=texture(uIris,q*.5*.97+.5); vec3 iris=pow(ir.rgb,vec3(2.9))*1.05; float pu=uPupila+(ir.a-.5)*.035; iris*=smoothstep(pu-.015,pu+.045,rr); iris*=mix(.30,1.,smoothstep(pu,pu+.16,rr)); float lim=smoothstep(.80,1.0,rr); iris*=1.-lim*.94;
  vec3 escl=mix(vec3(.105,.062,.045),vec3(.030,.016,.013),smoothstep(.66,.95,r)); float na=smoothstep(.98,1.04,rr); 
  float ao=smoothstep(-.02,.26,borda)*.80+.20; ao*=mix(.34,1.,smoothstep(.02,.46,min(yu,yb+.10)-d.y)); // a palpebra faz sombra no olho, e a sombra desce com ela
  vec3 N=normalize(M*(x*n.x+y*n.y+z*n.z)); vec3 dif=vec3(0.),esp=vec3(0.),cau=vec3(0.); float nv=max(dot(N,Vw),.03);
  for(int i=0;i<4;i++){ vec3 D=uLp[i]-vP; float r2=dot(D,D); vec3 L=D*inversesqrt(r2); vec3 E=uLc[i]/r2*(i<3?uVis[i]:.8); float nl=dot(N,L); vec3 lg=L*M; lg=vec3(dot(lg,x),dot(lg,y),dot(lg,z));
    dif+=E*s01(nl*.85+.15); cau+=E*s01(lg.z+.25)*(.55+1.9*pow(s01(dot(normalize(q+1e-4),-normalize(lg.xy+1e-4))),3.)*smoothstep(pu,.95,rr));
    vec3 H=normalize(L+Vw); float nh=s01(dot(N,H)); float a=(i==1||i==3)?.018:.05; esp+=E*D_ggx(nh,a)*.25*(.03+.97*pow(1.-s01(dot(Vw,H)),5.))*smoothstep(0.,.05,nl)*((i==1||i==3)?.05:.35); }
  vec3 am=ambiente(N); col=mix(iris*(cau*.62+am*1.1),escl*(dif+am),na)*ao;
  // menisco de lagrima junto da palpebra de baixo
  float me=exp(-pow((d.y-yl-.035)/.028,2.)); vec3 Nm=normalize(N+M*vec3(0.,1.1,0.)*(.5-smoothstep(0.,.07,d.y-yl))*me*1.6);
  float fr=.025+.975*pow(1.-nv,5.); col+=espelho(reflect(-Vw,N),.04)*fr*1.35*mix(.45,1.,ao)+espelho(reflect(-Vw,Nm),.10)*me*.16; col+=esp*mix(.6,1.,ao);
  // palpebra: pelo curto sobre a bola do olho, beirada escura e molhada, e dobra funda la em cima
  float fe=smoothstep(yb-.010,yb+.014,d.y); if(uPisca>.01&&fe>0.){
    float h=d.y-yb; vec2 k=vec2(d.x*(1.+h*.55)+h*.10,h); float f=ruido(k*vec2(58.,6.5))*.55+ruido(k*vec2(117.,11.)+7.3)*.45; float f2=ruido(k*vec2(40.,5.)+21.);
    vec3 tom=mix(vec3(.012,.009,.008),vec3(.090,.071,.052),smoothstep(.06,.24,h)); tom=mix(tom,vec3(.070,.060,.050),smoothstep(.42,.95,h)); tom=mix(tom,vec3(.16,.135,.10),smoothstep(.62,.92,f2)*smoothstep(.10,.25,h)*.55); tom*=.42+1.15*f*f;
    vec3 Nl=normalize(M*normalize(d+vec3((f-.5)*.55,-1.25*exp(-pow(h/.055,2.))+.10,0.))); float so=mix(.30,1.,smoothstep(-.02,.24,yu+.10-d.y))*mix(.55,1.,smoothstep(1.02,.62,abs(d.x))); vec3 lu=vec3(0.),br=vec3(0.);
    for(int i=0;i<4;i++){ vec3 D=uLp[i]-vP; float r2=dot(D,D); vec3 L=D*inversesqrt(r2); vec3 E=uLc[i]/r2*(i<3?uVis[i]:.8); float nl=dot(Nl,L); lu+=E*s01((nl+.30)/1.30); vec3 H=normalize(L+Vw); br+=E*s01(nl)*(pow(s01(dot(Nl,H)),22.)*.05*f+pow(s01(dot(Nl,H)),70.)*.35*exp(-pow((h-.02)/.030,2.))); }
    vec3 pe=(tom*(lu*.92+am*1.05)+br)*so; col=mix(col*mix(1.,.55,fe),pe,fe); }
  sai=vec4(col,1.);
}`;

// ---------------- pálpebra de cima: pelo curto e cílio de verdade, que descem junto quando ele pisca
const PALP_V = COMUM + OSSOS + /* glsl */`
uniform vec3 uOlho,uCam; uniform mat3 uBase; uniform float uRaio,uPisca,uPx,uLado; uniform mat4 viewMatrix, projectionMatrix;
in vec4 fio; in vec3 tl; // fio: lugar na largura do olho, distancia da beirada, comprimento, acaso. tl: ponto do fio, lado, 1 = cilio
out vec3 vP; out vec3 vT; out vec3 vN; out vec4 vC; out vec4 vV; out vec3 vI;
float beira(float x){ float h=clamp(x/1.073,-1.25,1.25); return mix(.515*(1.-pow(abs(h),2.3))*(1.-.16*h)+.14,-.412*(1.-h*h)*(1.+.24*h)-.02,uPisca); }
vec3 naBola(float x,float a,float r){ x=clamp(x,-.985,.985); float q=sqrt(1.-x*x); return vec3(x,q*sin(a),q*cos(a))*r; }
vec3 curva(float t){ float x=fio.x,q=sqrt(max(.03,1.-x*x)),a=asin(clamp(beira(x)/q,-.97,.97)),c=fio.z,w=(fio.w-.5);
  if(tl.z>.5){ float d=c*t; return naBola(x+d*(x*.55+w*.35),a-d*.42+d*d*1.1,1.02+d*.95-d*d*.28); }   // cilio: sai pra frente, desce e vira pra cima
  float d=c*t,b=a+fio.y,to=smoothstep(.34,.66,b); return naBola(x+d*(x*.65+w*.5+.12),b+d*(.95+w*.3),1.008+d*.34*(1.-.35*t)+to*.40*t*(1.-.30*t)); } // perto da dobra o fio sai por cima da beirada escura
void main(){
  float t=tl.x; vec3 p0=curva(t),p1=curva(t+.06); bool cil=tl.z>.5; vec3 n0=normalize(curva(0.));
  vec3 P=(uMundo*vec4(ossoP(uOlho+uBase*p0*uRaio,3.),1.)).xyz,P1=(uMundo*vec4(ossoP(uOlho+uBase*p1*uRaio,3.),1.)).xyz; mat3 M=mat3(uMundo)*mat3(uOsso[9].x,uOsso[10].x,uOsso[11].x,uOsso[9].y,uOsso[10].y,uOsso[11].y,uOsso[9].z,uOsso[10].z,uOsso[11].z)*uBase;
  vec3 T=normalize(P1-P); vN=normalize(M*n0); vec3 V=uCam-P; float d=length(V); V/=d; vec3 S=cross(T,V); float sl=length(S); S/=max(sl,1e-3);
  float w=(cil?.00085:.00052+.00024*fio.w)*pow(1.-t,.6),mn=uPx*d,wf=max(w,mn*(1.-t*t*.6)); P+=S*tl.y*wf*.5;
  float al=asin(clamp(beira(fio.x)/sqrt(max(.03,1.-fio.x*fio.x)),-.97,.97))+fio.y; vec3 c=mix(vec3(.085,.076,.072),vec3(.345,.315,.285),smoothstep(.045,.20,fio.y)); c=mix(c,vec3(.37,.35,.33),smoothstep(.15,.60,al)); c=mix(c,vec3(.56,.51,.44),step(.80,fio.w)*smoothstep(.12,.30,fio.y)*.6); c*=.78+.40*fract(fio.w*7.3); c*=mix(1.,.62,t*step(.35,fract(fio.w*13.7))); if(cil) c=vec3(.075,.066,.062);
  float so=cil?.9:mix(1.,.50,smoothstep(.16,.52,al)*(1.-.75*t))*mix(1.,.52,smoothstep(.55,1.0,abs(fio.x)));
  vP=P; vT=T; vC=vec4(c*mix(1.,1.18,t),cil?.9:mix(.35,1.,t)); vV=vec4(so*.62,so*.74,so*.74,so*.70); vI=vec3(s01(w/wf),fio.w,smoothstep(.08,.55,sl));
  gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);
}`;
/** fios da pálpebra, iguais pros dois olhos: [lugar, distância da beirada, comprimento, acaso] */
function fiosPalpebra() {
  let a = 7; const r = () => (a = (a * 16807) % 2147483647) / 2147483647, F = [], T = [], X = []; let v = 0;
  const poe = (x, d, c, w, cil) => { const k = 3; for (let j = 0; j <= k; j++) for (let l = j === k ? 0 : -1; l <= 1; l += 2) { F.push(x, d, c, w); T.push(j / k, l, cil); } for (let j = 0; j < k - 1; j++) { const q = v + j * 2; X.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); } X.push(v + k * 2 - 2, v + k * 2 - 1, v + k * 2); v += k * 2 + 1; };
  for (let i = 0; i < 1900; i++) { const d = .012 + Math.pow(r(), 1.15) * 1.02, x = (r() * 2 - 1) * .985; poe(x, d, .12 + .16 * r() + .10 * Math.min(1, d * 1.6), r(), 0); }
  for (let i = 0; i < 64; i++) { const x = -.80 + 1.74 * ((i + r() * .8) / 64); poe(x, 0, (.34 + .28 * r()) * (.66 + .48 * Math.max(0, x)), r(), 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('fio', attr(new Float32Array(F), 4)); g.setAttribute('tl', attr(new Float32Array(T), 3)); g.setIndex(attr(new Uint16Array(X), 1)); return g;
}

const attr = (a, n, norm) => { const b = new THREE.BufferAttribute(a, n, norm); b.onUpload(function () { this.array = null; }); return b; };

/** abre cada fio em triângulos: 2, 3 ou 5 gomos conforme o comprimento */
function abreFios(cab, levas) {
  const { min, max, passo, comp } = cab.fios; let n = 0, nv = 0, ni = 0; const seg = [];
  for (const L of levas) { const s = new Uint8Array(L.cab.n); for (let i = 0; i < L.cab.n; i++) { const c = L.nor[i * 4 + 3] / 127 * comp, z = L.passo[i * 16 + 15]; const k = z >= 3 ? 4 : c < .62 ? 1 : c < 1.9 ? 2 : c < 4.2 ? 3 : 4; s[i] = k; nv += k * 2 + 1; ni += (k * 2 - 1) * 3; } seg.push(s); n += L.cab.n; }
  const lo = min.map(v => v - 10), ex = max.map((v, i) => v + 10 - lo[i]);
  const P = new Uint16Array(nv * 4), T = new Int8Array(nv * 4), C = new Uint8Array(nv * 4), N = new Int8Array(nv * 4), I = new Uint8Array(nv * 4), V = new Uint8Array(nv * 4), X = new Uint32Array(ni), fim = [];
  let v = 0, x = 0; const q = new Float32Array(18), e = [0, 1, 2].map(i => (max[i] - min[i]) / 65535);
  levas.forEach((L, li) => {
    for (let i = 0; i < L.cab.n; i++) {
      const r = i * 4, d = i * 16, c = i * 8, k = seg[li][i], le = L.nor[r + 3] / 127 * comp, rnd = (i * 7919 + li * 131) % 255 - 127;
      for (let a = 0; a < 3; a++) { q[a] = min[a] + L.raiz[r + a] * e[a]; for (let j = 1; j < 6; j++) q[j * 3 + a] = q[j * 3 - 3 + a] + L.passo[d + (j - 1) * 3 + a] * passo; }
      const v0 = v, kk = L.cor[c + 3] / 255;
      for (let j = 0; j <= k; j++) {
        const t = j / k, f = t * 5, a = Math.min(4, f | 0), u = f - a; let px = q[a * 3] + (q[a * 3 + 3] - q[a * 3]) * u, py = q[a * 3 + 1] + (q[a * 3 + 4] - q[a * 3 + 1]) * u, pz = q[a * 3 + 2] + (q[a * 3 + 5] - q[a * 3 + 2]) * u;
        const a0 = Math.max(0, Math.round(f) - 1), a1 = Math.min(5, a0 + 2); let tx = q[a1 * 3] - q[a0 * 3], ty = q[a1 * 3 + 1] - q[a0 * 3 + 1], tz = q[a1 * 3 + 2] - q[a0 * 3 + 2]; const tl = 127 / (Math.hypot(tx, ty, tz) || 1);
        const s = Math.min(1, Math.max(0, (t - .30) / .62)), m = s * s * (3 - 2 * s) * kk;
        for (let lado = j === k ? 0 : -1; lado <= 1; lado += 2) {
          const o = v * 4; P[o] = (px - lo[0]) / ex[0] * 65535; P[o + 1] = (py - lo[1]) / ex[1] * 65535; P[o + 2] = (pz - lo[2]) / ex[2] * 65535; P[o + 3] = Math.min(1, le / 8) * 65535;
          T[o] = tx * tl; T[o + 1] = ty * tl; T[o + 2] = tz * tl; T[o + 3] = lado * 127;
          for (let b = 0; b < 3; b++) { C[o + b] = L.cor[c + b] * (1 - m) + L.cor[c + 4 + b] * m; N[o + b] = L.nor[r + b]; } C[o + 3] = t * 255; N[o + 3] = rnd;
          I[o] = L.cor[c + 7]; I[o + 1] = L.osso[r]; I[o + 2] = L.osso[r + 1]; I[o + 3] = L.osso[r + 2];
          for (let b = 0; b < 4; b++) V[o + b] = b ? L.vis[c + b] * (1 - t) + L.vis[c + 4 + b] * t : L.vis[c]; v++;
        }
      }
      for (let j = 0; j < k - 1; j++) { const a = v0 + j * 2; X[x++] = a; X[x++] = a + 1; X[x++] = a + 2; X[x++] = a + 1; X[x++] = a + 3; X[x++] = a + 2; }
      X[x++] = v0 + k * 2 - 2; X[x++] = v0 + k * 2 - 1; X[x++] = v0 + k * 2;
    }
    fim.push(x);
  });
  const g = new THREE.BufferGeometry(); g.setAttribute('pos', attr(P, 4, true)); g.setAttribute('tang', attr(T, 4, true)); g.setAttribute('cor', attr(C, 4, true)); g.setAttribute('nor', attr(N, 4, true)); g.setAttribute('inf', attr(I, 4, true)); g.setAttribute('vis', attr(V, 4, true)); g.setIndex(attr(X, 1));
  return { g, lo, ex, fim, n };
}

export async function criaLobo(luz, q) {
  const nl = q.levas;
  const [corpo, iris, cores, nrs, ...levas] = await Promise.all([malha('lobo.bin'), imagem('iris.webp'), camadas([...Array(11).keys()].map(i => `c${i}.webp`), q.tex, q.aniso), camadas([...Array(11).keys()].map(i => `n${i}.webp`), q.tex, q.aniso), ...[0, 1, 2, 3].slice(0, nl).map(i => malha(`lobo_pelo${i}.bin`))]);
  const cab = corpo.cab, s = cab, raiz = new THREE.Group(); raiz.matrixAutoUpdate = false;
  const ossos = { value: Array.from({ length: 54 }, (_, i) => new THREE.Vector4(i % 3 === 0 ? 1 : 0, i % 3 === 1 ? 1 : 0, i % 3 === 2 ? 1 : 0, 0)) }, mundo = { value: new THREE.Matrix4() };
  const base = { ...luz, uMundo: mundo, uOsso: ossos };
  // corpo
  const g = new THREE.BufferGeometry(); g.setAttribute('pos', attr(corpo.pos, 4, true)); g.setAttribute('nor', attr(corpo.nor, 4, true)); g.setAttribute('uv', attr(corpo.uv, 2, true)); g.setAttribute('cor', attr(corpo.cor, 4, true)); g.setAttribute('vis', attr(corpo.vis, 4, true)); g.setAttribute('osso', attr(corpo.osso, 4, true)); g.setAttribute('dob', attr(corpo.dob, 4, true)); g.setIndex(attr(corpo.idx, 1));
  const ext = s.max.map((v, i) => v - s.min[i]);
  const mc = new THREE.RawShaderMaterial({ glslVersion: G, vertexShader: SOLIDO_V, fragmentShader: SOLIDO_F, uniforms: { ...base, uMin: { value: s.min }, uExt: { value: ext }, uUmin: { value: s.umin }, uUext: { value: s.uext }, uCor: { value: cores }, uNr: { value: nrs }, uBoca: { value: .04 } }, side: THREE.DoubleSide });
  const mcorpo = new THREE.Mesh(g, mc); mcorpo.frustumCulled = false; raiz.add(mcorpo);
  // pelo
  const f = abreFios(cab, levas); const mp = new THREE.RawShaderMaterial({ glslVersion: G, vertexShader: PELO_V, fragmentShader: PELO_F, uniforms: { ...base, uMin: { value: f.lo }, uExt: { value: f.ex }, uInercia: { value: new THREE.Vector3() }, uPx: { value: .001 }, uGrosso: { value: 1 }, uMinPx: { value: q.minpx }, uT: { value: 0 } }, side: THREE.DoubleSide });
  mp.alphaToCoverage = q.msaa > 0; const mpelo = new THREE.Mesh(f.g, mp); mpelo.frustumCulled = false; raiz.add(mpelo); mpelo.renderOrder = 1;
  // olhos
  const ti = new THREE.Texture(iris); ti.flipY = false; ti.premultiplyAlpha = false; ti.minFilter = THREE.LinearMipmapLinearFilter; ti.anisotropy = q.aniso; ti.needsUpdate = true;
  const esf = new THREE.SphereGeometry(1, 64, 40), gp = fiosPalpebra(); const olhos = cab.olho.pos.map((p, i) => {
    const l = i ? -1 : 1, b = new THREE.Matrix3().fromArray(cab.olho.base[i]);
    const mt = new THREE.RawShaderMaterial({ glslVersion: G, vertexShader: OLHO_V, fragmentShader: OLHO_F, uniforms: { ...base, uOlho: { value: p }, uBase: { value: b }, uMira: { value: new THREE.Vector3(0, 0, 1) }, uRaio: { value: cab.olho.raio }, uIris: { value: ti }, uPisca: { value: 0 }, uPupila: { value: .37 }, uVis: { value: new THREE.Vector3(1, 1, 1) } }, side: THREE.DoubleSide });
    const me = new THREE.Mesh(esf, mt); me.frustumCulled = false; raiz.add(me);
    const mq = new THREE.RawShaderMaterial({ glslVersion: G, vertexShader: PALP_V, fragmentShader: PELO_F, uniforms: { ...base, uOlho: mt.uniforms.uOlho, uBase: mt.uniforms.uBase, uRaio: mt.uniforms.uRaio, uPisca: mt.uniforms.uPisca, uPx: mp.uniforms.uPx, uLado: { value: l } }, side: THREE.DoubleSide }); mq.alphaToCoverage = q.msaa > 0; const mf = new THREE.Mesh(gp, mq); mf.frustumCulled = false; mf.renderOrder = 1; raiz.add(mf);
    return { me, mt, l, b: b.clone() };
  });
  return { raiz, cab, ossos, mundo, mcorpo, mpelo, mp, mc, olhos, fios: f, nl };
}
