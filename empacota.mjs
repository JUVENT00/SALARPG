// Espreme os arquivos crus (feitos pelo escultor em Python) com meshopt. uso: node empacota.mjs <pastaCrua> <nome>
import fs from 'node:fs'; import path from 'node:path';
import { MeshoptEncoder } from 'meshoptimizer';
await MeshoptEncoder.ready; fs.mkdirSync("assets",{recursive:true});
const TAM = { uint8: 1, int8: 1, uint16: 2, int16: 2, float32: 4, uint32: 4 };
const R = process.argv[2], S = 'assets/';
const meta = JSON.parse(fs.readFileSync(path.join(R, process.argv[3] + '.json')));
function escreve(nome, cab, partes) {
  const j = Buffer.from(JSON.stringify(cab)); const pad = (4 - (j.length % 4)) % 4;
  const h = Buffer.alloc(8); h.writeUInt32LE(0x4d455341, 0); h.writeUInt32LE(j.length + pad, 4);
  fs.writeFileSync(S + nome, Buffer.concat([h, j, Buffer.alloc(pad, 32), ...partes]));
  console.log(nome, (fs.statSync(S + nome).size / 1024).toFixed(0) + ' KB');
}
function solido(m, pre, saida, extra = {}) {
  let idx = new Uint32Array(fs.readFileSync(path.join(R, pre + 'idx.bin')).buffer.slice(0));
  idx = new Uint32Array(Uint8Array.from(fs.readFileSync(path.join(R, pre + 'idx.bin'))).buffer);
  const grupos = m.grupos || [{ i0: 0, n: idx.length }];
  // ordem boa pro cache de cada grupo, depois ordem boa pra busca
  const ord = new Uint32Array(idx.length);
  for (const g of grupos) { const s = idx.slice(g.i0, g.i0 + g.n); MeshoptEncoder.reorderMesh(s, true, false); const t = idx.slice(g.i0, g.i0 + g.n); const u = cacheOrd(t, m.v); ord.set(u, g.i0); }
  const remap = new Int32Array(m.v).fill(-1); let k = 0; for (let i = 0; i < ord.length; i++) { const v = ord[i]; if (remap[v] < 0) remap[v] = k++; ord[i] = remap[v]; }
  const partes = [], fl = {}; let o = 0;
  for (const [nome, f] of Object.entries(m.fluxos)) {
    const st = f.n * TAM[f.t]; const a = Uint8Array.from(fs.readFileSync(path.join(R, pre + nome + '.bin'))); const b = new Uint8Array(k * st);
    for (let v = 0; v < m.v; v++) if (remap[v] >= 0) b.set(a.subarray(v * st, v * st + st), remap[v] * st);
    const e = MeshoptEncoder.encodeVertexBuffer(b, k, st); partes.push(Buffer.from(e)); fl[nome] = { ...f, o, b: e.length }; o += e.length;
  }
  const e = MeshoptEncoder.encodeIndexBuffer(new Uint8Array(ord.buffer), ord.length, 4); partes.push(Buffer.from(e));
  const { fluxos, ...resto } = m;
  escreve(saida, { ...extra, ...resto, v: k, i: ord.length, fluxos: fl, idx: { o, b: e.length } }, partes);
}
function cacheOrd(t, nv) { const c = Uint32Array.from(t); const [r] = MeshoptEncoder.reorderMesh(c, true, false); // devolve c ja na ordem nova com indices remapeados; desfaz o remap
  const inv = new Uint32Array(r.length); for (let i = 0; i < r.length; i++) if (r[i] !== 0xffffffff) inv[r[i]] = i; return c.map(x => inv[x]); }
if (meta.solido) { const { solido: m, fios, ...resto } = meta; solido(m, 's_', process.argv[3] + '.bin', { ...resto, fios: fios && { ...fios, fluxos: undefined } }); }
if (meta.fios) {
  const m = meta.fios; let a0 = 0;
  m.levas.forEach((n, i) => {
    const partes = [], fl = {}; let o = 0;
    for (const [nome, f] of Object.entries(m.fluxos)) { const st = f.n * TAM[f.t]; const a = Uint8Array.from(fs.readFileSync(path.join(R, 'f_' + nome + '.bin'))).subarray(a0 * st, (a0 + n) * st); const e = MeshoptEncoder.encodeVertexBuffer(a, n, st); partes.push(Buffer.from(e)); fl[nome] = { ...f, o, b: e.length }; o += e.length; }
    escreve(`${process.argv[3]}_pelo${i}.bin`, { n, fluxos: fl }, partes); a0 += n;
  });
}
