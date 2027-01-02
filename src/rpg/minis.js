// As miniaturas dos monstros em cima da mesa: cada uma na sua base de pedra, entrando com um baque, pulando pra atacar,
// tremendo quando apanha e tombando quando a vida acaba. Elas viram pra quem está olhando, cada um na sua tela.
import * as THREE from 'three';
import { COMUM, LUZES } from '../glsl.js'; import { TBN } from '../sala.js'; import { malha, imagem } from '../carrega.js'; import { MESA_Y, praSala } from './lugares.js';
const V3 = THREE.Vector3, M4 = THREE.Matrix4, Q4 = THREE.Quaternion, G = THREE.GLSL3, pi = Math.PI, pr = (a, b, x) => Math.min(b, Math.max(a, x)), su = x => { x = pr(0, 1, x); return x * x * (3 - 2 * x); };
// no meio da mesa, entre as velas e fora de onde os dados caem
export const VAGAS = [[0, -.38], [0, .38], [0, -.20], [0, .20], [0, -.56], [0, .56], [0, -1.14], [0, 1.14]]; const PAR = { 1: [[0, -.38]], 2: [[0, -.47], [0, -.27]], 3: [[0, -.56], [0, -.38], [0, -.20]], 4: [[0, -.47], [0, -.27], [0, .27], [0, .47]] };
const V = COMUM + /* glsl */`
uniform vec3 uMin,uExt; uniform mat4 uMundo,viewMatrix,projectionMatrix; in vec4 pos,nor; in vec2 uv; out vec3 vP,vN,vR; out vec2 vU; out vec2 vE;
void main(){ vec3 p=uMin+pos.xyz*uExt; vR=p; vP=(uMundo*vec4(p,1.)).xyz; vN=mat3(uMundo)*nor.xyz; vU=uv; vE=vec2(nor.w,pos.w); gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`;
const F = (rel, alfa) => COMUM + LUZES + TBN + /* glsl */`
uniform sampler2D uC,uN; uniform vec4 uA,uB; uniform vec3 uCv,uCor; uniform vec4 uEst; uniform float uT,uSurge; in vec3 vP,vN,vR; in vec2 vU; in vec2 vE; out vec4 sai;
float h31(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float n3(vec3 p){ vec3 i=floor(p),f=p-i; f=f*f*(3.-2.*f); return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z); }
void main(){
  float brasa=0.; if(uSurge<1.){ float n=n3(vR*170.)*.65+n3(vR*420.)*.35,k=uSurge*1.3-.12-vR.y*.9; if(n>k) discard; brasa=smoothstep(.12,.0,k-n)*(1.-uSurge*uSurge); }
  vec3 N=normalize(vN),V=normalize(uCam-vP); if(!gl_FrontFacing) N=-N; vec4 tc=texture(uC,vU); ${alfa ? 'if(tc.a<.45) discard;' : ''} vec3 t=tc.rgb,alb=t*t*(t*.305+.695); ${rel ? 'vec3 nr=texture(uN,vU).xyz; float met=step(nr.z,.5),rug=clamp(met>.5?nr.z*2.:nr.z*2.-1.,.14,1.); N=relevo(N,vP,vU,nr.xy*2.-1.,1.);' : 'float met=0.,rug=.62;'}
  float aro=smoothstep(.35,.65,vE.y); alb=mix(alb,uCor*(.35+1.6*alb.r),aro*.86); rug=mix(rug,.42,aro); met*=1.-aro;
  float lu=dot(alb,vec3(.3,.55,.15)); alb=mix(alb,vec3(lu)*.45,uEst.y*.8*(1.-aro));
  float al=rug*rug,nv=max(dot(N,V),.03); vec3 f0=mix(vec3(.04),alb,met),dif=vec3(0.),esp=vec3(0.);
  for(int i=0;i<3;i++){ vec3 p=i==0?uA.xyz:i==1?uB.xyz:vec3(0.,.62,-3.75),c=i<2?uCv*(i==0?uA.w:uB.w):uLc[0]*.55; vec3 d=p-vP; float r2=dot(d,d)+.006; vec3 L=d*inversesqrt(r2),E=c/r2; float nl=dot(N,L); dif+=E*(s01(nl)*.86+s01(nl*.5+.38)*.24*(1.-met)); if(nl>0.){ vec3 H=normalize(L+V); esp+=E*nl*D_ggx(s01(dot(N,H)),max(al,.02))*V_sm(nl,nv,al)*F_sch(f0,s01(dot(V,H))); } }
  vec3 am=ambiente(N)*mix(.55,1.1,s01(N.y*.5+.5)); vec3 Fe=f0+(max(vec3(1.-rug),f0)-f0)*pow(1.-nv,5.); vec3 c=alb*(dif*.95+am*1.35)*(1.-met*.85)+min(esp,vec3(6.))+espelho(reflect(-V,N),rug)*Fe*mix(.8,1.35,met)*(.35+.65*s01(N.y+.6));
  c+=alb*(am*1.8+dif*.30)*pow(1.-nv,3.)*(1.-met)*.7; c+=alb*vE.x*2.2*(1.+.25*sin(uT*2.1))*(1.-uEst.y);
  c=mix(c,vec3(2.2,.22,.06)*(.25+lu*2.2),uEst.x*.72); c+=uCor*aro*uEst.z*(1.3+.9*sin(uT*5.)); c+=alb*uEst.z*(.25+.20*sin(uT*5.)); c+=vec3(1.,.34,.05)*brasa*6.; sai=vec4(clamp(c,0.,30.),1.);
}`;
const fila = new Map(), attr = (a, n, norm) => { const b = new THREE.BufferAttribute(a, n, norm); b.onUpload(function () { this.array = null; }); return b; };
/** baixa um monstro uma vez só */
export function carregaMini(nome, q) {
  if (!fila.has(nome)) fila.set(nome, (async () => {
    const [m, c, n] = await Promise.all([malha(`rpg/monstros/${nome}.bin`), imagem(`rpg/monstros/${nome}_c.webp`), q.relevo ? imagem(`rpg/monstros/${nome}_n.webp`) : null]); const T = im => { if (!im) return null; const t = new THREE.Texture(im); t.flipY = false; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = Math.min(4, q.aniso); t.needsUpdate = true; return t; };
    const g = new THREE.BufferGeometry(); for (const [k, nn] of [['pos', 4], ['nor', 4], ['uv', 2]]) g.setAttribute(k, attr(m[k], nn, true)); g.setIndex(attr(m.idx, 1)); return { cab: m.cab, g, c: T(c), n: T(n) };
  })().catch(e => { fila.delete(nome); throw e; })); return fila.get(nome);
}
export function criaMinis(p, D) {
  const { S, C, luz, q, cam } = p, grupo = new THREE.Group(), m = new Map(), un = { uCam: luz.uCam, uLp: luz.uLp, uLc: luz.uLc, uSH: D.un.uSH, uAmb: luz.uAmb, uAmbF: luz.uAmbF, uCv: S.un.uCv, uT: luz.uT }, VI = S.cab.luz.int.vela / pi, velas = S.cab.velas; let base = 0; const ouve = { baque: null };
  // sombra no tampo: uma mancha macia que escurece a madeira
  const sg = new THREE.PlaneGeometry(1, 1); sg.rotateX(-pi / 2); const sm = () => new THREE.RawShaderMaterial({ glslVersion: G, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.DstColorFactor, blendDst: THREE.ZeroFactor, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, uniforms: { uF: { value: 1 } }, vertexShader: COMUM + 'uniform mat4 modelViewMatrix,projectionMatrix; in vec3 position; out vec2 u; void main(){ u=position.xz*2.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: COMUM + 'uniform float uF; in vec2 u; out vec4 s; void main(){ float d=length(u); float k=1.-uF*.82*exp(-d*d*3.6)*smoothstep(1.,.75,d); s=vec4(vec3(k),1.); }' });
  const arruma = () => { const L = [...m.values()].filter(x => !x.sai).sort((a, b) => a.ordem - b.ordem), v = PAR[L.length] || VAGAS; L.forEach((x, i) => { const a = v[i] || [(i % 2 ? .09 : -.09), 1.14 + .2 * (i - 8)]; x.alvo = [a[0] + (x.ordem % 2 ? .018 : -.018) * (L.length > 2 ? 1 : 0), a[1]]; if (!x.pos) x.pos = [...x.alvo]; }); D.extraFixos = L.map(x => [x.alvo[0], x.alvo[1], x.rb + .006, x.h]); };
  const Mi = { grupo, m, ouve };
  /** põe um monstro na mesa. o = { cor, ja, caido } */
  Mi.poe = async (id, arte, o = {}) => { if (m.has(id)) return m.get(id); const x = { id, arte, ordem: base++, t: 0, surge: o.ja ? 1 : 0, cai: o.caido ? 1 : 0, morto: !!o.caido, bate: 0, pulo: -1, sel: 0, yaw: 0, rb: .07, h: .15, y: 0, carrega: true }; m.set(id, x); let d; try { d = await carregaMini(arte, q); } catch (e) { m.delete(id); return null; } if (m.get(id) !== x) return null; x.carrega = false; x.rb = d.cab.rb; x.h = d.cab.h;
    const u = x.un = { ...un, uMin: { value: d.cab.min }, uExt: { value: d.cab.max.map((v, i) => v - d.cab.min[i]) }, uMundo: { value: new M4() }, uC: { value: d.c }, uN: { value: d.n }, uA: { value: new THREE.Vector4() }, uB: { value: new THREE.Vector4() }, uCor: { value: new THREE.Color(o.cor || '#7a5a2a') }, uEst: { value: new THREE.Vector4(0, 0, 0, 0) }, uSurge: { value: x.surge } };
    x.me = new THREE.Mesh(d.g, new THREE.RawShaderMaterial({ glslVersion: G, vertexShader: V, fragmentShader: F(!!d.n, d.cab.alfa), uniforms: u, side: THREE.DoubleSide })); x.me.frustumCulled = false; x.me.renderOrder = 1; x.so = new THREE.Mesh(sg, sm()); x.so.frustumCulled = false; x.so.renderOrder = 1; grupo.add(x.me, x.so); arruma(); return x; };
  Mi.tira = id => { const x = m.get(id); if (!x) return; x.sai = .001; if (x.carrega) { m.delete(id); } arruma(); };
  Mi.limpa = () => { for (const id of [...m.keys()]) Mi.tira(id); };
  Mi.cai = (id, sim) => { const x = m.get(id); if (x && x.morto !== sim) { x.morto = sim; x.dirCai = Math.random() * .8 - .4; } };
  Mi.apanha = (id, f = 1) => { const x = m.get(id); if (x) x.bate = Math.min(1.4, .7 + f * .5); };
  /** pula na direção de uma cadeira e volta */
  Mi.ataca = (id, s) => { const x = m.get(id); if (!x) return; x.pulo = 0; x.pra = praSala(s, 0, MESA_Y, .55); };
  Mi.escolhe = ids => m.forEach(x => { x.quer = ids ? (ids.includes(x.id) ? 1 : 0) : 0; });
  Mi.topo = (id, o = []) => { const x = m.get(id); if (!x || !x.pos || x.carrega) return null; o[0] = x.pos[0]; o[1] = MESA_Y + (x.cai > .5 ? .075 : x.h + .018); o[2] = x.pos[1]; return o; };
  Mi.pe = (id, o = []) => { const x = m.get(id); if (!x || !x.pos || x.carrega) return null; o[0] = x.pos[0]; o[1] = MESA_Y + .002; o[2] = x.pos[1]; return o; };
  /** quem está debaixo do dedo (em pixels) */
  Mi.toque = (px, py, w, h) => { let bom = null, dm = 1e9; m.forEach(x => { if (x.carrega || !x.pos || x.sai) return; const a = cam.tela([x.pos[0], MESA_Y, x.pos[1]], w, h), b = cam.tela([x.pos[0], MESA_Y + x.h, x.pos[1]], w, h); if (!a || !b) return; const r = Math.max(26, Math.abs(a[1] - b[1]) * .55), cy = (a[1] + b[1]) / 2, d = Math.hypot(px - (a[0] + b[0]) / 2, (py - cy) * .8); if (d < r && d < dm) { dm = d; bom = x.id; } }); return bom; };
  const A = new M4(), B = new M4(), q1 = new Q4(), e1 = new V3(), eixo = new V3(), pv = new V3();
  Mi.passo = (t, dt) => {
    for (const x of [...m.values()]) {
      if (x.carrega || !x.me) continue; const u = x.un; if (x.sai) { x.sai += dt; u.uSurge.value = 1 - su(x.sai / .6); if (x.sai > .6) { grupo.remove(x.me, x.so); x.me.material.dispose(); x.so.material.dispose(); m.delete(x.id); continue; } } else if (x.surge < 1) { const a = x.surge; x.surge = Math.min(1, x.surge + dt / .75); u.uSurge.value = x.surge; if (a < .62 && x.surge >= .62 && ouve.baque) ouve.baque(x); } else u.uSurge.value = 1;
      const e = 1 - Math.exp(-dt * 6); x.pos[0] += (x.alvo[0] - x.pos[0]) * e; x.pos[1] += (x.alvo[1] - x.pos[1]) * e; x.bate *= Math.exp(-dt * 5.5); x.sel += ((x.quer || 0) - x.sel) * (1 - Math.exp(-dt * 9)); const c = cam.cam.position; let q_ = Math.atan2(c.x - x.pos[0], c.z - x.pos[1]) * 1, px = x.pos[0], pz = x.pos[1], py = 0, frente = 0;
      if (x.pulo >= 0) { x.pulo += dt / .78; const k = Math.min(1, x.pulo), ida = k < .42 ? su(k / .42) : 1 - su((k - .42) / .58), dx = x.pra[0] - px, dz = x.pra[2] - pz, l = Math.hypot(dx, dz) || 1, av = Math.min(.20, l * .55); px += dx / l * av * ida; pz += dz / l * av * ida; py = Math.sin(Math.min(1, k / .42) * pi) * .045 * (k < .42 ? 1 : 0) + (k > .42 ? Math.sin((k - .42) / .58 * pi) * .018 : 0); frente = Math.sin(Math.min(1, k / .55) * pi) * .42; q_ = Math.atan2(dx, dz); if (x.pulo >= 1) x.pulo = -1; }
      let dy = q_ - x.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); x.yaw += dy * (1 - Math.exp(-dt * (x.pulo >= 0 ? 16 : 3.2))); const k0 = x.cai; x.cai = x.morto ? Math.min(1, x.cai + dt / .62) : Math.max(0, x.cai - dt / .5); if (k0 < .8 && x.cai >= .8 && x.morto && ouve.baque) ouve.baque(x, true); const c1 = x.cai, tomba = x.morto ? (c1 < .8 ? (c1 / .8) ** 2.2 : 1 - Math.sin((c1 - .8) / .2 * pi) * .07) : su(c1), ent = x.surge < 1 ? (1 - su(x.surge / .62)) * .16 : 0, treme = x.bate * Math.sin(t * 52) * .006;
      A.makeTranslation(px + treme, MESA_Y + py + ent, pz + treme * .6); if (tomba > .001 || frente) { // tomba em volta da beirada da base
        const an = x.yaw + (tomba > .001 ? pi * .5 + (x.dirCai || 0) : 0); eixo.set(Math.cos(an), 0, -Math.sin(an)); const ang = tomba > .001 ? tomba * (pi / 2) * .985 : frente, rr = x.rb; pv.set(Math.sin(an) * rr, 0, Math.cos(an) * rr); B.makeTranslation(pv.x, pv.y, pv.z); A.multiply(B); B.makeRotationAxis(eixo, ang); A.multiply(B); B.makeTranslation(-pv.x, 0, -pv.z); A.multiply(B); }
      B.makeRotationY(x.yaw); A.multiply(B); u.uMundo.value.copy(A); u.uEst.value.set(Math.min(1, x.bate), su(c1), x.sel, 0);
      // as duas velas acesas que mais clareiam ali
      let a = -1, b = -1, fa = 0, fb = 0; for (let i = 0; i < 11; i++) { const v = velas[i], f = C.sai[i] / ((v[0] - px) ** 2 + (v[2] - pz) ** 2 + .05); if (f > fa) { b = a; fb = fa; a = i; fa = f; } else if (f > fb) { b = i; fb = f; } } for (const [k, i] of [['uA', a], ['uB', b]]) { const o = u[k].value; if (i < 0) o.set(0, 2, 0, 0); else o.set(velas[i][0], velas[i][1], velas[i][2], C.sai[i] * VI * 1.15); }
      const r = x.rb * (3.3 + tomba * 1.6); x.so.position.set(px, MESA_Y + .0009, pz); x.so.scale.set(r, 1, r); x.so.material.uniforms.uF.value = u.uSurge.value * (1 - ent * 4) * (1 - py * 6);
    }
  };
  return Mi;
}
