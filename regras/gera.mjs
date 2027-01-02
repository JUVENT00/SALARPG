// Monta o database.rules.json. As frases que se repetem viram peças aqui, pra não errar copiando.
import fs from 'node:fs';
const S = "root.child('salas').child($sala)", G = "root.child('segredos').child($sala)";
const logado = 'auth != null';
const DIAS30 = 2592000000;
// quem manda em cada jogador é o aparelho (uid) que está em donos/<jogador>
const dono = j => `${S}.child('donos').child(${j}).val() === auth.uid`;
const mestre = `${S}.child('donos').child(${S}.child('info/mestre').val()).val() === auth.uid`;
const naoBanido = `!${S}.child('banidos').child(auth.uid).exists()`;
const parada = `root.child('uso').child($sala).val() < now - ${DIAS30}`;
const diaVelho = `$dia < '' + ((now - ${DIAS30}) / 86400000)`;
const e = (...x) => x.map(v => v.includes('||') ? `(${v})` : v).join(' && ');
const ou = (...x) => x.map(v => `(${v})`).join(' || ');
const nada = { '.validate': false };
const texto = (min, max) => ({ '.validate': `newData.isString() && newData.val().length >= ${min} && newData.val().length <= ${max}` });
const num = (a, b) => ({ '.validate': `newData.isNumber() && newData.val() >= ${a} && newData.val() <= ${b}` });
const bool = { '.validate': 'newData.isBoolean()' };
const agora = { '.validate': 'newData.val() === now' };
// 'de' tem que ser um jogador que esse aparelho controla
const deMeu = { '.validate': `newData.isString() && ${dono('newData.val()')}` };
const CODIGO = '/^[A-HJ-NP-Z2-9]{5}$/', VOLTA = '/^[A-Z]{3,10}-[A-HJ-NP-Z2-9]{4}$/', BICHO = '/^[a-z0-9-]{2,20}$/', DADO = '/^d(4|6|8|10|12|20)$/', CANAL = '/^[A-Za-z0-9_-]{22,60}$/', ICONE = '/^[a-z0-9_-]{2,24}$/', MAIS = '/^(d(4|6|8|10|12|20)[.][0-9]{1,2}[.][0-9]{1,10},?){1,12}$/';
const casa = re => ({ '.validate': `newData.isString() && newData.val().matches(${re})` }), soMestre = v => ({ '.validate': e(mestre, v) });
// um item: nome, desenho, raridade e o que ele faz. `trava` impede o jogador de mudar o que o mestre deu
const item = trava => { const f = { nome: texto(1, 40), descricao: texto(0, 400), tipo: casa('/^[a-z]{2,16}$/'), raridade: num(1, 4), icone: casa(ICONE), efeito: texto(0, 200), preco: num(0, 99999), base: casa(ICONE), qtd: num(1, 99) }; if (trava) for (const k in f) f[k] = { '.validate': e(f[k]['.validate'], k === 'qtd' ? `(${mestre} || newData.val() <= data.val())` : `(${mestre} || newData.val() === data.val())`) }; return f; };
const faces = "(" + [4, 6, 8, 10, 12, 20].map(n => `(newData.child('tipo').val() === 'd${n}' && newData.child('resultado').val() <= ${n})`).join(' || ') + ")";
const inteiro = "newData.child('resultado').val() % 1 === 0 && newData.child('resultado').val() >= 1";

