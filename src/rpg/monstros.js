// O bestiário: monstros prontos, com retrato, miniatura de mesa e ficha. A ordem é a mesma dos retratos em assets/ui/monstros.webp.
// dano é dado: "1d6+1" quer dizer um dado de 6 mais 1. ataque é o que soma no D20 dele. chefe: a vida cresce com a turma.
const L = {
  gosma: ['Gosma de Porão', 12, 8, 3, '1d4+1', 10, 3, 'Não pensa. Gruda em quem está mais perto.'],
  goblin: ['Goblin', 13, 11, 4, '1d6+1', 15, 6, 'Covarde e barulhento. Ataca quem parece mais fraco.'],
  chefe: ['Dentão', 50, 12, 5, '1d10+2', 45, 25, 'Ataca quem mais machucou ele, e xinga antes.', 1],
  aranha: ['Aranha do Bosque', 18, 12, 5, '1d8+2', 18, 4, 'Espera. Aí pula em quem se afastou do grupo.'],
  fantasma: ['Alma Esquecida', 20, 13, 6, '1d8+2', 22, 0, 'Não odeia ninguém. Só quer que lembrem dela.'],
  ente: ['Velho Salgueiro', 70, 11, 6, '1d10+3', 50, 0, 'Bate devagar e forte. Para de lutar quando fica por um fio.', 1],
  guardiao: ['Guardião da Mata', 90, 13, 7, '1d10+4', 80, 0, 'Fica entre vocês e o que ele protege.', 1],
  planta: ['Boca-de-Moita', 32, 10, 6, '1d10+2', 25, 5, 'Está plantada: só alcança quem chega perto.'],
  esqueleto: ['Soldado de Osso', 22, 12, 7, '1d8+3', 20, 5, 'Cumpre a última ordem que recebeu, há trezentos anos.'],
  mimico: ['Mímico', 60, 12, 8, '2d8+4', 40, 30, 'Finge até o último segundo. Depois morde e não solta.'],
  armadura: ['Armadura Vazia', 42, 15, 8, '1d12+4', 40, 10, 'Anda sem pressa. Não tem ninguém dentro.'],
  gargula: ['Gárgula', 40, 13, 7, '1d12+3', 40, 0, 'Só se mexe quando ninguém está olhando.'],
  rei: ['O Rei Esquecido', 140, 15, 9, '2d6+4', 150, 80, 'A cada rodada pergunta: “como eu me chamo?”', 1],
  praga: ['Doutor Pluma', 84, 13, 7, '1d10+3', 90, 40, 'Mira em quem está curando os outros.', 1],
  dragao: ['Filhote de Dragão', 40, 11, 5, '1d8+2', 30, 0, 'Assustado. Espirra fogo sem querer.'],
  espantalho: ['Espantalho', 18, 10, 4, '1d8', 14, 2, 'Anda quando o dono manda. Cai quando o dono cai.'],
  troll: ['Troll da Ponte', 80, 12, 7, '1d12+3', 70, 35, 'Cobra pedágio. Quem não paga, apanha.', 1],
  lama: ['Coisa da Lama', 50, 10, 6, '1d10+2', 40, 8, 'Sobe do chão molhado e volta pra ele.'],
  verme: ['Verme da Cova', 28, 9, 5, '1d10', 22, 4, 'Cego. Vai atrás de quem faz barulho.'],
};
export const BESTAS = Object.keys(L);
export const MONSTROS = Object.fromEntries(BESTAS.map((id, n) => { const [nome, vida, defesa, ataque, dano, xp, ouro, jeito, chefe] = L[id]; return [id, { nome, vida, defesa, ataque, dano, xp, ouro, jeito, chefe: !!chefe, arte: id, n }]; }));
