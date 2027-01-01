// O cadeado dos recados: cifra de fluxo com HMAC-SHA256 e selo por cima. É a mesma conta do bispo/lobo.py.
const T = new TextEncoder(), D = new TextDecoder(), su = () => crypto.subtle;
export const b64 = u => { let s = ''; for (const c of u) s += String.fromCharCode(c); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); };
export const de64 = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
export const acaso = n => b64(crypto.getRandomValues(new Uint8Array(n)));
const abreChave = k => su().importKey('raw', k, { name: 'HMAC', hash: 'SHA-256' }, false, ['sign', 'verify']), h = async (k, m) => new Uint8Array(await su().sign('HMAC', k, m));
const cola = (...p) => { const r = new Uint8Array(p.reduce((a, x) => a + x.length, 0)); let o = 0; for (const x of p) { r.set(x, o); o += x.length; } return r; };
async function passa(chave, sal, dado) { const r = new Uint8Array(dado.length); for (let i = 0; i * 32 < dado.length; i++) { const f = await h(chave, cola(sal, new Uint8Array([i >>> 24, i >>> 16, i >>> 8, i]))); for (let j = i * 32, e = Math.min(j + 32, dado.length); j < e; j++) r[j] = dado[j] ^ f[j % 32]; } return r; }
/** cada lado tranca com o seu par de chaves, então um recado não serve de resposta pra ele mesmo */
export async function criaCofre(chave, canal, fecha = 'pagina', abre = 'bispo') {
  const mestra = await abreChave(de64(chave)), deriva = async (lado, p) => abreChave(await h(mestra, T.encode(`lobo1 ${canal} ${lado} ${p}`)));
  const [fc, fs, ac, as] = await Promise.all([deriva(fecha, 'cifra'), deriva(fecha, 'selo'), deriva(abre, 'cifra'), deriva(abre, 'selo')]);
  return {
    async fecha(o) { const sal = crypto.getRandomValues(new Uint8Array(16)), c = cola(sal, await passa(fc, sal, T.encode(JSON.stringify(o)))); return b64(cola(c, await h(fs, c))); },
    /** devolve o recado, ou null se não foi o Bispo dono da chave que escreveu */
    async abre(s) { try { const b = de64(s), c = b.subarray(0, -32); if (c.length < 16 || !await su().verify('HMAC', as, b.subarray(-32), c)) return null; const o = JSON.parse(D.decode(await passa(ac, c.subarray(0, 16), c.subarray(16)))); return o && typeof o === 'object' ? o : null; } catch (e) { return null; } },
  };
}
