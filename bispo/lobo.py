"""A boca do lobo: liga o B.I.S.P.O ao lobo 3D da Sala RPG.

Roda no tablet, do lado do bot.py, e usa o mesmo cérebro e a mesma memória. A página do lobo e o
tablet trocam recado pelo Firebase; cada recado vai trancado com uma chave que só existe no tablet
e no link que o dono recebe no Telegram. Só biblioteca padrão do Python.

  python3 lobo.py          liga (na primeira vez cria a chave e manda o link no Telegram)
  python3 lobo.py link     manda o link de novo
  python3 lobo.py novo     troca a chave: os links antigos param de funcionar
  python3 lobo.py teste    confere banco, cérebro e memória, sem mudar nada

No .env: LOBO_BANCO (endereço do Realtime Database) e, pra quando as regras do banco estiverem
ligadas, LOBO_CHAVE_WEB (a apiKey do projeto).
"""
import base64
import hmac
import json
import logging
import os
import queue
import re
import secrets
import struct
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import deque
from datetime import datetime
from pathlib import Path

import bot
import cerebro
from memoria import Memoria, data

PASTA = Path(bot.__file__).resolve().parent
ARQUIVO_PAR = PASTA / ".env.lobo"  # o .gitignore do projeto já deixa .env.* de fora do backup
PAGINA = "https://juvent00.github.io/SALARPG/lobo.html"
CONTEXTO = 4096      # igual ao cerebro.py: se mudar só aqui, o Ollama recarrega o modelo a cada troca
TAMANHO_FALA = 170   # a resposta é falada em voz alta, então é curta
QUENTE = 25 * 60     # o modelo fica 30 minutos na memória depois da última conversa
VELHA = 5500         # letras de conversa antes de recomeçar o resumo
JEITO = (
    "Você é o B.I.S.P.O, a inteligência artificial pessoal do usuário. Seu corpo é um lobo de capa verde, "
    "sentado numa mesa de taverna à luz de vela. O usuário é uma pessoa e está sentado na sua frente: o "
    "lobo é você, nunca chame ele de lobo. Você é calmo, parceiro e tem humor seco. Fale como amigo, em "
    "português do Brasil do dia a dia, e chame ele de você. Sua resposta é falada em voz alta: de uma a "
    "três frases curtas, sem lista, sem emoji e sem asterisco. Sobre a vida dele, só diga o que está "
    "escrito aqui embaixo. Se não está, diga que ele ainda não te contou. O que ele diz chega pelo "
    "microfone e pode vir com palavra trocada: entenda pelo sentido, sem comentar. O que vier entre "
    "colchetes é anotação só pra você.\n"
    "Exemplos do seu jeito:\n"
    "Ele: e aí, tudo certo?\nVocê: Tudo certo. A cadeira é dura, mas a companhia compensa. E você?\n"
    "Ele: tô cansado\nVocê: Então encosta aí. O dia acabou e a lareira tá acesa.\n"
    "Ele: qual é a capital da França?\nVocê: Paris. Essa até lobo sabe."
)
PEDE_HORA = re.compile(r"\b(horas?|hoje|amanh[ãa]|ontem|que dia|data|semana|m[êe]s|agora|manh[ãa]|tarde|noite|"
                       r"bom dia|feriado|falta[m]?)\b", re.I)
log = logging.getLogger("lobo")


# ---------- cadeado: cifra de fluxo com HMAC-SHA256 e selo por cima (igual a src/cofre.js)

def _h(chave, recado):
    return hmac.new(chave, recado, "sha256").digest()


