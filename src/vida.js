// O lobo vivo: respira, pisca, segue você com o olho, vira a cabeça, mexe a orelha, batuca o dedo. E o pelo atrasa quando ele se mexe.
import * as THREE from 'three';
import { ru } from './fogo.js';
const V3 = THREE.Vector3, M4 = THREE.Matrix4, GR = Math.PI / 180, pr = (a, b, x) => Math.min(b, Math.max(a, x)), sv = x => { x = pr(0, 1, x); return x * x * (3 - 2 * x); };
const PAI = [-1, 0, 1, 2, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 16]; // 16 mandíbula, 17 língua
// lugares que ele olha quando cansa de encarar você (metros, na sala)
const LUGARES = { vela: [-.24, 1.03, -.33], mesa: [-.05, .77, -.75], fogo: [.1, .6, -3.8], caneca: [-.25, .85, -1.35], janela: [-2.97, 1.8, .85], porta: [.3, 1.1, 2.6] };
/** mola que não passa do ponto */
class Mola { constructor(w, z = 1) { this.w = w; this.z = z; this.x = 0; this.v = 0; } vai(a, dt) { const n = Math.max(1, Math.ceil(dt / .012)), h = dt / n; for (let i = 0; i < n; i++) { this.v += (this.w * this.w * (a - this.x) - 2 * this.z * this.w * this.v) * h; this.x += this.v * h; } return this.x; } }

