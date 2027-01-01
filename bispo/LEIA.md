# O Bispo na cabeça do lobo

O `lobo.py` roda no tablet, do lado do `bot.py`, e faz o lobo da página [lobo.html](https://juvent00.github.io/SALARPG/lobo.html) pensar com o mesmo cérebro e a mesma memória do Bispo. É mais uma boca pra mesma cabeça: o que você fala com o lobo, ele lembra no Telegram, e o contrário também.

```
você fala → o celular escreve → Firebase → tablet → Bispo pensa → Firebase → o lobo fala
```

Não precisa de VPN, nem de abrir porta no tablet, nem de cartão.

## Instalar no tablet

Dentro da pasta do Bispo (`/root/bispo`):

1. Baixa o arquivo:
   `curl -fsSLO https://raw.githubusercontent.com/JUVENT00/SALARPG/main/bispo/lobo.py`
2. No `.env`, põe o endereço do banco: `LOBO_BANCO=https://SEU-PROJETO-default-rtdb.firebaseio.com`. Se as regras do banco estiverem ligadas, põe também `LOBO_CHAVE_WEB=` com a `apiKey` do projeto.
3. Confere: `python3 lobo.py teste`. Tem que sair `banco: ok`, `cérebro: ok` e `memória: ok`.
4. No `iniciar.sh`, embaixo de onde liga o bot, manda o vigia cuidar dele também:
   ```
   manter lobo python3 -u lobo.py 9>&- &
   D=$!
   ```
   e põe `$D` na lista do `kill`, no fim do arquivo.
5. Reinicia o vigia. Na primeira vez o Bispo cria a chave e manda o link do lobo no Telegram.

Abre o link **no Chrome** do celular. Ele fica guardado: depois é só abrir a página.

## Comandos

| Comando | O que faz |
| --- | --- |
| `python3 lobo.py teste` | confere banco, cérebro e memória |
| `python3 lobo.py link` | manda o link de novo |
| `python3 lobo.py novo` | troca a chave. Os links antigos param de funcionar |

## Segurança

- **O link é uma chave.** Quem tiver ele conversa com o Bispo e com a memória dele. Não manda pra ninguém.
- Cada recado sai trancado do celular e do tablet (HMAC-SHA256). Quem olhar o banco só vê letra embaralhada, e recado escrito por estranho é ignorado.
- A chave fica no `.env.lobo`, que o `.gitignore` do Bispo já deixa de fora do backup.
- O microfone é do navegador: quem transforma a sua voz em texto é o Google, igual no teclado do celular.

## Testar

`BISPO=/root/bispo python3 testa_lobo.py` roda com banco e cérebro de mentira e não encosta na memória de verdade.
