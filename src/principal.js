// Sala RPG, Versão 1, primeira parte: a sala e o lobo.
import * as THREE from 'three';
import { criaLobo } from './lobo.js'; import { criaSala } from './sala.js'; import { criaFogo } from './fogo.js'; import { criaVida } from './vida.js';
import { Camera, VISTAS } from './camera.js'; import { Revela } from './pos.js'; import { progresso } from './carrega.js';
const $ = s => document.querySelector(s), corpo = document.body, qs = new URLSearchParams(location.search), FOTO = qs.get('foto');
const guarda = (k, v) => { try { if (v === undefined) return localStorage.getItem('salarpg.' + k); localStorage.setItem('salarpg.' + k, v); } catch (e) { return null; } };
// pelo, textura, pixels (milhões), suavizado, brilho
const NIVEIS = { alta: { levas: 4, tex: 1024, aniso: 8, msaa: 4, brilho: 5, mp: 2.1, poeira: 240 }, media: { levas: 3, tex: 512, aniso: 4, msaa: 4, brilho: 4, mp: 1.15, poeira: 150 }, baixa: { levas: 2, tex: 256, aniso: 2, msaa: 2, brilho: 3, mp: .6, poeira: 70 } };
const ENGROSSA = [0, 1.85, 1.42, 1.16, 1];
function falha(titulo, texto, botao) { corpo.dataset.fase = 'erro'; $('#erro h2').textContent = titulo; $('#erro p').textContent = texto; $('#erro button').textContent = botao || 'Tentar de novo'; $('#erro button').onclick = () => location.reload(); }
function chuta(gl) { // primeira visita: olha a placa de vídeo e escolhe
  const e = gl.getExtension('WEBGL_debug_renderer_info'), g = String(e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER)), m = navigator.deviceMemory || 8; let n;
  if (/swiftshader|llvmpipe|mali-(4|t)|mali-g(31|51|52|57)\b|adreno.{0,6} [2-5]\d\d|powervr/i.test(g) || m <= 3) n = 'baixa'; else if ((n = /adreno.{0,6} ([678])(\d)\d/i.exec(g))) n = (n[1] === '6' && n[2] < 6) || (n[1] === '7' && n[2] < 3) ? 'media' : 'alta'; else if (/mali-g(68|610|615|71|72|76|77)\b/i.test(g)) n = 'media'; else n = 'alta';
  return [n, g];
}
async function abre() {
  const tela = $('#tela'); let r;
  try { r = new THREE.WebGLRenderer({ canvas: tela, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance' }); } catch (e) { return falha('Esse navegador não abre 3D', 'A sala precisa de WebGL 2. Tenta no Chrome, no Edge ou no Safari atualizado.'); }
  const gl = r.getContext(), [chute, placa] = chuta(gl), desce = { alta: 'media', media: 'baixa' }; let nivel = NIVEIS[qs.get('q')] ? qs.get('q') : NIVEIS[guarda('qualidade')] ? guarda('qualidade') : chute;
  // se da última vez o celular fechou a página no meio (faltou memória), desce um degrau sozinho
  if (!FOTO) { if (!qs.get('q') && guarda('abrindo') === nivel && desce[nivel]) { nivel = desce[nivel]; guarda('qualidade', nivel); } guarda('abrindo', nivel); addEventListener('pagehide', () => guarda('abrindo', '')); }
  const q = { ...NIVEIS[nivel], minpx: 1 }; q.texSala = matchMedia('(pointer: coarse)').matches ? Math.min(q.tex, 512) : q.tex; // no celular a sala usa textura menor: de onde você senta não muda nada, e sobra memória pro lobo
  q.tex = Math.min(q.tex, gl.getParameter(gl.MAX_TEXTURE_SIZE)); q.msaa = Math.min(q.msaa, gl.getParameter(gl.MAX_SAMPLES)); r.setPixelRatio(1); r.outputColorSpace = THREE.LinearSRGBColorSpace; r.info.autoReset = false;
  tela.addEventListener('webglcontextlost', e => { e.preventDefault(); const cedo = !document.hidden && vivo() < 45 && desce[nivel]; if (cedo) guarda('qualidade', desce[nivel]); falha('A placa de vídeo soltou a sala', cedo ? 'Faltou memória de vídeo. Vou abrir de novo um degrau mais leve.' : 'O celular ficou sem memória de vídeo ou trocou de aplicativo. É só abrir de novo.', 'Abrir de novo'); });
  let t = 0, abriu = 0; const vivo = () => abriu ? (performance.now() - abriu) / 1000 : 0; // a entrada conta tempo de relógio, senão celular lento fica no escuro
  // espera: a linha que queima
  const barra = $('#pavio'), diz = $('#etapa'), falas = [[0, 'Pondo lenha na lareira'], [.22, 'Puxando as cadeiras'], [.45, 'Costurando a capa do lobo'], [.72, 'Penteando o lobo, fio por fio'], [.93, 'Acendendo as velas']]; let vist = 0;
  const poe = k => { vist = Math.max(vist, k); barra.style.setProperty('--k', vist.toFixed(3)); barra.setAttribute('aria-valuenow', Math.round(vist * 100)); let f = ''; for (const [a, b] of falas) if (vist >= a) f = b; if (diz.textContent !== f) diz.textContent = f; }; progresso.ao = k => poe(k * .9);
  const luz = { uCam: { value: new THREE.Vector3() }, uLp: { value: [] }, uLc: { value: [] }, uSH: { value: [] }, uAmb: { value: null }, uAmbF: { value: 1 } }, V3 = THREE.Vector3, v3 = a => new V3(...a), pi = Math.PI;
  let S, L; try { [S, L] = await Promise.all([criaSala(luz, q), criaLobo(luz, q)]); } catch (e) { console.error(e); return falha('A sala não terminou de chegar', 'A internet caiu no meio do caminho. O que já baixou fica guardado.'); }
  poe(.94); const C = S.cab.luz;
  luz.uLp.value = [new V3(0, .55, -3.8), v3(S.cab.velas[1]), new V3(-2.97, 1.8, .85), new V3(.34, 1.36, .42)];
  luz.uLc.value = [v3(C.cor.fogo).multiplyScalar(C.int.fogo / pi), v3(C.cor.vela).multiplyScalar(C.int.vela / pi), v3(C.cor.jan).multiplyScalar(C.int.jan / pi * 2), new V3(1, .64, .34).multiplyScalar(C.int.vela / pi * 2.6)];
  L.mundo.value.set(0, 0, .01, -.86, 0, .01, 0, 0, -.01, 0, 0, -.76, 0, 0, 0, 1);
  const cena = new THREE.Scene(), F = criaFogo(luz, S, q), vida = criaVida(L), cam = new Camera(tela), rev = new Revela(r, q); cena.add(L.raiz, S.grupo, F.grupo); L.mp.uniforms.uGrosso.value = ENGROSSA[q.levas];
  // tamanho e folga: se o quadro atrasa, desenha com menos pixels; se ainda atrasa, tira pelo e brilho
  let esc = +(guarda('escala.' + nivel) || 1) || 1, W = 0, H = 0, corte = 0;
  const mede = () => { const w = innerWidth, h = innerHeight, d = Math.min(devicePixelRatio || 1, 2.5), k = Math.min(1, Math.sqrt(q.mp * 1e6 / (w * d * h * d))) * (FOTO ? 1 : esc); W = Math.max(160, Math.round(w * d * k)); H = Math.max(120, Math.round(h * d * k)); r.setSize(W, H, false); rev.tamanho(W, H); cam.tamanho(w, h); };
  mede(); let adia; addEventListener('resize', () => { clearTimeout(adia); adia = setTimeout(mede, 120); });
  // liga os botões
  const botoes = [...document.querySelectorAll('[data-vista]')]; const vista = (n, ja) => { cam.vai(n, ja); botoes.forEach(b => b.setAttribute('aria-pressed', b.dataset.vista === n)); };
  botoes.forEach(b => b.addEventListener('click', () => { vista(b.dataset.vista); some(); })); const dica = $('#dica'), some = () => dica.classList.add('foi'); cam.ao = some;
  const aj = $('#ajustes'), eng = $('#engrenagem'); const painel = a => { aj.hidden = !a; eng.setAttribute('aria-expanded', a); }; eng.addEventListener('click', () => painel(aj.hidden)); tela.addEventListener('pointerdown', () => painel(false));
  document.querySelectorAll('[data-nivel]').forEach(b => { b.setAttribute('aria-pressed', b.dataset.nivel === nivel); b.addEventListener('click', () => { if (b.dataset.nivel === nivel) return; guarda('qualidade', b.dataset.nivel); guarda('escala.' + b.dataset.nivel, '1'); const u = new URL(location.href); u.searchParams.delete('q'); location.href = u; }); });
  const cheia = $('#cheia'), raizDoc = document.documentElement; if (raizDoc.requestFullscreen) { cheia.hidden = false; cheia.addEventListener('click', async () => { try { if (document.fullscreenElement) await document.exitFullscreen(); else { await raizDoc.requestFullscreen({ navigationUI: 'hide' }); await screen.orientation?.lock?.('landscape').catch(() => {}); } } catch (e) { /* alguns navegadores não deixam */ } }); document.addEventListener('fullscreenchange', () => { const a = !!document.fullscreenElement; cheia.setAttribute('aria-pressed', a); cheia.setAttribute('aria-label', a ? 'Sair da tela cheia' : 'Tela cheia'); }); }
  addEventListener('keydown', e => { const k = { ArrowLeft: [.9, 0], ArrowRight: [-.9, 0], ArrowUp: [0, .6], ArrowDown: [0, -.6] }[e.key]; if (e.target.closest && e.target.closest('button') && /Enter| /.test(e.key)) return; if (k) { cam.gira(k[0] * (cam.v.olha ? 1 : -1), k[1]); some(); e.preventDefault(); } else if (e.key === '+' || e.key === '=') cam.zoom(.9); else if (e.key === '-') cam.zoom(1.1); else if (e.key === 'Escape') painel(false); else if (/^[1-4]$/.test(e.key)) vista(Object.keys(VISTAS)[e.key - 1]); });
  let ant = 0;
  const passo = dt => { t += dt; const raio = F.anda(t, dt, { raio: FOTO ? +(qs.get('raio') || 0) : undefined, acesa: abriu ? Math.min(1, Math.max(0, (vivo() - .9) / .5)) : 1 }); cam.passo(t, dt); luz.uCam.value.copy(cam.cam.position); vida.passo(t, dt, cam.cam.position, raio); };
  const desenha = () => { const px = 2 * Math.tan(cam.cam.fov * pi / 360) / H; L.mp.uniforms.uPx.value = px; F.uPx.value = px; F.uEsc.value = 1 / px; r.info.reset(); r.setRenderTarget(rev.hdr); r.render(cena, cam.cam); rev.mostra(t); };
  // deixa tudo compilado antes de abrir a cortina
  passo(.016); rev.fim.uniforms.ent.value = 0; try { await r.compileAsync(cena, cam.cam); } catch (e) { /* segue: compila na primeira volta */ } poe(.97); desenha(); poe(1);
  const fps = $('#fps'); let soma = 0, n = 0, lento = 0, folga = 0;
  function regula(dt) {
    soma += dt; n++; if (n < 45 && (soma < 1.5 || n < 3)) return; const m = soma / n * 1000; soma = n = 0; if (!aj.hidden) fps.textContent = `${Math.round(1000 / m)} quadros por segundo, ${W}x${H}`; if (document.hidden) return;
    if (m > 25) { folga = 0; if (++lento < 2) return; lento = 0; if (esc > .56) { esc = Math.max(.55, esc * (m > 40 ? .78 : .88)); guarda('escala.' + nivel, esc.toFixed(2)); mede(); } else if (m > 30 && corte < 3) { corte++; if (corte === 1) { q.brilho = 2; mede(); } else { const k = Math.max(1, q.levas - corte + 1); L.fios.g.setDrawRange(0, L.fios.fim[k - 1]); L.mp.uniforms.uGrosso.value = ENGROSSA[k]; } } }
    else { lento = 0; if (m < 17.6 && esc < 1 && ++folga > 12) { folga = 0; esc = Math.min(1, esc * 1.07); mede(); } }
  }
  if (FOTO) { // retrato parado, pra conferir no computador
    corpo.dataset.foto = '1'; corpo.dataset.fase = 'dentro'; if (!qs.get('dica')) some(); if (qs.get('painel')) painel(true); if (qs.get('hud') === '0') corpo.dataset.limpo = '1'; vista(VISTAS[FOTO] ? FOTO : 'sala', true); if (qs.get('y')) cam.y = +qs.get('y'); if (qs.get('p')) cam.p = +qs.get('p'); if (qs.get('z')) cam.z = +qs.get('z'); vida.s.ate = 99; if (qs.get('alvo')) vida.s.alvo = qs.get('alvo'); vida.s.pisca = +(qs.get('pisca') || 99); vida.s.tap = +(qs.get('tap') || 99); const fim = +(qs.get('t') || 5); while (t < fim) passo(1 / 60); rev.fim.uniforms.ent.value = 1; desenha(); gl.finish(); console.log('tris', r.info.render.triangles, 'chamadas', r.info.render.calls, W + 'x' + H, nivel, placa); document.title = 'pronto'; return;
  }
  await new Promise(k => setTimeout(k, 260)); corpo.dataset.fase = 'dentro'; abriu = performance.now(); ant = 0; setTimeout(some, 9000); setTimeout(() => guarda('abrindo', ''), 10000); window.sala = { r, cam, vida, F, L, rev, get escala() { return esc; }, vista };
  const roda = a => {
    requestAnimationFrame(roda); if (document.hidden) { ant = 0; return; } const d = ant ? (a - ant) / 1000 : .016; const quieto = a - cam.toque > 60000; if (ant && d < (quieto ? .030 : .0105)) return; ant = a; passo(Math.min(d, .1)); rev.fim.uniforms.ent.value = Math.min(1, vivo() / 1.6); desenha(); if (!quieto && vivo() > 2) regula(d);
  }; requestAnimationFrame(roda); document.title = FOTO ? 'pronto' : document.title; corpo.dataset.pronto = '1';
}
abre().catch(e => { console.error(e); document.title = FOTO ? 'erro' : document.title; falha('Deu ruim ao abrir a sala', String(e && e.message || e).slice(0, 160)); });
