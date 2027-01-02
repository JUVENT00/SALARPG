// Por onde você olha: sentado na sua cadeira, de cima da mesa pra escolher lugar, girando em volta de um bicho, ou passeando na tela inicial.
import * as THREE from 'three'; import { praSala, MESTRE } from './lugares.js';
const V3 = THREE.Vector3, GR = Math.PI / 180, pr = (a, b, x) => Math.min(b, Math.max(a, x)), suave = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
const monta = v => { const a = new V3(...v.alvo), p = new V3(...v.pos), d = v.olha ? a.clone().sub(p) : p.clone().sub(a); v.A = a; v.P = p; v.dist = d.length(); v.az = Math.atan2(d.x, d.z); v.el = Math.asin(d.y / v.dist); return v; };
export const VISTAS = {
  casa: () => monta({ nome: 'casa', pos: [.06, 1.80, 3.10], alvo: [0, 1.0, -.95], fov: 40, h: 52, yaw: [-34, 34], pit: [-8, 14], z: [.55, 1.15], passeia: 1 }),
  // tela deitada: a mesa de lado, pras cadeiras ficarem longe uma da outra no dedo. em pé: a mesa de comprido
  alto: emPe => monta(emPe ? { nome: 'alto', pos: [0, 2.72, 2.35], alvo: [0, .72, -.34], fov: 50, h: 40, yaw: [-16, 16], pit: [-10, 12], z: [.6, 1.2] } : { nome: 'alto', pos: [2.70, 2.66, -.50], alvo: [-.10, .80, -.50], fov: 42, h: 80, yaw: [-16, 16], pit: [-10, 12], z: [.6, 1.2] }),
  vitrine: s => { if (s === MESTRE) return monta({ nome: 'vitrine', pos: [.46, 1.52, -.72], alvo: [0, 1.20, -2.44], fov: 40, h: 34, yaw: [-20, 20], pit: [-6, 10], z: [.6, 1.25], balanca: .35 }); const a = praSala(s, 0, 1.045, .06), p = praSala(s, .34, 1.20, 1.50); return monta({ nome: 'vitrine', pos: p, alvo: a, fov: 36, h: 30, yaw: [-58, 58], pit: [-8, 26], z: [.55, 1.35], balanca: 1 }); },
  de: o => monta(o),
  /** na briga: da mesma cadeira, olhando pras miniaturas no meio da mesa */
  luta: s => { if (s === MESTRE) return monta({ nome: 'assento', olha: true, pos: [-.76, 1.80, -1.46], alvo: [.06, .78, -.15], fov: 45, h: 60, yaw: [-82, 82], pit: [-46, 26], z: [.34, 1.3] }); const p = praSala(s, 0, 1.30, .14), lado = s < 5 ? 1 : -1; return monta({ nome: 'assento', olha: true, pos: p, alvo: [.16 * lado, .90, p[2] * .34 - .12], fov: 47, h: 66, yaw: [-112, 112], pit: [-50, 28], z: [.34, 1.3] }); },
  assento: s => { if (s === MESTRE) return monta({ nome: 'assento', olha: true, pos: [0, 1.50, -2.40], alvo: [0, .96, .1], fov: 46, h: 62, yaw: [-82, 82], pit: [-46, 26], z: [.34, 1.3] }); const p = praSala(s, 0, 1.275, .10), lado = s < 5 ? 1 : -1; return monta({ nome: 'assento', olha: true, pos: p, alvo: [.62 * lado, 1.03, p[2] * .62 - .34], fov: 46, h: 62, yaw: [-112, 112], pit: [-50, 28], z: [.34, 1.3] }); },
};
export class Olhar {
  constructor(tela) {
    this.cam = new THREE.PerspectiveCamera(40, 1, .05, 20); this.v = VISTAS.casa(); this.y = this.p = this.vy = this.vp = 0; this.z = 1; this.k = 1; this.de = null; this.H = 1; this.as = 1; this.toque = 0; this.calmo = matchMedia('(prefers-reduced-motion: reduce)').matches; this.ao = null; this.px = this.pxq = 0; this.py = this.pyq = 0; this.parado = 0; // px, py: empurra a imagem pro lado quando um painel cobre a tela
    const d = this.dedos = new Map(); let pin = 0, ini = null; const passo = () => this.v.olha ? this.cam.fov * GR / this.H : .0052;
    tela.addEventListener('pointerdown', e => { try { tela.setPointerCapture(e.pointerId); } catch (x) { /* dedo ja saiu */ } d.set(e.pointerId, [e.clientX, e.clientY]); ini = d.size === 1 ? [e.clientX, e.clientY, e.timeStamp] : null; this.vy = this.vp = 0; pin = 0; this.toque = performance.now(); });
    tela.addEventListener('pointermove', e => { const a = d.get(e.pointerId); if (!a) return; const dx = e.clientX - a[0], dy = e.clientY - a[1]; a[0] = e.clientX; a[1] = e.clientY; this.toque = performance.now(); this.parado = 0; if (ini && Math.hypot(e.clientX - ini[0], e.clientY - ini[1]) > 9) ini = null;
      if (d.size === 1) { const k = passo(), s = this.v.olha ? 1 : -1; this.y += dx * k * s; this.p += dy * k; this.vy = this.vy * .6 + dx * k * s * 60 * .4; this.vp = this.vp * .6 + dy * k * 60 * .4; this.ao && Math.abs(dx) + Math.abs(dy) > 1 && this.ao('arrasta'); }
      else if (d.size === 2) { const [p, q] = [...d.values()], l = Math.hypot(p[0] - q[0], p[1] - q[1]); if (pin) this.zoom(pin / l); pin = l; } });
    const solta = e => { if (!d.delete(e.pointerId)) return; pin = 0; if (performance.now() - this.toque > 70) this.vy = this.vp = 0; /* a hora é a do dedo, não a de quando o aparelho atendeu: num celular lento o toque rápido chega atrasado */ if (ini && e.type === 'pointerup' && e.timeStamp - ini[2] < 450 && this.aoTocar) this.aoTocar(e.clientX, e.clientY); ini = null; }; tela.addEventListener('pointerup', solta); tela.addEventListener('pointercancel', solta); tela.addEventListener('lostpointercapture', solta);
    tela.addEventListener('wheel', e => { e.preventDefault(); this.zoom(Math.exp(e.deltaY * .0011)); }, { passive: false }); tela.addEventListener('gesturestart', e => e.preventDefault());
  }
  zoom(f) { this.z = pr(this.v.z[0], this.v.z[1], this.z * f); this.toque = performance.now(); this.ao && this.ao('zoom'); }
  gira(a, b) { this.vy += a; this.vp += b; this.toque = performance.now(); this.parado = 0; }
  vai(v, ja) { const c = this.cam; this.de = { p: c.position.clone(), f: new V3(0, 0, -1).applyQuaternion(c.quaternion), fov: c.fov }; this.k = ja || this.calmo ? 1 : 0; this.v = v; this.y = this.p = this.vy = this.vp = 0; this.z = 1; this.parado = 0; this.toque = performance.now(); }
  /** enquadra alguém na vitrine: do tampo até o topo do chapéu. ja = sem deslizar */
  cabe(topo, ja) { const v = this.v, a = topo + .07, b = .70, q = [Math.max(33, 2 * Math.atan((a - b) / 2 / v.dist) / GR * 1.16), (a + b) / 2 - .05]; if (ja) { v.fov = q[0]; v.A.y = q[1]; } v.quer = q; }
  tamanho(w, h) { this.H = h; this.as = w / h; this.cam.aspect = this.as; }
  passo(t, dt) {
    const v = this.v, c = this.cam; if (v.quer) { const e = 1 - Math.exp(-dt * 5); v.fov += (v.quer[0] - v.fov) * e; v.A.y += (v.quer[1] - v.A.y) * e; } if (this.k < 1) this.k = Math.min(1, this.k + dt / 1.5); this.parado += dt; const e1 = 1 - Math.exp(-dt * 7); this.px += (this.pxq - this.px) * e1; this.py += (this.pyq - this.py) * e1;
    if (!this.dedos.size) { this.y += this.vy * dt; this.p += this.vp * dt; const a = Math.exp(-dt * 5.2); this.vy *= a; this.vp *= a; } this.y = pr(v.yaw[0] * GR, v.yaw[1] * GR, this.y); this.p = pr(v.pit[0] * GR, v.pit[1] * GR, this.p);
    const b = this.calmo ? 0 : 1; let az = v.az + this.y, el = v.el + this.p; if (v.passeia) { az += .30 * Math.sin(t * .085) * b; el += .035 * Math.sin(t * .13 + 1) * b; } if (v.balanca) az += .42 * v.balanca * Math.sin(t * .42) * b * Math.min(1, this.parado / 2.5); el = pr(-1.2, 1.25, el);
    const d = new V3(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)), P = new V3(), F = new V3();
    if (v.olha) { F.copy(d); P.copy(v.P).addScaledVector(d, .05); P.x += .0035 * Math.sin(t * .53) * b; P.y += .0045 * Math.sin(t * 1.35) * b; P.z += .004 * Math.sin(t * .41 + 1) * b; } else { P.copy(v.A).addScaledVector(d, v.dist); P.y = Math.max(.86, P.y); P.x = pr(-2.72, 2.72, P.x); P.z = pr(-3.2, 3.3, P.z); F.copy(v.A).sub(P).normalize(); }
    let fov = Math.max(v.fov, Math.min(72, 2 * Math.atan(Math.tan(v.h * GR / 2) / this.as) / GR)) * this.z; fov = Math.min(80, fov);
    if (this.k < 1 && this.de) { const k = suave(this.k); P.lerpVectors(this.de.p, P.clone(), k); P.y += Math.sin(Math.PI * k) * .05; F.lerpVectors(this.de.f, F.clone(), k).normalize(); fov = this.de.fov + (fov - this.de.fov) * k; }
    c.position.copy(P); c.fov = fov; c.up.set(0, 1, 0); c.lookAt(P.x + F.x, P.y + F.y, P.z + F.z); c.updateProjectionMatrix(); if (Math.abs(this.px) + Math.abs(this.py) > 1e-4) { c.projectionMatrix.elements[8] = -this.px; c.projectionMatrix.elements[9] = -this.py; c.projectionMatrixInverse.copy(c.projectionMatrix).invert(); } c.updateMatrixWorld();
  }
  /** ponto da sala -> lugar na tela em pixels; null se ficou atrás */
  tela(p, w, h) { const v = this._v || (this._v = new V3()); v.set(p[0], p[1], p[2]).applyMatrix4(this.cam.matrixWorldInverse); if (v.z > -.12) return null; const d = -v.z; v.applyMatrix4(this.cam.projectionMatrix); return [(v.x * .5 + .5) * w, (.5 - v.y * .5) * h, d]; }
}
