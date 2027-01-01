# Sala RPG

RPG de mesa em 3D: você senta na mesa, na sua cadeira, e joga com os amigos.

**Abrir a sala:** https://juvent00.github.io/SALARPG/

**Conversar com o lobo:** https://juvent00.github.io/SALARPG/lobo.html

![O lobo sentado do outro lado da mesa, à luz de vela](capa.jpg)

## Em que pé está

- [x] Sala com a mesa, as dez cadeiras, a cadeira do mestre, a lareira e a janela com chuva
- [x] Lobo sentado: pelo fio a fio, olho que te acompanha, mão com garra, roupa costurada
- [x] Lobo que fala: boca com dente e língua, reage ao toque, ouve pelo microfone e pensa com o Bispo
- [x] Regras do banco escritas e testadas (desligadas por enquanto)
- [ ] Os outros bichos, depois que o lobo for aprovado
- [ ] Entrar na sala por código, sentar, chat e dados

## Como mexer na sala

Arrasta pra olhar em volta e abre dois dedos pra chegar perto. Os botões **Rosto**, **Mãos** e **Roupa** levam a câmera até o lobo. O botão de ajustes, no alto, troca a qualidade e mostra quantos quadros por segundo o celular está fazendo.

## O lobo que conversa

![O lobo de boca aberta, falando](capa-lobo.jpg)

Encosta nele: nariz, orelha, olho, queixo, cafuné. Toca no selo de cera pra falar, ou na pena pra escrever. Ele também obedece ordem curta: **rosna, uiva, boceja, espirra, ri, fareja, pisca, dorme**.

Pra conversar de verdade ele precisa de uma cabeça, que é o Bispo rodando no tablet. Como ligar: [bispo/LEIA.md](bispo/LEIA.md).

## Regras do banco

O arquivo `database.rules.json` já está pronto. **Ele não faz nada sozinho:** o banco continua no modo teste até alguém publicar as regras no Firebase. A hora de ligar é antes de chamar a galera, quando o jogo já tiver a entrada por código.

1. No [Firebase](https://console.firebase.google.com/), abre o projeto **salarpg**.
2. Em **Authentication**, liga o acesso **Anônimo**. As regras só deixam entrar quem tem esse crachá.
3. Em **Realtime Database**, abre a aba **Regras**.
4. Apaga o que está lá, cola o conteúdo de `database.rules.json` e aperta **Publicar**.

O que elas garantem:

- só entra na sala quem tem o código, e ninguém consegue listar as salas dos outros
- rolagem secreta, bilhete e anotação do mestre ficam numa parte separada, que o celular dos jogadores não consegue ler
- cada um só mexe no que é seu, e só o mestre dá item, pausa a mesa ou tira alguém
- quem perder a aba volta pra própria cadeira com o código de volta (tipo `LOBO-7K3F`)

`npm run regras` refaz o arquivo e roda os testes no emulador do Firebase.

## Pra quem for mexer no código

```
npm install
npm run montar     # junta src/ em js/
npm run conferir   # mexe na sala como se fosse um dedo e confere tudo
npm run conversa   # conversa com o lobo usando banco, tablet, voz e microfone de mentira
```

| Pasta | O que tem |
| --- | --- |
| `src/` | o código das duas páginas. `palco.js` é o motor que elas dividem |
| `bispo/` | o programa que roda no tablet e empresta a cabeça do Bispo pro lobo |
| `assets/` | modelos, texturas e luz, já prontos |
| `js/` | o código montado, que o site usa |
| `regras/` | de onde saem as regras do banco, e os testes delas |
| `oficina/` | os programas que esculpem o lobo e a sala |

## Créditos

- Texturas, livros, taças, tigela e lampião: [Poly Haven](https://polyhaven.com/) (CC0)
- Letras: [Grenze Gotisch](https://fonts.google.com/specimen/Grenze+Gotisch) e [Alegreya Sans](https://fonts.google.com/specimen/Alegreya+Sans) (OFL, licenças em `letras/`)
- Código de terceiros: [three.js](https://threejs.org/) e [meshoptimizer](https://github.com/zeux/meshoptimizer) (MIT)