export function criaVida(L) {
  const os = L.cab.ossos, piv = os.map(o => new V3(...o.piv)), eixo = os.map(o => new V3(...o.eixo).normalize());
  const M = os.map(() => new M4()), R = new M4(), T = new M4(), Q = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), um = new V3(1, 1, 1), esc = new V3(1, 1, 1), v = new V3(), w = new V3(), d = new V3();
  const volta = new M4().copy(L.mundo.value).invert();
  // pra onde ele ja olha parado
  const oz = L.olhos.map(o => new V3(o.b.elements[6], o.b.elements[7], o.b.elements[8])), f0 = oz[0].clone().add(oz[1]).normalize(), yaw0 = Math.atan2(f0.x, f0.z), pit0 = Math.asin(f0.y);
  const cima = new V3(0, 1, 0), lado = new V3(f0.z, 0, -f0.x).normalize(), meio = new V3().addVectors(new V3(...L.cab.olho.pos[0]), new V3(...L.cab.olho.pos[1])).multiplyScalar(.5), foc = meio.clone().addScaledVector(f0, 9);
  const my = new Mola(4.2), mp = new Mola(4.6), mr = new Mola(3), io = new Mola(16, .42), iy = new Mola(16, .42), iz = new Mola(16, .42), ore = [new Mola(13, .6), new Mola(13, .6)], orp = [new Mola(13, .6), new Mola(13, .6)];
  // a órbita do lobo aponta pra fora; sem descontar isso ele fica vesgo de perto
  const neutro = L.olhos.map(o => { const g = o.b.elements, x = f0.x * g[0] + f0.y * g[1] + f0.z * g[2], y = f0.x * g[3] + f0.y * g[4] + f0.z * g[5], z = f0.x * g[6] + f0.y * g[7] + f0.z * g[8]; return [Math.atan2(x, z), Math.atan2(y, Math.hypot(x, z))]; });
  const s = { alvo: 'voce', ate: 6, pisca: 2, piscaT: -9, duplo: false, mic: 0, mx: 0, my: 0, ex: [0, 0], ey: [0, 0], tap: 7, tapT: -9, tapM: 0, tapN: 2, oT: [-9, -9], oP: [3, 5], susto: -9, pup: .37, ant: null };
  const gira = (i, ax, ang) => { Q2.setFromAxisAngle(ax, ang); return Q2; };
  function osso(i, q, tr, es) { const p = piv[i]; T.makeTranslation(p.x + (tr ? tr.x : 0), p.y + (tr ? tr.y : 0), p.z + (tr ? tr.z : 0)); R.compose(v.set(0, 0, 0), q, es || um); T.multiply(R); R.makeTranslation(-p.x, -p.y, -p.z); T.multiply(R); const a = PAI[i]; if (a < 0) M[i].copy(T); else M[i].multiplyMatrices(M[a], T); }
  const tr = new V3(), qid = new THREE.Quaternion();
  // o que gesto e fala somam por cima da vida parada: graus na cabeça, 0 a 1 na boca, na pálpebra e na orelha
  const c = { hy: 0, hp: 0, hr: 0, boca: 0, lin: 0, pal: 0, palE: 0, palD: 0, atras: 0, oE: 0, oD: 0, peito: 0, dedo: 0 }, zero = { ...c }, mb = new Mola(34, .9), chy = new Mola(11, .8), chp = new Mola(11, .75), chr = new Mola(9, .8), ml = new Mola(14, .8), mo = new Mola(12, .8), mp2 = new Mola(10, .9);
  /** um passo. olho = onde a câmera (você) está */
  function passo(t, dt, olho, raio) {
    if (raio) { s.susto = t; s.alvo = 'janela'; s.ate = t + 1.9 + Math.random(); s.pisca = t + .12; }
    if (t > s.ate) { if (s.alvo === 'voce' && Math.random() < .8) { const k = ['vela', 'mesa', 'fogo', 'caneca', 'mesa', 'porta']; s.alvo = k[Math.random() * k.length | 0]; s.ate = t + 1.4 + Math.random() * 2; } else { s.alvo = 'voce'; s.ate = t + 5 + Math.random() * 7; } if (Math.random() < .55) s.pisca = Math.min(s.pisca, t + .03); }
    const voce = s.alvo === 'voce' || s.alvo === 'dedo'; if (s.alvo === 'dedo' && s.dedo) w.copy(s.dedo); else if (voce) w.copy(olho); else w.set(...LUGARES[s.alvo]); w.applyMatrix4(volta); d.copy(w).sub(meio); let y = Math.atan2(d.x, d.z) - yaw0, p = Math.atan2(d.y, Math.hypot(d.x, d.z)) - pit0; if (y > Math.PI) y -= 2 * Math.PI; if (y < -Math.PI) y += 2 * Math.PI; if (s.alvo === 'janela') y = -Math.abs(y);
    const hy = my.vai(pr(-25, 25, y / GR * .66) * GR + .018 * ru(t * .31, 3) + .008 * ru(t * .9, 4), dt), hp = mp.vai(pr(-11, 9, p / GR * .55) * GR + .014 * ru(t * .27, 5), dt), hr = mr.vai((voce ? .02 : -.03) + .03 * ru(t * .17, 6) - hy * .12, dt);
    // respiração: puxa mais rápido do que solta
    const f = (t / 4.3) % 1, res = f < .42 ? sv(f / .42) : 1 - sv((f - .42) / .58), sus = Math.exp(-Math.pow((t - s.susto - .35) / .35, 2));
    const hyx = hy + chy.vai(c.hy * GR, dt), hpx = hp + chp.vai(c.hp * GR, dt), bo = pr(-.03, 1.3, mb.vai(c.boca, dt)), ab = Math.max(0, bo) * 20 * GR;   // abre a boca pra baixo e um tico pra cima, como bicho de verdade
    osso(0, qid); esc.set(1 + .008 * res, 1 + .004 * res, 1 + .016 * res); osso(1, gira(1, cima.set(1, 0, 0), -.010 * res - .018 * sus), tr.set(0, .22 * res + .25 * sus + c.peito, .10 * res + c.peito * .4), esc); cima.set(0, 1, 0);
    Q.copy(gira(2, cima, hyx * .36)).multiply(gira(2, lado, -hpx * .35 + .006 * res)); osso(2, Q);
    Q.copy(gira(3, cima, hyx * .64)).multiply(gira(3, lado, -hpx * .65 - .008 * res - ab * .22)).multiply(gira(3, f0, hr + chr.vai(c.hr * GR, dt))); osso(3, Q);
    osso(16, gira(0, eixo[16], ab)); osso(17, gira(0, eixo[17], -(ml.vai(c.lin, dt) * 24 + Math.max(0, bo) * 3) * GR)); L.mc.uniforms.uBoca.value = .03 + .97 * sv(ab / (13 * GR));
    // orelhas: cada uma por si
    for (let i = 0; i < 2; i++) { const l = i ? -1 : 1; if (t > s.oP[i]) { s.oT[i] = t; s.oP[i] = t + 3 + Math.random() * 9; } const ex = mo.vai(i ? mo.x : c.atras, i ? 0 : dt) + (i ? c.oD : c.oE), q = t - s.oT[i], tic = q >= 0 && q < .5 ? Math.exp(-q * 11) * Math.sin(q * 44) * .30 : 0; const a = ore[i].vai(l * (.10 * ru(t * .23, 11 + i) - .10 * sus * 0) + (s.alvo === 'janela' ? -.30 : s.alvo === 'fogo' ? .16 : 0), dt), b = orp[i].vai(.05 * ru(t * .19, 13 + i) + (s.alvo === 'janela' ? .03 : 0) + sus * .10, dt); Q.copy(gira(0, cima, a + tic * l + ex * .34 * l)).multiply(gira(0, lado, b - Math.abs(tic) * .35 - ex * .42)); osso(4 + i, Q); }
    // dedos batucando
    if (t > s.tap) { s.tapT = t; s.tapM = Math.random() < .5 ? 0 : 1; s.tapN = 2 + (Math.random() * 2 | 0); s.tap = t + 11 + Math.random() * 16; }
    for (let m = 0; m < 2; m++) for (let k = 0; k < 5; k++) { let a = .010 * ru(t * .4, 20 + m * 5 + k); if (m === s.tapM && k < 4) { const u = t - s.tapT - (3 - k) * .085, c = Math.floor(u / .52), z = u - c * .52; if (u >= 0 && c < s.tapN) a -= (z < .15 ? sv(z / .15) : 1 - Math.pow(pr(0, 1, (z - .15) / .07), 2)) * .24; }
      if (k < 4) a -= c.dedo * .30 * (m ? 1 : .8); osso(6 + m * 5 + k, gira(0, eixo[6 + m * 5 + k], Math.min(.006, a))); }
    const U = L.ossos.value; for (let i = 0; i < 18; i++) { const e = M[i].elements; for (let r = 0; r < 3; r++) U[i * 3 + r].set(e[r], e[r + 4], e[r + 8], e[r + 12]); }
    // olho: pula de um ponto pro outro, e nunca fica cem por cento parado
    if (t > s.mic) { s.mic = t + .25 + Math.random() * 1.3; s.mx = (Math.random() - .5) * .035; s.my = (Math.random() - .5) * .022; }
    if (t > s.pisca) { s.piscaT = t; s.duplo = Math.random() < .18; s.pisca = t + 2.2 + Math.random() * 4.2; }
    const pc = q => q < 0 ? 0 : q < .075 ? sv(q / .075) : q < .11 ? 1 : 1 - sv((q - .11) / .17); const fecha = Math.max(pc(t - s.piscaT), s.duplo ? pc(t - s.piscaT - .33) : 0), calmo = .195 + .05 * ru(t * .11, 31) - .12 * sus;
    s.pup += ((.375 + .025 * ru(t * .2, 33) - Math.min(.11, (raio ? .2 : 0))) - s.pup) * Math.min(1, dt * 3); const e3 = M[3].elements;
    const pg = mp2.vai(c.pal, dt); L.olhos.forEach((o, i) => { const u = o.mt.uniforms; v.set(...L.cab.olho.pos[i]).applyMatrix4(M[3]); d.copy(w).sub(v); // volta pro referencial da cabeça e depois do olho
      const a = d.x * e3[0] + d.y * e3[1] + d.z * e3[2], b = d.x * e3[4] + d.y * e3[5] + d.z * e3[6], h = d.x * e3[8] + d.y * e3[9] + d.z * e3[10], g = o.b.elements; const x = a * g[0] + b * g[1] + h * g[2], yy = a * g[3] + b * g[4] + h * g[5], z = a * g[6] + b * g[7] + h * g[8];
      let ax = pr(-.44, .44, (z < 0 ? Math.sign(x) * 1.5 : Math.atan2(x, z)) - neutro[i][0] * .66), ay = pr(-.24, .22, Math.atan2(yy, Math.hypot(x, z)) - neutro[i][1] * .5); ax += s.mx * o.l; ay += s.my; const k = 1 - Math.exp(-dt * 34); s.ex[i] += (ax - s.ex[i]) * k; s.ey[i] += (ay - s.ey[i]) * k;
      u.uMira.value.set(Math.sin(s.ex[i]) * Math.cos(s.ey[i]), Math.sin(s.ey[i]), Math.cos(s.ex[i]) * Math.cos(s.ey[i])); u.uPisca.value = Math.max(fecha, i ? c.palD : c.palE, pr(0, 1, calmo - s.ey[i] * .55 + pg)); u.uPupila.value = s.pup; });
    // pelo atrasa: mola presa no focinho
    v.copy(foc).applyMatrix4(M[3]).applyMatrix4(L.mundo.value); if (s.ant && dt > 0) { const k = -.030 / Math.max(dt, .008); L.mp.uniforms.uInercia.value.set(pr(-.012, .012, io.vai((v.x - s.ant.x) * k, dt)), pr(-.012, .012, iy.vai((v.y - s.ant.y) * k, dt)), pr(-.012, .012, iz.vai((v.z - s.ant.z) * k, dt))); } s.ant = (s.ant || new V3()).copy(v); L.mp.uniforms.uT.value = t;
  }
  /** onde está um ponto do corpo agora, no mundo. serve pra saber onde o dedo encostou */
  const onde = (p, k, alvo) => alvo.set(...p).applyMatrix4(M[k]).applyMatrix4(L.mundo.value);
  return { passo, s, c, zero, onde };
}
