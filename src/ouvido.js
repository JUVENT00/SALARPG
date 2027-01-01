// O ouvido do lobo: o navegador transforma a sua fala em texto.
const R = window.SpeechRecognition || window.webkitSpeechRecognition;
const RECADO = { 'not-allowed': 'O navegador não liberou o microfone. Toca no cadeado do endereço e libera.', 'service-not-allowed': 'Aqui dentro o microfone não funciona. Abre no Chrome, ou escreve.', 'audio-capture': 'Não achei o microfone do aparelho.', network: 'Sem internet pra entender a fala. Tenta escrever.', 'language-not-supported': 'Esse navegador não entende português falado. Dá pra escrever.' };
export class Ouvido {
  constructor() { this.tem = !!R; this.r = null; }
  escuta(ao) {
    this.para(); if (!R) { ao.erro('Esse navegador não escuta. Abre no Chrome, ou escreve.', true); return; }
    const r = this.r = new R(); r.lang = 'pt-BR'; r.interimResults = true; r.continuous = false; r.maxAlternatives = 1; let dito = '', erro = '';
    // o Chrome do Android às vezes repete o começo em cada pedaço: se o novo já contém o que veio antes, troca em vez de somar
    r.onresult = e => { let f = ''; for (const x of e.results) { const t = x[0].transcript.trim(); if (!t) continue; f = t.toLowerCase().startsWith(f.toLowerCase()) ? t : f + ' ' + t; } dito = f.trim(); ao.parcial(dito); };
    r.onerror = e => { erro = e.error; }; r.onend = () => { if (this.r !== r) return; this.r = null; if (dito) ao.final(dito); else if (erro && erro !== 'no-speech' && erro !== 'aborted') ao.erro(RECADO[erro] || 'O microfone falhou (' + erro + ').', erro !== 'network'); else ao.nada(); };
    try { r.start(); } catch (e) { this.r = null; ao.erro('O microfone não abriu. Tenta de novo.', false); }
  }
  para() { const r = this.r; this.r = null; if (r) { try { r.abort(); } catch (e) { /* já fechou */ } } }
  get ouvindo() { return !!this.r; }
}