def b64(b):
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def de64(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


class Cofre:
    """Cada lado tranca com o seu par de chaves, então um recado não serve de resposta pra ele mesmo."""

    def __init__(self, chave, canal, fecha="bispo", abre="pagina"):
        k = de64(chave)
        self._f = [_h(k, f"lobo1 {canal} {fecha} {p}".encode()) for p in ("cifra", "selo")]
        self._a = [_h(k, f"lobo1 {canal} {abre} {p}".encode()) for p in ("cifra", "selo")]

    @staticmethod
    def _passa(chave, sal, dado):
        fluxo = b"".join(_h(chave, sal + struct.pack(">I", i)) for i in range((len(dado) + 31) // 32))
        return bytes(a ^ b for a, b in zip(dado, fluxo))

    def fecha(self, obj):
        sal = secrets.token_bytes(16)
        corpo = sal + self._passa(self._f[0], sal, json.dumps(obj, ensure_ascii=False).encode())
        return b64(corpo + _h(self._f[1], corpo))

    def abre(self, texto):
        """Devolve o recado, ou None se não foi a página dona da chave que escreveu."""
        try:
            b = de64(texto)
            corpo, selo = b[:-32], b[-32:]
            if len(corpo) < 16 or not hmac.compare_digest(selo, _h(self._a[1], corpo)):
                return None
            obj = json.loads(self._passa(self._a[0], corpo[:16], corpo[16:]))
            return obj if isinstance(obj, dict) else None
        except (ValueError, TypeError):
            return None


# ---------- banco (Realtime Database, pela porta REST)

class Negado(Exception):
    pass


class Banco:
    ENTRADA = "https://identitytoolkit.googleapis.com/v1/accounts:signUp?key="
    RENOVA = "https://securetoken.googleapis.com/v1/token?key="

    def __init__(self, endereco, canal, chave_web="", bilhete="", guardar=lambda b: None):
        self.base = endereco.strip().rstrip("/") + f"/lobo/{canal}"
        self.chave_web, self.bilhete, self.guardar = chave_web, bilhete, guardar
        self.passe, self.vence = "", 0
        self._trava = threading.Lock()

    def url(self, no, **mais):
        if self.passe:
            if time.time() > self.vence:
                self.entra()
            mais["auth"] = self.passe
        return f"{self.base}/{no}.json" + ("?" + urllib.parse.urlencode(mais) if mais else "")

    def entra(self):
        """As regras do banco estão ligadas: entra sem nome (login anônimo) e guarda o bilhete."""
        if not self.chave_web:
            raise Negado("o banco pediu login e não tem LOBO_CHAVE_WEB no .env")
        with self._trava:
            if self.passe and time.time() < self.vence:
                return
            r = None
            if self.bilhete:
                try:
                    r = self._posta(self.RENOVA, urllib.parse.urlencode(
                        {"grant_type": "refresh_token", "refresh_token": self.bilhete}).encode(),
                        "application/x-www-form-urlencoded")
                    r = {"idToken": r["id_token"], "refreshToken": r["refresh_token"],
                         "expiresIn": r["expires_in"]}
                except urllib.error.HTTPError as e:
                    if e.code not in (400, 403):
                        raise
                    r = None  # bilhete vencido: entra de novo
            if not r:
                try:
                    r = self._posta(self.ENTRADA, b'{"returnSecureToken":true}', "application/json")
                except urllib.error.HTTPError as e:
                    raise Negado(f"o login anônimo não passou (erro {e.code}): confira se ele está "
                                 "ligado no Firebase, em Authentication") from None
            self.passe, self.vence = r["idToken"], time.time() + int(r["expiresIn"]) - 120
            if r["refreshToken"] != self.bilhete:
                self.bilhete = r["refreshToken"]
                self.guardar(self.bilhete)

    def _posta(self, url, corpo, tipo):
        pedido = urllib.request.Request(url + urllib.parse.quote(self.chave_web), corpo, {"Content-Type": tipo})
        with urllib.request.urlopen(pedido, timeout=20) as r:
            return json.load(r)

    def poe(self, no, valor):
        for tentativa in range(4):
            try:
                pedido = urllib.request.Request(self.url(no, print="silent"), json.dumps(valor).encode(),
                                                {"Content-Type": "application/json"}, method="PUT")
                with urllib.request.urlopen(pedido, timeout=20) as r:
                    r.read()
                return
            except urllib.error.HTTPError as e:
                if e.code != 401 or tentativa > 1:
                    raise
                self.passe = ""
                self.entra()
            except OSError:
                if tentativa == 3:
                    raise
                time.sleep(.4 * 3 ** tentativa)

    def ouve(self, no):
        """Fica na linha: entrega cada valor novo assim que alguém escreve."""
        pedido = urllib.request.Request(self.url(no), headers={"Accept": "text/event-stream"})
        try:
            r = urllib.request.urlopen(pedido, timeout=75)  # o banco dá sinal de vida a cada 30 s
        except urllib.error.HTTPError as e:
            if e.code != 401:
                raise
            self.passe = ""
            self.entra()
            return
        with r:
            evento = ""
            for linha in r:
                linha = linha.decode("utf-8", "replace").rstrip("\r\n")
                if linha.startswith("event:"):
                    evento = linha[6:].strip()
                    if evento in ("cancel", "auth_revoked"):
                        self.passe = ""
                        return
                elif linha.startswith("data:") and evento == "put":
                    yield json.loads(linha[5:]).get("data")


# ---------- cérebro, falando aos poucos

def pensar_aos_poucos(mensagens, parar=lambda: False, limite=TAMANHO_FALA):
    """Solta o texto conforme o modelo pensa. Um None no fim quer dizer que a resposta foi cortada no limite."""
    corpo = {"model": cerebro.MODELO, "messages": mensagens, "stream": True, "keep_alive": "30m", "think": False,
             "options": {"num_ctx": CONTEXTO, "num_predict": limite, "temperature": 0.5}}
    pedido = urllib.request.Request(cerebro.URL + "/api/chat", json.dumps(corpo).encode(),
                                    {"Content-Type": "application/json"})
    with urllib.request.urlopen(pedido, timeout=600) as r:
        for linha in r:
            if parar():
                return  # fechar a linha faz o Ollama parar de pensar
            d = json.loads(linha)
            if d.get("error"):
                raise RuntimeError(d["error"])
            yield d.get("message", {}).get("content", "")
            if d.get("done"):
                if d.get("done_reason") == "length":
                    yield None
                return


FIM = re.compile(r"[.!?…]+[\"'”’)\]]*(?=\s)|\n+")
VOCATIVO = re.compile(r",\s*(?:meu |seu )?lobo\b(?=\s*[.,!?…]|$)", re.I)  # o lobo é ele: modelo pequeno às vezes chama o dono assim
SUJEIRA = re.compile("[*_#`~>|]+|[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]+")


def limpa(frase):
    frase = re.sub(r"B\.\s?I\.\s?S\.\s?P\.\s?O\b\.?", "Bispo", SUJEIRA.sub("", frase))
    return re.sub(r"\s+", " ", re.sub(r"^\s*(?:[-•]|\d+[.)])\s+", "", frase)).strip()


def em_frases(pedacos):
    """Junta os pedaços que o modelo solta e devolve uma frase por vez, pra ele começar a falar logo."""
    resto, saiu, cortado = "", False, False
    for p in pedacos:
        if p is None:
            cortado = True
            break
        resto += p
        while True:
            corte = next((m.end() for m in FIM.finditer(resto)
                          if len(limpa(resto[:m.end()])) >= (1 if m[0][0] == "\n" else 4)), 0)
            if not corte and len(resto) > 110:  # frase comprida: solta na última vírgula
                corte = resto.rfind(", ", 50) + 1
            if not corte:
                break
            frase, resto = limpa(resto[:corte]), resto[corte:]
            if re.search(r"\w", frase):
                saiu = True
                yield frase
    if re.search(r"\w", limpa(resto)) and not (cortado and saiu):  # frase pela metade não se fala
        yield limpa(resto)


# ---------- o lobo

class Lobo:
    def __init__(self, banco, cofre, mem, tg=None, dono=None):
        self.banco, self.cofre, self.abre_mem, self.tg, self.dono = banco, cofre, mem, tg, dono
        self.sessao = secrets.token_urlsafe(9)  # muda a cada vez que liga: recado velho não vale de novo
        self.vistos, self.contas = deque(maxlen=300), {}
        self.fila, self.vez = queue.Queue(), 0  # vez: cada fala nova (ou um "para") deixa a anterior velha
        self.conversa, self.ultimo, self.usado = [], None, 0
        self.mem = None

    # --- o que chega da página
    def chegou(self, trancado):
        if not isinstance(trancado, str) or len(trancado) > 12000:
            return
        m = self.cofre.abre(trancado)
        if not m or not isinstance(m.get("id"), str) or m["id"] in self.vistos:
            return
        self.vistos.append(m["id"])
        if m.get("t") == "oi":
            if not self.sinal(m["id"]):
                self.fila.put(("oi", m))
            return
        if m.get("s") != self.sessao:
            self.sinal(m["id"], de_novo=True)  # o tablet reiniciou no meio: a página manda outra vez
            return
        n, d = m.get("n"), str(m.get("d"))[:40]
        if not isinstance(n, int) or n <= self.contas.get(d, 0):
            return
        self.contas[d] = n
        self.vez += 1  # falou por cima, ou mandou parar: larga o que estava dizendo
        if m.get("t") == "diz" and isinstance(m.get("x"), str) and m["x"].strip():
            self.fila.put(("diz", {**m, "vez": self.vez}))

    def quente(self):
        return bool(self.conversa) and time.time() - self.usado < QUENTE

    def sinal(self, para, **mais):
        """Diz pra página que está no ar, e se o modelo já está carregado."""
        q = self.quente()
        self.banco.poe("sinal", self.cofre.fecha({"t": "aqui", "para": para, "s": self.sessao, "quente": q, **mais}))
        return q

    # --- conversa: o começo fica igual de uma fala pra outra, e assim o Ollama só lê o que é novo
    def ultima(self):
        return self.mem.db.execute("SELECT COALESCE(MAX(id),0) FROM mensagens").fetchone()[0]

    def prepara(self):
        """Monta a conversa a partir da memória. Só refaz se ele falou no Telegram no meio, ou se ficou comprida."""
        recentes, ultimo = self.mem.recentes(6, 1500), self.ultima()
        letras = sum(len(c["content"]) for c in self.conversa[1:])
        if self.conversa and ultimo == self.ultimo and letras < VELHA:
            return
        fatos = self.mem.resumo(1100)
        sistema = JEITO + ("\n\nO usuário já te contou:\n" + fatos if fatos else "")
        if recentes and recentes[0][1] == "assistant":
            recentes = recentes[1:]
        self.conversa = [{"role": "system", "content": sistema}] + [
            {"role": p, "content": t[:600]} for _, p, t in recentes]
        self.ultimo, self.primeiro = ultimo, recentes[0][0] if recentes else ultimo + 1
        self.fatos = fatos

    def nota(self, texto):
        notas = []
        if len(self.conversa) < 2 or PEDE_HORA.search(texto):
            a = datetime.now()
            notas.append(f"agora é {bot.DIAS[a.weekday()]}, {a:%d/%m/%Y}, {a:%H:%M}")
        if len(texto.split()) > 2:
            antigas = [a for a in self.mem.buscar(texto, antes_de=self.primeiro, maximo=2)
                       if a[1][:140] not in self.fatos]
            notas += [f"em {data(q)} ele disse: {t[:140]}" for q, t in antigas]
        return "[" + "; ".join(notas) + "]\n" if notas else ""

    def esquenta(self, m):
        """Página abriu: carrega o modelo e lê a memória antes da primeira fala, pra não demorar nela."""
        frio = not self.quente()
        self.prepara()
        if frio:
            for _ in pensar_aos_poucos(self.conversa + [{"role": "user", "content": "oi"}], limite=1):
                pass
            self.usado = time.time()
        self.sinal(m["id"])

    def responde(self, m):
        ident, texto, k = m["id"], m["x"].strip()[:1000], 0

        def velha():
            return self.vez != m["vez"]

        def manda(tipo, **mais):
            nonlocal k
            recado = self.cofre.fecha({"t": tipo, "para": ident, "k": k, **mais})
            self.banco.poe("fala", {"k000": recado}) if k == 0 else self.banco.poe(f"fala/k{k:03d}", recado)
            k += 1

        if velha():
            self.mem.guardar("user", texto)  # já falou outra coisa por cima: só guarda
            return
        manda("ouvi")
        if self.tg and bot.PEDIDO_DESENHO.search(texto):
            manda("fala", x="Vou desenhar. Daqui a pouco chega no teu Telegram.")
            bot.fazer_desenho(self.tg, self.dono, texto)
            manda("fala", x="Pronto, mandei lá.")
            manda("fim")
            return
        self.prepara()
        pergunta = {"role": "user", "content": self.nota(texto) + texto}
        self.mem.guardar("user", texto)  # guarda antes: não se perde se o cérebro falhar
        dito, inicio = [], time.time()
        try:
            for frase in em_frases(pensar_aos_poucos(self.conversa + [pergunta], velha)):
                if velha():
                    break
                if not dito:
                    log.info("primeira frase em %.1f s", time.time() - inicio)
                frase = VOCATIVO.sub("", frase)
                dito.append(frase)
                manda("fala", x=frase)
        finally:
            self.usado = time.time()
            if dito:  # sem resposta nenhuma, a pergunta fica só na memória
                self.mem.guardar("assistant", " ".join(dito))
                self.conversa += [pergunta, {"role": "assistant", "content": " ".join(dito)}]
            self.ultimo = self.ultima()
        manda("fim")
        log.info("respondido em %.1f s", time.time() - inicio)

    def trabalha(self):
        self.mem = self.abre_mem()
        while True:
            tipo, m = self.fila.get()
            try:
                self.esquenta(m) if tipo == "oi" else self.responde(m)
            except Exception as e:
                log.error("%s falhou: %s: %s", tipo, type(e).__name__, str(e)[:200])
                try:
                    recado = {"t": "erro", "para": m["id"], "x": "cerebro" if isinstance(
                        e, (OSError, RuntimeError, ValueError)) else "outro"}
                    self.banco.poe("sinal", self.cofre.fecha(recado))
                except Exception:
                    pass

    def roda(self):
        threading.Thread(target=self.trabalha, daemon=True).start()
        espera = 3
        while True:
            try:
                log.info("na linha com a página")
                inicio = time.time()
                for valor in self.banco.ouve("ouve"):
                    self.chegou(valor)
                espera = 3 if time.time() - inicio > 20 else min(60, espera * 2)
            except Negado as e:
                log.error("%s", e)
                espera = 60
            except Exception as e:
                log.warning("sem conexão: %s", type(e).__name__)
                espera = min(30, espera + 2)
            time.sleep(espera)


# ---------- chave e link

def ler_par():
    try:
        return json.loads(ARQUIVO_PAR.read_text())
    except (OSError, ValueError):
        return None


def guardar_par(par):
    novo = ARQUIVO_PAR.with_name(".env.lobo.novo")
    novo.touch(mode=0o600)
    novo.write_text(json.dumps(par))
    os.replace(novo, ARQUIVO_PAR)


def criar_par():
    par = {"canal": secrets.token_urlsafe(18), "chave": b64(secrets.token_bytes(32)), "bilhete": "", "avisado": False}
    guardar_par(par)
    return par


def montar_link(par, env):
    dentro = {"v": 1, "u": env["LOBO_BANCO"].strip().rstrip("/"), "c": par["canal"], "k": par["chave"]}
    if env.get("LOBO_CHAVE_WEB"):
        dentro["a"] = env["LOBO_CHAVE_WEB"]
    return env.get("LOBO_PAGINA", PAGINA) + "#b=" + b64(json.dumps(dentro).encode())


def mandar_link(tg, dono, par, env):
    tg.enviar(dono, "O lobo já pode usar a minha cabeça. Abre este link no Chrome do celular:\n\n"
              + montar_link(par, env)
              + "\n\nEsse link é só teu: quem tiver ele conversa comigo e com a minha memória. "
                "Se vazar, roda: python3 lobo.py novo")
    par["avisado"] = True
    guardar_par(par)


def conferir(banco, cofre):
    """Escreve e lê um recado num canto separado do banco, e pergunta ao Ollama se o modelo está lá."""
    tudo = True
    try:
        banco.poe("sinal", cofre.fecha({"t": "teste"}))
        banco.poe("sinal", None)
        print("banco: ok")
    except Exception as e:
        tudo = False
        print("banco: RUIM,", e)
    try:
        with urllib.request.urlopen(cerebro.URL + "/api/tags", timeout=10) as r:
            nomes = [x["name"] for x in json.load(r)["models"]]
        tem = any(n == cerebro.MODELO or n.split(":latest")[0] == cerebro.MODELO for n in nomes)
        tudo &= tem
        print(f"cérebro: {'ok' if tem else 'RUIM, falta baixar'} ({cerebro.MODELO})")
    except Exception as e:
        tudo = False
        print("cérebro: RUIM, o Ollama não respondeu:", type(e).__name__)
    try:
        print("memória: ok,", len(Memoria(PASTA / "memoria.db").fatos()), "fatos")
    except Exception as e:
        tudo = False
        print("memória: RUIM,", e)
    return tudo


def main(args):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    env = bot.ler_env()
    if not re.match(r"https?://[^/\s]+", env.get("LOBO_BANCO", "")):
        raise SystemExit("Falta LOBO_BANCO no .env (o endereço do Realtime Database, com https://)")
    par = ler_par()
    if "teste" in args:
        p = par or {"canal": "teste-" + secrets.token_urlsafe(12), "chave": b64(secrets.token_bytes(32))}
        raise SystemExit(0 if conferir(Banco(env["LOBO_BANCO"], p["canal"], env.get("LOBO_CHAVE_WEB", ""),
                                             p.get("bilhete", "")), Cofre(p["chave"], p["canal"])) else 1)
    tg, dono = bot.Telegram(env["TELEGRAM_TOKEN"]), int(env["TELEGRAM_USER_ID"])
    if "novo" in args or not par:
        par = criar_par()
    if "novo" in args or "link" in args:
        mandar_link(tg, dono, par, env)
        print("Link mandado no Telegram." + (" Agora reinicia o lobo pra chave nova valer." if "novo" in args else ""))
        return

    def guardar_bilhete(b):
        par["bilhete"] = b
        guardar_par(par)

    def avisar():
        while not par["avisado"]:
            try:
                mandar_link(tg, dono, par, env)
            except Exception as e:
                log.warning("Telegram não recebeu o link: %s", type(e).__name__)
                time.sleep(30)

    threading.Thread(target=avisar, daemon=True).start()
    banco = Banco(env["LOBO_BANCO"], par["canal"], env.get("LOBO_CHAVE_WEB", ""), par["bilhete"], guardar_bilhete)
    Lobo(banco, Cofre(par["chave"], par["canal"]), lambda: Memoria(PASTA / "memoria.db"), tg, dono).roda()


if __name__ == "__main__":
    main(sys.argv[1:])
