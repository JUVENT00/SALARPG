// Você sentado na mesa: olha em volta com o dedo, chega perto com dois, e as vistas de perto giram em volta do alvo.
import * as THREE from 'three';
const V3 = THREE.Vector3, GR = Math.PI / 180, pr = (a, b, x) => Math.min(b, Math.max(a, x)), suave = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
export const VISTAS = {
  sala: { olha: true, pos: [.80, 1.25, 0], alvo: [-.80, 1.09, -.74], fov: 37, h: 37, yaw: [-76, 70], pit: [-34, 30], z: [.34, 1.45] },
  rosto: { pos: [-.05, 1.30, -.42], alvo: [-.735, 1.262, -.795], fov: 24, h: 20, yaw: [-46, 40], pit: [-9, 24], z: [.30, 1.5] },
  maos: { pos: [.06, 1.10, -.50], alvo: [-.415, .815, -.80], fov: 27, h: 30, yaw: [-45, 40], pit: [-16, 26], z: [.34, 1.5] },
  roupa: { pos: [-.16, 1.13, -.46], alvo: [-.735, 1.02, -.745], fov: 31, h: 29, yaw: [-42, 36], pit: [-10, 22], z: [.30, 1.5] },
  conversa: { pos: [.02, 1.285, -.47], alvo: [-.755, 1.222, -.728], fov: 30, h: 24, yaw: [-48, 42], pit: [-12, 24], z: [.34, 1.45] },
};
for (const v of Object.values(VISTAS)) { const a = new V3(...v.alvo), p = new V3(...v.pos), d = v.olha ? a.clone().sub(p) : p.clone().sub(a); v.A = a; v.P = p; v.dist = d.length(); v.az = Math.atan2(d.x, d.z); v.el = Math.asin(d.y / v.dist); }
export class Camera {
  constructor(tela) {
    this.cam = new THREE.PerspectiveCamera(37, 1, .04, 20); this.v = VISTAS.sala; this.nome = 'sala'; this.y = this.p = 0; this.z = 1; this.vy = this.vp = 0; this.k = 1; this.de = null; this.H = 1; this.as = 1; this.toque = 0; this.calmo = matchMedia('(prefers-reduced-motion: reduce)').matches; this.ao = null; this.sobe = 0; this.filtro = null; // sobe: empurra a imagem pra cima (0 a 1) pra sobrar lugar embaixo. filtro: a página pode ficar com o dedo pra ela
    const d = this.dedos = new Map(); let pin = 0; const passo = () => this.v.olha ? this.cam.fov * GR / this.H : .0052;
    tela.addEventListener('pointerdown', e => { if (this.filtro && this.filtro(e)) return; try { tela.setPointerCapture(e.pointerId); } catch (x) { /* dedo ja saiu */ } d.set(e.pointerId, [e.clientX, e.clientY]); this.vy = this.vp = 0; pin = 0; this.toque = performance.now(); });
    tela.addEventListener('pointermove', e => { const a = d.get(e.pointerId); if (!a) return; const dx = e.clientX - a[0], dy = e.clientY - a[1]; a[0] = e.clientX; a[1] = e.clientY; this.toque = performance.now();
      if (d.size === 1) { const k = passo(); this.y += dx * k * (this.v.olha ? 1 : -1); this.p += dy * k; this.vy = this.vy * .6 + dx * k * (this.v.olha ? 1 : -1) * 60 * .4; this.vp = this.vp * .6 + dy * k * 60 * .4; this.ao && Math.abs(dx) + Math.abs(dy) > 1 && this.ao('arrasta'); }
      else if (d.size === 2) { const [p, q] = [...d.values()], l = Math.hypot(p[0] - q[0], p[1] - q[1]); if (pin) this.zoom(pin / l); pin = l; } });
    const solta = e => { d.delete(e.pointerId); pin = 0; if (performance.now() - this.toque > 70) this.vy = this.vp = 0; }; tela.addEventListener('pointerup', solta); tela.addEventListener('pointercancel', solta); tela.addEventListener('lostpointercapture', solta);
    tela.addEventListener('wheel', e => { e.preventDefault(); this.zoom(Math.exp(e.deltaY * .0011)); }, { passive: false }); tela.addEventListener('gesturestart', e => e.preventDefault());
  }
  /** um dedo que a página estava usando passa a ser da câmera (virou pinça) */
  adota(id, x, y) { this.dedos.set(id, [x, y]); this.vy = this.vp = 0; this.toque = performance.now(); }
  zoom(f) { this.z = pr(this.v.z[0], this.v.z[1], this.z * f); this.toque = performance.now(); this.ao && this.ao('zoom'); }
  gira(a, b) { this.vy += a; this.vp += b; this.toque = performance.now(); }
  vai(nome, ja) { if (!VISTAS[nome]) return; const c = this.cam, f = new V3(0, 0, -1).applyQuaternion(c.quaternion); this.de = { p: c.position.clone(), f, fov: c.fov }; this.k = ja || this.calmo ? 1 : 0; this.v = VISTAS[nome]; this.nome = nome; this.y = this.p = this.vy = this.vp = 0; this.z = 1; this.toque = performance.now(); }
  tamanho(w, h) { this.H = h; this.as = w / h; this.cam.aspect = this.as; }
  passo(t, dt) {
    const v = this.v, c = this.cam; if (this.k < 1) this.k = Math.min(1, this.k + dt / 1.35);
    if (!this.dedos.size) { this.y += this.vy * dt; this.p += this.vp * dt; const a = Math.exp(-dt * 5.2); this.vy *= a; this.vp *= a; } this.y = pr(v.yaw[0] * GR, v.yaw[1] * GR, this.y); this.p = pr(v.pit[0] * GR, v.pit[1] * GR, this.p);
    const az = v.az + this.y, el = pr(-1.2, 1.2, v.el + this.p), d = new V3(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)); const P = new V3(), F = new V3(); const b = this.calmo ? 0 : 1;
    if (v.olha) { F.copy(d); P.copy(v.P).addScaledVector(d, .055); P.x += .0035 * Math.sin(t * .53) * b; P.y += .0045 * Math.sin(t * 1.35) * b; P.z += .004 * Math.sin(t * .41 + 1) * b; } else { P.copy(v.A).addScaledVector(d, v.dist); P.y = Math.max(.82, P.y); P.y += .0016 * Math.sin(t * 1.35) * b; P.x += .0012 * Math.sin(t * .5) * b; F.copy(v.A).sub(P).normalize(); }
    // na tela em pé abre a vista pra caber o lobo
    let fov = Math.max(v.fov, Math.min(70, 2 * Math.atan(Math.tan(v.h * GR / 2) / this.as) / GR)) * this.z; fov = Math.min(78, fov);
    if (this.k < 1 && this.de) { const k = suave(this.k); P.lerpVectors(this.de.p, P.clone(), k); P.y += Math.sin(Math.PI * k) * .035; F.lerpVectors(this.de.f, F.clone(), k).normalize(); fov = this.de.fov + (fov - this.de.fov) * k; }
    c.position.copy(P); c.fov = fov; c.up.set(0, 1, 0); c.lookAt(P.x + F.x, P.y + F.y, P.z + F.z); c.updateProjectionMatrix(); if (this.sobe) { c.projectionMatrix.elements[9] = -this.sobe; c.projectionMatrixInverse.copy(c.projectionMatrix).invert(); } c.updateMatrixWorld();
  }
}
