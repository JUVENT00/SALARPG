# Sala RPG

RPG de mesa em 3D: cada um abre no seu celular, escolhe um bicho, senta numa cadeira e joga junto. A história sai da cabeça do mestre.

**Jogar:** https://juvent00.github.io/SALARPG/

![A mesa vista da cabeceira do mestre, com dez bichos sentados e um D20 mostrando 20](capa.jpg)

## Como jogar

1. Toca em **Jogar** e depois em **Criar mesa**. Quem cria é o mestre.
2. Passa o código de 5 letras pra galera, ou aperta **Chamar** e manda o link no grupo.
3. Cada um escolhe o bicho, põe o nome, aceita os termos e toca numa cadeira livre.
4. Cada um escolhe a classe. A ficha e os primeiros itens vêm prontos.
5. O mestre toca em **Painel do mestre**, escolhe uma aventura e vai lendo. O painel diz o que ler, que teste pedir e o que acontece depois.
6. Na mesa: arrasta pra olhar em volta, toca num dado pra jogar e escreve embaixo pra conversar.

Pra falar, cada um toca no botão redondo do microfone e entra na voz. Se a voz de alguém não chegar, essa pessoa abre o [teste da voz](https://juvent00.github.io/SALARPG/voz.html), que confere a internet e o microfone.

Nunca mestrou? Começa por **O Barril que Ronca**: dura mais ou menos 1 hora e foi feita pra isso.

Fechou o jogo? É só abrir de novo: você volta pra mesma cadeira. Trocou de celular? O **código de volta** (tipo `LOBO-7K3F`, aparece tocando no nome da mesa) devolve o seu lugar.

## Em que pé está

- [x] Sala com a mesa, as cadeiras entalhadas, a lareira, as velas e a chuva na janela
- [x] 13 bichos pra escolher e o mestre encapuzado, todos sentados e leves
- [x] Mesa por código, com até 10 jogadores e o mestre
- [x] Dados 3D de verdade (D4, D6, D8, D10, D12 e D20), com o mesmo número em todas as telas
- [x] Conversa por escrito, com o balão em cima de quem falou
- [x] Mesa salva: cadeira guardada, código de volta, névoa quando o mestre cai, e reconexão sozinha
- [x] Ficha com 6 classes, vida em cima do bicho e teste direto da ficha; o mestre põe, tira e troca o nome dos campos
- [x] 58 itens com desenho próprio, mochila, equipar, usar, passar pra alguém, carta deslizando na mesa e loja do mercador
- [x] 3 aventuras prontas (1 hora, 2 horas e 3 a 4 horas), com texto pra ler, testes, segredos, tesouro e dica pra quem travar
- [x] Combate com iniciativa, fila de vez, golpe automático, vida do monstro escondida, bicho caído na mesa, experiência e ouro
- [x] Voz direta entre os aparelhos: segurar pra falar, volume de cada um, o mestre cala e solta, três modos e votação
- [ ] Bilhete secreto, rolagem secreta, mapa e trilha sonora

## Antes de chamar a galera: ligar as regras do banco

Hoje o banco está no **modo teste**: qualquer pessoa que ache o endereço consegue ler e apagar. O modo teste vence sozinho no fim de janeiro de 2027, e aí o jogo para de salvar até as regras serem ligadas.

1. Abre a parte de [login do Firebase](https://console.firebase.google.com/project/salarpg/authentication/providers) (menu **Authentication**, aba do método de login) e liga o acesso **Anônimo**. As regras só deixam entrar quem tem esse crachá.
2. Abre o [`database.rules.json`](database.rules.json), toca nos três pontinhos logo em cima do código e em **Copy**. No computador é o botão de copiar, no mesmo lugar.
3. Abre as [regras do banco](https://console.firebase.google.com/project/salarpg/database/salarpg-default-rtdb/rules) (menu **Realtime Database**, aba **Regras**), apaga o que está lá, cola e aperta **Publicar**.
4. Abre o jogo, cria uma mesa e toca no nome dela. Se o papel ainda falar em **modo teste**, as regras não entraram: refaz o passo 3. Se a mesa nem abrir, o jogo diz qual passo faltou.

Mesa criada antes disso continua valendo.

O que elas garantem:

- só entra na sala quem tem o código, e ninguém consegue listar as salas dos outros
- cada um só mexe no que é seu, e só o mestre tira alguém ou apaga a mesa
- a ficha só é lida pelo dono e pelo mestre, e a vida do monstro só pelo mestre
- ninguém inventa item nem mexe na vida dos outros: o pedido vai pro aparelho do mestre, que confere e grava
- rolagem secreta, bilhete e anotação do mestre ficam numa parte separada, que o celular dos jogadores não consegue ler
- código de volta: uma tentativa a cada 3 segundos por aparelho, pra ninguém ficar chutando

## O lobo que conversa

O lobo detalhado, com pelo fio a fio, mora numa página só dele: https://juvent00.github.io/SALARPG/lobo.html

Encosta nele, toca no selo de cera pra falar ou na pena pra escrever. Pra conversar de verdade ele precisa do Bispo rodando no tablet: [bispo/LEIA.md](bispo/LEIA.md).

## Pra quem for mexer no código

```
npm install
npm run montar     # junta src/ em js/
npm run dados      # joga centenas de dados e confere se o número sorteado fica pra cima
npm run rede       # cria mesa, senta, cai e volta com vários aparelhos de mentira (precisa do emulador)
npm run conferir   # joga no navegador com vários celulares ao mesmo tempo (precisa do emulador)
npm run partida    # joga uma partida inteira: ficha, item, loja, teste e combate até o fim (precisa do emulador)
npm run mestre     # o resto do que o mestre precisa: derrota, bomba, gente que chega e sai no meio, aventura até o fim
npm run abas       # o mesmo jogo aberto em duas abas: uma sai, e nada conta em dobro
npm run voz        # liga a voz de verdade entre quatro aparelhos, com microfone de mentira
npm run sistema    # confere as contas do jogo e joga milhares de brigas de mentira pra medir a dificuldade
npm run conversa   # testa a página do lobo
npm run regras     # refaz as regras do banco e testa no emulador
```

O emulador é o do Firebase: `java -jar firebase-database-emulator.jar --host 127.0.0.1 --port 9000`. Pra abrir o jogo usando ele, põe `?banco=127.0.0.1:9000` no endereço local.

| Pasta | O que tem |
| --- | --- |
| `src/rpg/` | o jogo: telas (`jogo.js`), rede (`rede.js`), dados (`dados.js`), bichos, sala, câmera e sons |
| `src/rpg/sistema.js`, `catalogo.js`, `monstros.js`, `aventuras.js` | as regras, os itens, os monstros e as histórias. Dá pra mudar o jogo mexendo só aqui |
| `src/rpg/partida.js`, `hud.js`, `ficha.js`, `mestre.js` | a partida: o que vai pro banco, o que aparece na tela, a ficha e o painel do mestre |
| `src/` | as peças que o jogo divide com a página do lobo |
| `assets/rpg/` | a sala leve e os bichos, já prontos |
| `js/` | o código montado, que o site usa |
| `regras/` e `testes/` | de onde saem as regras do banco, e todos os testes |
| `oficina/` | os programas que preparam os modelos, a luz, o papel e os retratos |
| `bispo/` | o programa que roda no tablet e empresta a cabeça do Bispo pro lobo |

## Créditos

Os bichos, os itens e os monstros são modelos da comunidade do Sketchfab, com licença CC BY 4.0, modificados pro jogo. A lista com o nome de cada autor está em [CREDITOS.md](CREDITOS.md) e dentro do jogo, no botão de ajustes.
