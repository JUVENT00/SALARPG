// Gestos do lobo. Cada um diz, instante por instante, o que soma por cima da vida parada.
// canais: hy/hp/hr = cabeça pro lado / pra cima / tombada (graus); boca, lin (língua), pal (pálpebra), atras (orelha pra trás), peito, dedo
const sv = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
/** sobe de a até b, segura até c, desce até d */
export const pulso = (u, a, b, c, d) => u <= a || u >= d ? 0 : u < b ? sv((u - a) / (b - a)) : u < c ? 1 : 1 - sv((u - c) / (d - c));
const onda = (u, f) => Math.sin(u * f * 6.2832);
export const GESTOS = {
  espirro: { dur: 2.2, f(u, c) { const puxa = pulso(u, 0, .74, .80, .88), vai = pulso(u, .84, .91, 1.0, 1.75), cocega = pulso(u, 0, .2, .7, .85) * onda(u, 7) * .6; c.hp += 11 * puxa - 21 * vai + cocega; c.boca += .30 * puxa + .62 * pulso(u, .84, .88, .96, 1.22); c.pal += .45 * puxa + 1.1 * pulso(u, .74, .84, 1.1, 1.55); c.atras += .35 * puxa + 1.1 * vai; c.peito += .75 * puxa - .35 * vai; c.hy += 9 * onda(u - 1.25, 5) * pulso(u, 1.25, 1.3, 1.5, 1.95); } },
  fareja: { dur: 1.9, f(u, c) { const e = pulso(u, 0, .25, 1.5, 1.9); c.hp -= 3.5 * e; c.peito += .16 * Math.max(0, onda(u, 3.4)) * e; c.hp += .9 * onda(u, 3.4) * e; c.atras -= .35 * e; c.pal += .10 * e; } },
  bocejo: { dur: 4.4, f(u, c) { const e = pulso(u, .3, 1.5, 2.7, 3.6); c.boca += 1.22 * e; c.lin += 1.1 * pulso(u, .9, 1.9, 2.5, 3.4); c.hp += 9 * e; c.hr -= 5 * e; c.pal += .95 * pulso(u, .5, 1.4, 3.0, 3.9); c.atras += .9 * e; c.peito += .9 * pulso(u, .1, 1.7, 2.3, 3.8); c.boca += .30 * pulso(u, 3.5, 3.65, 3.72, 3.9); } },
  ri: { dur: 1.9, f(u, c) { const e = pulso(u, 0, .18, 1.3, 1.9), h = Math.abs(onda(u, 2.6)); c.boca += (.20 + .34 * h) * e; c.peito += .34 * h * e; c.hp += (5 + 2 * h) * e; c.pal += .30 * e; c.atras += .35 * e; c.hr += 3 * onda(u, 1.3) * e; } },
  uivo: { dur: 3.9, f(u, c) { const e = pulso(u, 0, .7, 2.9, 3.9); c.hp += 20 * e; c.boca += .42 * pulso(u, .15, .8, 2.6, 3.7); c.pal += .95 * pulso(u, .2, .7, 3.0, 3.8); c.atras += 1.0 * e; c.peito += .55 * e; c.hr += 1.5 * onda(u, .6) * e; } },
  nega: { dur: 1.5, f(u, c) { c.hy += 10 * onda(u, 1.75) * pulso(u, 0, .12, 1.0, 1.5); c.pal += .12 * pulso(u, 0, .2, 1, 1.5); } },
  orelhas: { dur: .9, f(u, c) { const e = pulso(u, 0, .08, .35, .9); c.atras -= .8 * e; c.hp += 3 * e; c.pal -= .16 * e; } },
  pergunta: { dur: 2.2, f(u, c) { const e = pulso(u, .1, .5, 1.5, 2.2); c.hr += 7 * e; c.atras -= .35 * e; c.pal -= .07 * e; c.hp += 2 * e; } },
  animado: { dur: 1.4, f(u, c) { const e = pulso(u, 0, .15, .8, 1.4); c.pal -= .14 * e; c.atras -= .4 * e; c.hp += 3.5 * e; } },
  concorda: { dur: 1.2, f(u, c) { c.hp -= 8 * Math.max(0, onda(u, 1.7)) * pulso(u, 0, .05, .9, 1.2); } },
  rosna: { dur: 2.4, f(u, c) { const e = pulso(u, 0, .3, 1.8, 2.4); c.boca += (.17 + .025 * onda(u, 17)) * e; c.hp -= 6 * e; c.atras += 1.15 * e; c.pal += .20 * e; c.peito += .035 * onda(u, 21) * e; c.hy += .25 * onda(u, 19) * e; c.dedo += .18 * e; } },
  susto: { dur: 1.3, f(u, c) { const e = pulso(u, 0, .09, .35, 1.3); c.hp += 7 * e; c.pal -= .30 * e; c.atras -= .55 * e; c.boca += .22 * pulso(u, .02, .1, .3, .8); c.peito += .55 * e; c.dedo += .7 * pulso(u, 0, .08, .2, .6); } },
  lambe: { dur: 1.7, f(u, c) { const e = pulso(u, 0, .22, 1.2, 1.7); c.boca += .40 * e; c.lin += (1.15 + .75 * onda(u - .2, 1.1)) * e; c.hp += 4 * e; c.pal += .25 * e; } },
  piscaE: { dur: .75, f(u, c) { const e = pulso(u, 0, .09, .42, .75); c.palE = Math.max(c.palE, e); c.hr += 4 * e; c.atras += .3 * e; c.hy -= 5 * e; } },
  piscaD: { dur: .75, f(u, c) { const e = pulso(u, 0, .09, .42, .75); c.palD = Math.max(c.palD, e); c.hr -= 4 * e; c.atras += .3 * e; c.hy += 5 * e; } },
  orelhaE: { dur: 1.1, f(u, c) { const e = pulso(u, 0, .06, .3, 1.1); c.oE += (1.2 + .5 * onda(u, 9)) * e; c.hr -= 7 * e; c.hy -= 6 * e; c.pal += .25 * e; } },
  orelhaD: { dur: 1.1, f(u, c) { const e = pulso(u, 0, .06, .3, 1.1); c.oD += (1.2 + .5 * onda(u, 9)) * e; c.hr += 7 * e; c.hy += 6 * e; c.pal += .25 * e; } },
  mao: { dur: 1.0, f(u, c) { c.dedo += pulso(u, 0, .09, .3, .5) + .8 * pulso(u, .5, .58, .66, .8); } },
  empurraE: { dur: .9, f(u, c) { const e = pulso(u, 0, .1, .2, .9); c.hy -= 11 * e; c.hr += 4 * e; c.pal += .35 * e; } },
  empurraD: { dur: .9, f(u, c) { const e = pulso(u, 0, .1, .2, .9); c.hy += 11 * e; c.hr -= 4 * e; c.pal += .35 * e; } },
  focinho: { dur: 1.0, f(u, c) { const e = pulso(u, 0, .07, .22, 1.0); c.hp += 4 * e; c.pal += .55 * pulso(u, .02, .08, .18, .5); c.atras += .7 * e; } },
};
/** jeitos que duram enquanto precisar. k vai de 0 a 1 */
export const JEITOS = {
  dormindo(t, c, k) { c.pal += 1.1 * k; c.hp -= 9 * k; c.hr += (6 + 1.2 * Math.sin(t * .7)) * k; c.atras += .5 * k; c.peito += .22 * (.5 + .5 * Math.sin(t * .95)) * k; },
  ouvindo(t, c, k) { c.hr += (6.5 * Math.sin(t * .55)) * k; c.atras -= .42 * k; c.hp += 1.5 * k; c.pal -= .05 * k; },
  pensando(t, c, k) { c.hr -= (4 + 2 * Math.sin(t * .8)) * k; c.hp += 4 * k; c.pal += .08 * k; c.oE += .25 * Math.sin(t * 1.1) * k; c.boca += .05 * Math.max(0, Math.sin(t * 2.1)) * k; },
  carinho(t, c, k, lado) { c.pal += .72 * k; c.atras += .55 * k; c.hr += (5 * lado + 1.5 * Math.sin(t * 2.2)) * k; c.hp += 3 * k; c.boca += .11 * Math.max(0, k - .55) * 2.2; c.peito += .03 * Math.sin(t * 40) * k; },
  queixo(t, c, k) { c.hp += 9 * k; c.pal += .60 * k; c.boca += .16 * k; c.atras += .4 * k; c.hr += 2 * Math.sin(t * 2) * k; },
};
export class Corpo {
  constructor(vida) { this.v = vida; this.lista = []; this.k = {}; this.lado = 0; }
  faz(nome) { const g = GESTOS[nome]; if (!g) return; this.lista = this.lista.filter(x => x.nome !== nome); this.lista.push({ nome, g, t0: null }); }
  /** larga o que é comprido (bocejo, uivo) quando a conversa começa */
  larga() { this.lista = this.lista.filter(x => x.g.dur < 3); }
  fazendo(nome) { return this.lista.some(x => x.nome === nome); }
  /** jeito: quanto (0 a 1) cada jeito tá ligado agora. boca, enfase e lingua vêm da fala */
  passo(t, dt, jeito, boca, enfase, lingua = 0) {
    const c = this.v.c; Object.assign(c, this.v.zero);
    for (const n in JEITOS) { const a = jeito[n] || 0, b = this.k[n] || 0; this.k[n] = b + (a - b) * (1 - Math.exp(-dt * (a > b ? 4.5 : 2.6))); if (this.k[n] > .003) JEITOS[n](t, c, this.k[n], this.lado); }
    this.lista = this.lista.filter(x => { if (x.t0 === null) x.t0 = t; const u = t - x.t0; if (u >= x.g.dur) return false; x.g.f(u, c); return true; });
    if (boca > 0) { const livre = Math.max(0, 1 - c.boca * 1.4); c.boca += boca * .52 * livre; c.lin += lingua * livre; c.hp += enfase * 2.6; c.hy += Math.sin(t * 1.9) * 1.6 * Math.min(1, boca * 3); c.hr += Math.sin(t * 1.3 + 1) * 1.8 * Math.min(1, boca * 3); }
    c.palE = Math.min(1, c.palE); c.palD = Math.min(1, c.palD); c.pal = Math.min(1, c.pal);
  }
}
