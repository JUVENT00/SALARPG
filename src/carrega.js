// Baixa e abre os arquivos do jogo, avisando quanto falta.
import * as THREE from 'three';
import { MeshoptDecoder } from 'meshoptimizer/decoder';
const LISTA = typeof PESOS !== 'undefined' ? PESOS : {}; // arquivo: [bytes, marca]. A marca só muda quando o arquivo muda, aí o celular não baixa tudo de novo
export const progresso = { total: 0, feito: 0, ao: null };
function soma(b) { progresso.feito += b; progresso.ao && progresso.ao(Math.min(1, progresso.feito / Math.max(1, progresso.total))); }
export async function bytes(url) {
  const [peso, marca] = LISTA[url] || [0, Date.now()]; progresso.total += peso;
  let r; for (let i = 0; ; i++) { try { r = await fetch('assets/' + url + '?v=' + marca); if (!r.ok) throw new Error(url + ' ' + r.status); break; } catch (e) { if (i > 3) throw e; await new Promise(k => setTimeout(k, 500 * (i + 1))); } }
  if (!r.body || !r.body.getReader) { const b = new Uint8Array(await r.arrayBuffer()); soma(peso || 0); return b; }
  const l = r.body.getReader(), p = []; let n = 0, s = 0;
  for (;;) { const { done, value } = await l.read(); if (done) break; p.push(value); n += value.length; if (peso) { const q = Math.min(value.length, peso - s); s += q; soma(q); } }
  if (peso && s < peso) soma(peso - s);
  const b = new Uint8Array(n); let o = 0; for (const x of p) { b.set(x, o); o += x.length; } return b;
}
const TIPO = { uint8: Uint8Array, int8: Int8Array, uint16: Uint16Array, int16: Int16Array, float32: Float32Array, uint32: Uint32Array };
export async function malha(url) {
  const b = await bytes(url); await MeshoptDecoder.ready;
  const dv = new DataView(b.buffer, b.byteOffset); const n = dv.getUint32(4, true);
  const cab = JSON.parse(new TextDecoder().decode(b.subarray(8, 8 + n))); const base = 8 + n, q = cab.v || cab.n, out = {};
  for (const [k, f] of Object.entries(cab.fluxos)) {
    const T = TIPO[f.t], st = f.n * T.BYTES_PER_ELEMENT, u = new Uint8Array(q * st);
    MeshoptDecoder.decodeVertexBuffer(u, q, st, b.subarray(base + f.o, base + f.o + f.b)); out[k] = new T(u.buffer);
  }
  if (cab.sombra && cab.sombra.b) out.sombra = b.slice(base + cab.sombra.o, base + cab.sombra.o + cab.sombra.b);
  if (cab.idx) { const u = new Uint8Array(cab.i * 4); MeshoptDecoder.decodeIndexBuffer(u, cab.i, 4, b.subarray(base + cab.idx.o, base + cab.idx.o + cab.idx.b)); out.idx = new Uint32Array(u.buffer); }
  return { cab, ...out };
}
export const imagem = async url => abre(await bytes(url), url);
async function abre(b, url) {
  const blob = new Blob([b], { type: url.endsWith('.webp') ? 'image/webp' : url.endsWith('.jpg') ? 'image/jpeg' : 'image/png' });
  if (self.createImageBitmap) { try { return await createImageBitmap(blob, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); } catch (e) { /* cai pro jeito antigo */ } }
  const i = new Image(); i.src = URL.createObjectURL(blob); await i.decode(); return i;
}
// Uma figura de cada vez: abrir as 54 juntas estoura a memória de celular simples.
let fila = Promise.resolve();
/** baixa `n` texturas e empilha numa só (tam x tam), já solta cada uma depois de copiar */
export async function camadas(nomes, tam, aniso, inteiro) {
  if (tam <= 512 && !inteiro) nomes = nomes.map(n => 'p/' + n);
  const d = new Uint8Array(tam * tam * 4 * nomes.length);
  await Promise.all(nomes.map(async (nome, i) => { const b = await bytes(nome); const vez = fila.then(async () => { const im = await abre(b, nome); d.set(pixels(im, tam, tam), i * tam * tam * 4); im.close && im.close(); }); fila = vez.catch(() => {}); await vez; }));
  const t = new THREE.DataArrayTexture(d, tam, tam, nomes.length); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true; t.onUpdate = () => { t.image.data = null; t.onUpdate = null; }; return t;
}
export function pixels(img, w = img.width, h = img.height) {
  const c = pixels.c || (pixels.c = document.createElement('canvas')); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingQuality = 'high'; x.globalCompositeOperation = 'copy'; x.drawImage(img, 0, 0, w, h); return x.getImageData(0, 0, w, h).data;
}
