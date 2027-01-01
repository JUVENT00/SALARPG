// O dedo no lobo: descobre que parte você encostou, separa toque de carinho, e devolve o dedo pra câmera quando vira pinça.
import * as THREE from 'three';
const PARENTE = { testa: 1, topo: 1, bochechaE: 1, bochechaD: 1, orelhaE: 1, orelhaD: 1, focinho: 1, queixo: 1, peito: 1 }; // onde esfregar vira carinho
export class Toque {
  /** ao = { toque(nome), carinho(nome), segura(nome), solta() } */
  constructor(p, ao) {
    this.p = p; this.ao = ao; this.pts = p.L.cab.pontos; this.id = null; this.parte = ''; this.esfrega = 0; this.lado = 0; this.v = new THREE.Vector3(); this.w = new THREE.Vector3(); this.dedo = new THREE.Vector3(); const t = p.tela;
    p.cam.filtro = e => this.desce(e);
    t.addEventListener('pointermove', e => { if (e.pointerId !== this.id) return; let d = 0; const j = e.getCoalescedEvents ? e.getCoalescedEvents() : []; for (const c of j.length ? j : [e]) { d += Math.hypot(c.clientX - this.x, c.clientY - this.y); this.x = c.clientX; this.y = c.clientY; } // soma o caminho todo do dedo, mesmo quando o navegador junta vários passos num só
      this.anda += d; this.longe = Math.max(this.longe, Math.hypot(this.x - this.x0, this.y - this.y0)); const a = this.onde(this.x, this.y); if (a) { this.parte = a.nome; this.fundo = a.z; this.lado = a.lado; } p.cam.toque = performance.now();
      if (a && PARENTE[a.nome] && this.longe > 12) { const antes = this.esfrega; this.esfrega = Math.min(1, this.esfrega + d / (a.r * 7)); if (antes < .55 && this.esfrega >= .55 && !this.gostou) { this.gostou = true; this.ao.carinho(a.nome); } } this.mira(); });
    const solta = e => { if (e.pointerId !== this.id) return; const q = e.timeStamp - this.t0; this.id = null; this.ao.solta(); if (e.type === 'pointerup' && this.longe < 14 && q < 420) this.ao.toque(this.parte0); }; for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) t.addEventListener(n, solta);
  }
  /** a parte do lobo debaixo do ponto da tela, ou null */
  onde(x, y) {
    const c = this.p.cam.cam, W = innerWidth, H = innerHeight, tg = Math.tan(c.fov * Math.PI / 360); let m = null;
    for (const q of this.pts) { this.p.vida.onde(q.p, q.osso, this.v); const z = this.w.copy(this.v).sub(c.position).length(); this.v.project(c); if (this.v.z > 1) continue; const sx = (this.v.x + 1) / 2 * W, sy = (1 - this.v.y) / 2 * H, r = Math.max(15, q.raio * .01 / (tg * z) * H / 2), d = Math.hypot(x - sx, y - sy); if (d < r && (!m || q.raio < m.raio || (q.raio === m.raio && d / r < m.k))) m = { nome: q.nome, raio: q.raio, k: d / r, r, z, lado: Math.sign(x - W / 2) || 1, sx }; }
    return m;
  }
  desce(e) {
    if (this.id !== null) { this.p.cam.adota(this.id, this.x, this.y); this.id = null; this.esfrega = 0; this.ao.solta(); return false; } // segundo dedo: é pinça
    if (this.p.cam.dedos.size || e.button > 0) return false; const a = this.onde(e.clientX, e.clientY); if (!a) return false;
    try { this.p.tela.setPointerCapture(e.pointerId); } catch (x) { /* dedo já saiu */ } this.id = e.pointerId; this.x = this.x0 = e.clientX; this.y = this.y0 = e.clientY; this.anda = this.longe = 0; this.t0 = e.timeStamp; this.parte = this.parte0 = a.nome; this.fundo = a.z; this.lado = a.lado; this.gostou = false; this.p.cam.toque = performance.now(); this.mira(); this.ao.segura(a.nome); return true;
  }
  /** onde o dedo tá no mundo, um palmo na frente da cara: é pra lá que ele olha */
  mira() { const c = this.p.cam.cam; this.dedo.set(this.x / innerWidth * 2 - 1, 1 - this.y / innerHeight * 2, .5).unproject(c).sub(c.position).normalize().multiplyScalar(Math.max(.12, this.fundo - .10)).add(c.position); }
  passo(dt) { this.esfrega *= Math.exp(-dt * (this.id === null ? 1.1 : .55)); if (this.esfrega < .01) this.esfrega = 0; }
}
