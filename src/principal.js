// Sala RPG, Versão 1, primeira parte: a sala e o lobo.
import { comeca, $, qs, FOTO } from './palco.js'; import { VISTAS } from './camera.js';
const dica = $('#dica'), some = () => dica.classList.add('foi');
comeca({
  vista: 'sala', deitada: true,
  falas: [[0, 'Pondo lenha na lareira'], [.22, 'Puxando as cadeiras'], [.45, 'Costurando a capa do lobo'], [.72, 'Penteando o lobo, fio por fio'], [.93, 'Acendendo as velas']],
  liga(p) {
    const { cam } = p, botoes = [...document.querySelectorAll('[data-vista]')]; const vista = p.vista = (n, ja) => { cam.vai(n, ja); botoes.forEach(b => b.setAttribute('aria-pressed', b.dataset.vista === n)); };
    botoes.forEach(b => b.addEventListener('click', () => { vista(b.dataset.vista); some(); })); cam.ao = some;
    addEventListener('keydown', e => { const k = { ArrowLeft: [.9, 0], ArrowRight: [-.9, 0], ArrowUp: [0, .6], ArrowDown: [0, -.6] }[e.key]; if (e.target.closest && e.target.closest('button') && /Enter| /.test(e.key)) return; if (k) { cam.gira(k[0] * (cam.v.olha ? 1 : -1), k[1]); some(); e.preventDefault(); } else if (e.key === '+' || e.key === '=') cam.zoom(.9); else if (e.key === '-') cam.zoom(1.1); else if (/^[1-4]$/.test(e.key)) vista(Object.keys(VISTAS)[e.key - 1]); });
  },
  foto(p) { if (!qs.get('dica')) some(); p.vista(VISTAS[FOTO] ? FOTO : 'sala', true); if (qs.get('y')) p.cam.y = +qs.get('y'); if (qs.get('p')) p.cam.p = +qs.get('p'); if (qs.get('z')) p.cam.z = +qs.get('z'); for (const k in p.vida.c) if (qs.get(k)) p.vida.c[k] = +qs.get(k); },
  abriu() { setTimeout(some, 9000); },
});