const rules = {
  '.read': false, '.write': false,

  // última vez que cada mesa foi usada. É o que decide se ela tá parada há 30 dias.
  uso: {
    $sala: {
      '.read': logado,
      '.write': e(logado, ou(
        e('newData.val() === now', "newData.parent().parent().child('salas').child($sala).exists()"),
        e('!newData.exists()', ou(parada, mestre)))),
      '.validate': 'newData.isNumber()'
    }
  },
  // faxina/<dia>/<sala>: lembrete de qual mesa olhar. Ninguém lista as salas de hoje, só as de 30 dias atrás pra trás.
  // <dia> é o número de dias desde 1970 (5 algarismos), por isso dá pra comparar como texto.
  faxina: {
    $dia: {
      '.read': e(logado, diaVelho),
      $sala: {
        '.write': e(logado, ou(
          e('newData.val() === true', "$dia <= '' + (now / 86400000)", "$dia > '' + (now / 86400000 - 1)", "newData.parent().parent().parent().child('salas').child($sala).exists()"),
          e('!newData.exists()', diaVelho)))
      }
    }
  },

  // o que a mesa toda vê. Só lê quem sabe o código, porque não dá pra listar as salas.
  salas: {
    $sala: {
      '.read': e(logado, naoBanido),
      '.write': e(logado, ou(
        // criar mesa: quem cria já entra como mestre
        e('!data.exists()', `$sala.matches(${CODIGO})`, "newData.child('donos').child(newData.child('info/mestre').val()).val() === auth.uid"),
        // apagar: o mestre quando quiser, ou qualquer um depois de 30 dias parada
        e('data.exists()', '!newData.exists()', ou(mestre, parada)))),
      '.validate': "newData.hasChildren(['info', 'donos', 'jogadores'])",
      info: {
        '.write': e(logado, mestre),
        '.validate': "newData.hasChildren(['nome', 'mestre', 'criadaEm'])",
        nome: texto(1, 40),
        mestre: { '.validate': "newData.isString() && newData.parent().parent().child('donos').child(newData.val()).exists()" },
        criadaEm: { '.validate': 'newData.isNumber() && (newData.val() === now || newData.val() === data.val())' },
        pausada: bool,
        $outro: nada
      },
      donos: {
        $jogador: {
          '.write': e(logado, naoBanido, ou(
            e('!data.exists()', 'newData.val() === auth.uid'),
            // voltar com o código (LOBO-7K3F): o pedido guardado bate com o código desse jogador
            e('data.exists()', 'newData.val() === auth.uid',
              `${G}.child('pedidos').child(auth.uid).child('jogador').val() === $jogador`,
              `${G}.child('pedidos').child(auth.uid).child('codigo').val() === ${G}.child('volta').child($jogador).val()`),
            e('!newData.exists()', ou('data.val() === auth.uid', mestre), `$jogador !== ${S}.child('info/mestre').val()`))),
          '.validate': 'newData.isString() && $jogador.length <= 40'
        }
      },
      banidos: { $uid: { '.write': e(logado, mestre, '$uid !== auth.uid'), '.validate': 'newData.val() === true' } },
      jogadores: {
        $jogador: {
          '.write': e(logado, ou(
            e('newData.exists()', "newData.parent().parent().child('donos').child($jogador).val() === auth.uid"),
            e('!newData.exists()', ou(dono('$jogador'), mestre)))),
          '.validate': "newData.hasChildren(['nome', 'bicho', 'entrouEm'])",
          nome: texto(2, 16),
          bicho: { '.validate': `newData.isString() && newData.val().matches(${BICHO})` },
          entrouEm: { '.validate': 'newData.isNumber() && (newData.val() === now || newData.val() === data.val())' },
          // trocou de cadeira: a antiga tem que ficar livre no mesmo passo
          cadeira: { '.validate': "newData.isNumber() && newData.parent().parent().parent().child('cadeiras').child('' + newData.val()).val() === $jogador && (!data.exists() || data.val() === newData.val() || newData.parent().parent().parent().child('cadeiras').child('' + data.val()).val() !== $jogador)" },
          $outro: nada
        }
      },
      presenca: {
        $jogador: {
          '.write': e(logado, ou(dono('$jogador'), e('!newData.exists()', mestre))),
          '.validate': "newData.hasChildren(['on', 'sinal'])",
          on: bool, sinal: agora, $outro: nada
        }
      },
      cadeiras: {
        $n: {
          '.write': e(logado, ou(
            // sentar: só em cadeira livre, com um jogador meu
            e('!data.exists()', 'newData.exists()', "newData.parent().parent().child('donos').child(newData.val()).val() === auth.uid"),
            // levantar: o próprio, ou o mestre
            e('!newData.exists()', ou(dono('data.val()'), mestre)))),
          '.validate': "$n.matches(/^[0-9]$/) && newData.isString() && '' + newData.parent().parent().child('jogadores').child(newData.val()).child('cadeira').val() === $n"
        }
      },
      chat: {
        '.indexOn': 'hora',
        $msg: {
          '.write': e(logado, naoBanido, ou('!data.exists() && newData.exists()', e('!newData.exists()', mestre))),
          '.validate': "newData.hasChildren(['de', 'texto', 'hora'])",
          de: deMeu, texto: texto(1, 300), hora: agora, $outro: nada
        }
      },
      // rolagem aberta tem resultado. Na secreta aparece só que o mestre rolou; o número vai pra segredos.
      dados: {
        '.indexOn': 'hora',
        $rolagem: {
          '.write': e(logado, naoBanido, ou('!data.exists() && newData.exists()', e('!newData.exists()', mestre))),
          '.validate': "newData.hasChildren(['de', 'tipo', 'hora']) && " + ou(
            `newData.child('secreta').val() !== true && ${inteiro} && ${faces}`,
            `newData.child('secreta').val() === true && !newData.child('resultado').exists() && ${mestre}`),
          de: deMeu, tipo: { '.validate': `newData.isString() && newData.val().matches(${DADO})` },
          resultado: num(1, 20), semente: num(0, 4294967295), secreta: bool, hora: agora,
          // o que esse dado quer dizer na partida: teste, iniciativa, golpe, habilidade, item, ou o mestre jogando por um monstro
          rotulo: texto(1, 40), soma: num(-20, 99), dif: num(0, 99), acao: casa('/^(teste|ini|atq|hab|item|mon)$/'), alvo: texto(1, 40), mais: casa(MAIS), fixo: num(-99, 999), vezes: num(1, 8), n: num(0, 999999), item: texto(1, 40), quem: soMestre('newData.isString() && newData.val().length <= 40'), $outro: nada
        }
      },
      // pedido pro mestre resolver: usar item, passar item, comprar, passar a vez. Some assim que ele resolve
      acoes: {
        $acao: {
          '.write': e(logado, naoBanido, ou('!data.exists() && newData.exists()', e('!newData.exists()', ou(mestre, dono("data.child('de').val()"))))),
          '.validate': "newData.hasChildren(['de', 'tipo', 'hora'])",
          de: deMeu, tipo: casa('/^(usar|passar|comprar|vez)$/'), item: texto(1, 40), alvo: texto(1, 40), n: num(0, 999999), hora: agora, $outro: nada
        }
      },
      // o que aconteceu de verdade na mesa: golpe, cura, prêmio, item que deslizou. Só o aparelho do mestre escreve
      lances: {
        '.indexOn': 'hora',
        $lance: {
          '.write': e(logado, mestre, '(!data.exists() || !newData.exists())'),
          '.validate': "newData.hasChildren(['tipo', 'hora'])",
          tipo: casa('/^[a-z]{2,12}$/'), de: texto(0, 40), para: texto(0, 40), dado: texto(0, 40), ok: num(0, 9), valor: num(-99999, 99999), texto: texto(0, 400), item: { nome: texto(1, 40), icone: casa(ICONE), raridade: num(1, 4), $outro: nada }, hora: agora, $outro: nada
        }
      },
      // a vida que aparece em cima do bicho, e as ajudas que ele está carregando
      vidas: {
        $jogador: {
          '.write': e(logado, ou(dono('$jogador'), mestre)),
          '.validate': "newData.hasChildren(['v', 'm'])",
          v: num(0, 99999), m: num(0, 99999), c: { '.validate': 'newData.isString() && newData.val().length <= 20' }, n: num(1, 99), e: { $k: { '.validate': '$k.matches(/^[a-z]{2,12}$/) && newData.isNumber()' } }, $outro: nada
        }
      },
      // o mestre pede um teste, mostra uma cena ou abre a loja
      teste: { '.write': e(logado, mestre), '.validate': "newData.hasChildren(['id', 'campo', 'nome', 'dif', 'para', 'hora'])", id: texto(1, 40), campo: texto(1, 24), nome: texto(1, 24), dif: num(1, 99), pra: texto(0, 160), para: texto(1, 40), perde: texto(0, 12), ganha: texto(0, 60), hora: agora, $outro: nada },
      cena: { '.write': e(logado, mestre), '.validate': "newData.hasChildren(['titulo', 'arte', 'hora'])", titulo: texto(0, 60), texto: texto(0, 1600), arte: casa(ICONE), hora: agora, $outro: nada },
      loja: { '.write': e(logado, mestre), nome: texto(0, 40), aberta: bool, itens: { $i: { ...item(false), $outro: nada } }, $outro: nada },
      // só o mestre mexe
      campos: {
        '.write': e(logado, mestre),
        $campo: {
          '.validate': "newData.hasChildren(['nome', 'tipo'])",
          nome: texto(1, 24), tipo: { '.validate': 'newData.isString() && newData.val().matches(/^(numero|texto|vida|barra|atributo|classe)$/)' }, ordem: num(0, 99), $outro: nada
        }
      },
      mapa: {
        '.write': e(logado, mestre),
        imagem: { '.validate': "newData.isString() && newData.val().matches(/^https:\\/\\//) && newData.val().length <= 600" },
        miniaturas: { $mini: { '.validate': "newData.hasChildren(['x', 'y'])", x: num(0, 1), y: num(0, 1), quem: texto(1, 40), nome: texto(1, 24), $outro: nada } },
        $outro: nada
      },
      combate: {
        '.write': e(logado, mestre),
        ativo: bool, vez: num(0, 99), fase: casa('/^(iniciativa|luta)$/'), rodada: num(0, 999), n: num(0, 999999), golpe: num(0, 9),
        fila: { $i: { quem: texto(1, 40), nome: texto(1, 24), valor: num(-20, 60), tipo: casa('/^(j|m)$/'), arte: casa(ICONE), estado: texto(1, 12), espera: bool, cor: num(0, 9), $outro: nada } },
        $outro: nada
      },
      som: { '.write': e(logado, mestre), faixa: texto(1, 24), desde: agora, volume: num(0, 1), $outro: nada },
      voz: {
        modo: { '.write': e(logado, mestre), '.validate': "newData.isString() && newData.val().matches(/^(livre|mestre|vez)$/)" },
        // quem está com a palavra pode passar ela adiante antes do tempo acabar
        vez: { '.write': e(logado, ou(mestre, e('newData.exists()', dono(`${S}.child('voz/vez').val()`)))), '.validate': `newData.isString() && ${S}.child('jogadores').child(newData.val()).exists()` },
        desde: { '.write': e(logado, ou(mestre, dono(`${S}.child('voz/vez').val()`))), ...agora },
        tempo: { '.write': e(logado, mestre), ...num(10, 600) },
        mudos: { '.write': e(logado, mestre), $jogador: { '.validate': 'newData.val() === true' } },
        // quem está com a voz ligada, e a sessão dela
        ligados: { $jogador: { '.write': e(logado, ou(e(naoBanido, dono('$jogador')), e('!newData.exists()', mestre))), s: texto(4, 16), mic: bool, hora: agora, $outro: nada } },
        // votação: qualquer um da mesa abre, uma por vez. quem fecha é o aparelho do mestre
        votacao: { '.write': e(logado, ou(mestre, e(naoBanido, 'newData.exists()', ou('!data.exists()', "data.child('fim').val() < now"), dono("newData.child('de').val()")))), '.validate': "newData.hasChildren(['id', 'tipo', 'de', 'fim'])", id: texto(4, 10), tipo: casa('/^(mudo|mestre|vez|livre)$/'), alvo: texto(1, 40), de: deMeu, fim: { '.validate': 'newData.isNumber() && newData.val() > now && newData.val() < now + 40000' }, $outro: nada },
        votos: { '.write': e(logado, mestre), $jogador: { '.write': e(logado, naoBanido, dono('$jogador')), '.validate': texto(5, 12)['.validate'] } },
        $outro: nada
      },
      $outro: nada
    }
  },

  // a linha entre o lobo e o Bispo (bispo/lobo.py). O nome do canal é um segredo de 144 bits, ninguém lista os canais,
  // e o que passa aqui já vai trancado com uma chave que o banco não conhece.
  lobo: {
    $canal: {
      '.read': e(logado, `$canal.matches(${CANAL})`),
      '.write': e(logado, `$canal.matches(${CANAL})`),
      ouve: texto(40, 12000), sinal: texto(40, 1000),
      fala: { $k: { '.validate': "$k.matches(/^k[0-9]{3}$/) && newData.isString() && newData.val().length >= 40 && newData.val().length <= 4000" } },
      $outro: nada
    }
  },

  // a parte separada. Nada aqui é lido por quem só sabe o código.
  segredos: {
    $sala: {
      '.write': e(logado, '!newData.exists()', ou(mestre, parada)),
      // código de volta de cada um: o dono vê o seu; o mestre vê todos, pra socorrer quem perdeu
      volta: {
        '.read': e(logado, mestre),
        $jogador: {
          '.read': e(logado, dono('$jogador')),
          '.write': e(logado, dono('$jogador'), 'newData.exists()'),
          '.validate': `newData.isString() && newData.val().matches(${VOLTA})`
        }
      },
      // tentativa de voltar: uma a cada 3 segundos por aparelho, pra ninguém ficar chutando código
      pedidos: {
        $uid: {
          '.write': e(logado, '$uid === auth.uid', "(!data.exists() || data.child('hora').val() < now - 3000)"),
          '.validate': "newData.hasChildren(['jogador', 'codigo', 'hora'])",
          jogador: texto(1, 40), codigo: { '.validate': `newData.isString() && newData.val().matches(${VOLTA})` }, hora: agora, $outro: nada
        }
      },
      rolagens: {
        '.read': e(logado, mestre),
        $rolagem: {
          '.write': e(logado, mestre),
          '.validate': "newData.hasChildren(['tipo', 'resultado', 'hora']) && " + `${inteiro} && ${faces}`,
          tipo: { '.validate': `newData.isString() && newData.val().matches(${DADO})` }, resultado: num(1, 20), hora: agora, $outro: nada
        }
      },
      bilhetes: {
        '.read': e(logado, mestre),
        $bilhete: {
          '.write': e(logado, naoBanido, ou('!data.exists() && newData.exists()', mestre)),
          '.validate': "newData.hasChildren(['de', 'texto', 'hora'])",
          de: { '.validate': `newData.isString() && ${ou(dono('newData.val()'), 'newData.val() === data.val()')}` },
          texto: { '.validate': "newData.isString() && newData.val().length >= 1 && newData.val().length <= 500 && (!data.exists() || newData.val() === data.val())" },
          hora: { '.validate': 'newData.val() === now || newData.val() === data.val()' },
          lido: bool, $outro: nada
        }
      },
      anotacoes: {
        '.read': e(logado, mestre), '.write': e(logado, mestre),
        $nota: { '.validate': "newData.hasChildren(['texto', 'hora'])", titulo: texto(0, 60), texto: texto(0, 8000), hora: { '.validate': 'newData.isNumber()' }, $outro: nada }
      },
      monstros: {
        '.read': e(logado, mestre), '.write': e(logado, mestre),
        $monstro: { '.validate': "newData.hasChildren(['nome'])", nome: texto(1, 40), vida: num(-9999, 99999), vidaMax: num(0, 99999), nota: texto(0, 2000), defesa: num(0, 99), ataque: num(-20, 99), dano: texto(0, 16), golpes: num(1, 9), xp: num(0, 99999), ouro: num(0, 99999), arte: casa(ICONE), jeito: texto(0, 300), $outro: nada }
      },
      // em que aventura e em que cena o mestre está
      aventura: { '.read': e(logado, mestre), '.write': e(logado, mestre), id: texto(1, 24), cena: num(0, 99), feito: { $k: bool }, $outro: nada },
      // cada um vê a própria ficha; o mestre vê e edita todas
      fichas: {
        '.read': e(logado, mestre),
        $jogador: {
          '.read': e(logado, dono('$jogador')),
          '.write': e(logado, ou(dono('$jogador'), mestre)),
          valores: { $campo: { '.validate': '(newData.isString() && newData.val().length <= 600) || newData.isNumber()' } },
          inventario: {
            $item: {
              // item novo só o mestre dá; o jogador pode jogar fora
              '.validate': `${ou(mestre, 'data.exists()')} && newData.hasChildren(['nome'])`,
              ...item(true), equipado: bool, hora: { '.validate': 'newData.isNumber()' }, $outro: nada
            }
          },
          // o mestre já entregou os itens de começo?
          kit: soMestre('newData.isBoolean()'),
          $outro: nada
        }
      },
      // recados do WebRTC (voz): só quem recebe lê
      sinais: {
        $para: {
          '.read': e(logado, dono('$para')), '.write': e(logado, dono('$para'), '!newData.exists()'),
          $de: {
            '.write': e(logado, naoBanido, ou(dono('$de'), e('!newData.exists()', dono('$para')))),
            $i: { '.write': e(logado, dono('$para'), '!newData.exists()'), '.validate': "newData.hasChildren(['t', 'd']) ", t: texto(1, 12), d: texto(1, 12000), $outro: nada }
          }
        }
      },
      $outro: nada
    }
  }
};
fs.writeFileSync(new URL('../database.rules.json', import.meta.url), JSON.stringify({ rules }, null, 2) + '\n');
console.log('database.rules.json', fs.statSync(new URL('../database.rules.json', import.meta.url)).size, 'bytes');
