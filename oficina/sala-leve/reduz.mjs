// enxuga cada peça guardando costura, normal e cor. Entrada: pasta com pecas.json + v.bin/i.bin
import fs from 'node:fs'; import { MeshoptSimplifier as S } from '/home/claude/salarpg/node_modules/meshoptimizer/meshopt_simplifier.js';
await S.ready; const d = process.argv[2], J = JSON.parse(fs.readFileSync(d + '/pecas.json')), V = new Float32Array(fs.readFileSync(d + '/v.bin').buffer.slice(0)), I = new Uint32Array(fs.readFileSync(d + '/i.bin').buffer.slice(0)); const out = []; const novo = []; let o = 0, a = 0, b = 0;
for (const p of J) { // p: v0, nv, i0, ni, alvo, erro ; 11 floats por vértice: pos3 nor3 uv2 cor3
  const pos = new Float32Array(p.nv * 3), at = new Float32Array(p.nv * 8); for (let i = 0; i < p.nv; i++) { const k = (p.v0 + i) * 11; for (let j = 0; j < 3; j++) pos[i * 3 + j] = V[k + j]; for (let j = 0; j < 8; j++) at[i * 8 + j] = V[k + 3 + j]; }
  const idx = I.slice(p.i0, p.i0 + p.ni); a += p.ni / 3; let r = idx; if (p.alvo < p.ni) [r] = S.simplifyWithAttributes(idx, pos, 3, at, 8, [.35, .35, .35, p.uv, p.uv, .25, .25, .25], null, Math.floor(p.alvo / 3) * 3, p.erro, p.flags || []);
  novo.push({ i0: o, ni: r.length }); out.push(Buffer.from(Uint32Array.from(r).buffer)); o += r.length; b += r.length / 3; }
fs.writeFileSync(d + '/i2.bin', Buffer.concat(out)); fs.writeFileSync(d + '/pecas2.json', JSON.stringify(novo)); console.log('triangulos', a, '->', b);
