# Sala RPG

RPG de mesa em 3D: cada um abre no seu celular, escolhe um bicho, senta numa cadeira e joga junto. A história sai da cabeça do mestre.

**Jogar:** https://juvent00.github.io/SALARPG/

![A mesa vista da cabeceira do mestre, com dez bichos sentados e um D20 mostrando 20](capa.jpg)

## Como jogar

1. Toca em **Jogar** e depois em **Criar mesa**. Quem cria é o mestre.
2. Passa o código de 5 letras pra galera, ou aperta **Chamar** e manda o link no grupo.
3. Cada um escolhe o bicho, põe o nome, aceita os termos e toca numa cadeira livre.
4. Na mesa: arrasta pra olhar em volta, toca num dado pra jogar e escreve embaixo pra conversar.

Fechou o jogo? É só abrir de novo: você volta pra mesma cadeira. Trocou de celular? O **código de volta** (tipo `LOBO-7K3F`, aparece tocando no nome da mesa) devolve o seu lugar.

## Em que pé está

- [x] Sala com a mesa, as cadeiras entalhadas, a lareira, as velas e a chuva na janela
- [x] 13 bichos pra escolher e o mestre encapuzado, todos sentados e leves
- [x] Mesa por código, com até 10 jogadores e o mestre
- [x] Dados 3D de verdade (D4, D6, D8, D10, D12 e D20), com o mesmo número em todas as telas
- [x] Conversa por escrito, com o balão em cima de quem falou
- [x] Mesa salva: cadeira guardada, código de volta, névoa quando o mestre cai, e reconexão sozinha
- [ ] Voz, com segurar pra falar e controles do mestre (Versão 2)
- [ ] Ficha livre, bilhete secreto e itens (Versão 3)
- [ ] Mapa, iniciativa, ficha de monstro, rolagem secreta e trilha sonora (Versão 4)

## Antes de chamar a galera: ligar as regras do banco

Hoje o banco está no **modo teste**: qualquer pessoa que ache o endereço consegue ler e apagar. O modo teste vence sozinho no fim de janeiro de 2027, e aí o jogo para de salvar até as regras serem ligadas.

1. No [Firebase](https://console.firebase.google.com/), abre o projeto **salarpg**.
2. Em **Authentication**, liga o acesso **Anônimo**. As regras só deixam entrar quem tem esse crachá.
3. Em **Realtime Database**, abre a aba **Regras**.
4. Apaga o que está lá, cola o conteúdo de [`database.rules.json`](database.rules.json) e aperta **Publicar**.

O jogo percebe sozinho que as regras ligaram. Mesa criada antes disso continua valendo.

O que elas garantem:

- só entra na sala quem tem o código, e ninguém consegue listar as salas dos outros
- cada um só mexe no que é seu, e só o mestre tira alguém ou apaga a mesa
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
npm run conversa   # testa a página do lobo
npm run regras     # refaz as regras do banco e testa no emulador
```

O emulador é o do Firebase: `java -jar firebase-database-emulator.jar --host 127.0.0.1 --port 9000`. Pra abrir o jogo usando ele, põe `?banco=127.0.0.1:9000` no endereço local.

| Pasta | O que tem |
| --- | --- |
| `src/rpg/` | o jogo: telas (`jogo.js`), rede (`rede.js`), dados (`dados.js`), bichos, sala, câmera e sons |
| `src/` | as peças que o jogo divide com a página do lobo |
| `assets/rpg/` | a sala leve e os bichos, já prontos |
| `js/` | o código montado, que o site usa |
| `regras/` e `testes/` | de onde saem as regras do banco, e todos os testes |
| `oficina/` | os programas que preparam os modelos, a luz, o papel e os retratos |
| `bispo/` | o programa que roda no tablet e empresta a cabeça do Bispo pro lobo |

## Créditos

Os bichos são modelos da comunidade do Sketchfab, com licença CC BY 4.0, modificados pra sentar na mesa. A lista com o nome de cada autor está em [CREDITOS.md](CREDITOS.md) e dentro do jogo, no botão de ajustes.
