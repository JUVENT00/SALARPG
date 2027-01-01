"""Testes do lobo.py com banco e cérebro de mentira. Não mexe na memória nem no banco de verdade.

  python3 testa_lobo.py                   dentro da pasta do Bispo
  BISPO=/caminho python3 testa_lobo.py    se o lobo.py estiver em outra pasta
"""
import json
import os
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), os.environ.get("BISPO", str(AQUI))]
import bot  # noqa: E402
import cerebro  # noqa: E402
import lobo  # noqa: E402
from memoria import Memoria  # noqa: E402


class Banco(BaseHTTPRequestHandler):
    """O pedaço do Realtime Database que o lobo usa, mais o Ollama e o login anônimo."""
    protocol_version = "HTTP/1.1"
    dado, linhas, tranca, pedidos, entradas = {}, [], False, [], []
    pensa = ["Oi. ", "Tudo ", "certo por aqui! E ", "você?"]
    demora, motivo = 0.0, "stop"

    def log_message(self, *a): pass

    def manda(self, codigo, corpo=b"", tipo="application/json"):
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def preso(self):
        if type(self).tranca and "auth=passe" not in self.path:
            self.manda(401, b'{"error":"Permission denied"}')
            return True

    def do_PUT(self):
        corpo = self.rfile.read(int(self.headers["Content-Length"]))
        if self.preso():
            return
        no = self.path.split(".json")[0].split("/", 3)[3]
        self.dado[no] = json.loads(corpo)
        self.manda(204)
        for alvo, fila in list(self.linhas):
            if alvo == no:
                fila.append(self.dado[no])

    def do_GET(self):
        if self.path == "/api/tags":
            return self.manda(200, json.dumps({"models": [{"name": cerebro.MODELO}]}).encode())
        if self.preso():
            return
        no, fila = self.path.split(".json")[0].split("/", 3)[3], []
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        self.linhas.append((no, fila))
        fila.append(self.dado.get(no))
        try:
            while True:
                while fila:
                    self.wfile.write(f'event: put\ndata: {json.dumps({"path": "/", "data": fila.pop(0)})}\n\n'.encode())
                self.wfile.write(b"event: keep-alive\ndata: null\n\n")
                self.wfile.flush()
                time.sleep(.03)
        except OSError:
            pass

    def do_POST(self):
        corpo = self.rfile.read(int(self.headers["Content-Length"]))
        if self.path.startswith("/login"):
            self.entradas.append(self.path)
            return self.manda(200, json.dumps({"idToken": "passe", "refreshToken": "bilhete", "expiresIn": "3600",
                                               "id_token": "passe", "refresh_token": "bilhete", "expires_in": "3600"}).encode())
        pedido = json.loads(corpo)
        self.pedidos.append(pedido)
        self.send_response(200)
        self.end_headers()
        try:
            for p in (["o"] if pedido["options"]["num_predict"] == 1 else self.pensa):
                time.sleep(type(self).demora)
                self.wfile.write(json.dumps({"message": {"content": p}, "done": False}).encode() + b"\n")
                self.wfile.flush()
            self.wfile.write(json.dumps({"message": {"content": ""}, "done": True, "done_reason": type(self).motivo}).encode() + b"\n")
        except OSError:
            self.pedidos.append("cortado")
        self.close_connection = True


class TgFalso:
    def __init__(self): self.enviadas = []
    def chamar(self, *a, **k): pass
    def enviar(self, chat, texto): self.enviadas.append(texto)
    def enviar_foto(self, chat, png, legenda=""): self.enviadas.append(png)


class Testes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Banco)
        cls.srv.daemon_threads = True
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.srv.server_port}"
        cerebro.URL = cls.url
        lobo.Banco.ENTRADA, lobo.Banco.RENOVA = cls.url + "/login?key=", cls.url + "/login/renova?key="

    def setUp(self):
        Banco.dado, Banco.linhas, Banco.tranca = {}, [], False
        Banco.pedidos, Banco.entradas = [], []
        Banco.pensa, Banco.demora, Banco.motivo = ["Oi. ", "Tudo ", "certo por aqui! E ", "você?"], 0.0, "stop"
        self.pasta = tempfile.TemporaryDirectory()
        self.chave, self.canal = lobo.b64(os.urandom(32)), "canal" + os.urandom(6).hex()
        self.pagina = lobo.Cofre(self.chave, self.canal, "pagina", "bispo")
        self.n, self.tg = 0, TgFalso()

    def tearDown(self):
        self.pasta.cleanup()

    def liga(self, **k):
        banco = lobo.Banco(self.url, self.canal, **k)
        self.arq = self.pasta.name + "/m.db"
        self.lobo = lobo.Lobo(banco, lobo.Cofre(self.chave, self.canal), lambda: Memoria(self.arq), self.tg, 1)
        threading.Thread(target=self.lobo.roda, daemon=True).start()
        self.espera(lambda: Banco.linhas)
        return self.lobo

    def espera(self, f, segundos=8):
        fim = time.time() + segundos
        while time.time() < fim:
            r = f()
            if r:
                return r
            time.sleep(.01)
        self.fail("demorou demais")

    def manda(self, **m):
        m.setdefault("id", os.urandom(6).hex())
        Banco.dado["ouve"] = v = self.pagina.fecha(m)
        for alvo, fila in list(Banco.linhas):
            if alvo == "ouve":
                fila.append(v)
        return m["id"]

    def fala(self, texto, **m):
        self.n += 1
        return self.manda(t="diz", d="tel", s=self.lobo.sessao, n=self.n, x=texto, **m)

    def resposta(self, ident):
        """As frases que a página receberia pra essa pergunta, quando a resposta termina."""
        def f():
            base = [v for no, v in Banco.dado.items() if no == "fala"]
            if not base:
                return None
            r = [self.pagina.abre(x) for x in
                 [base[0]["k000"]] + [Banco.dado[k] for k in sorted(Banco.dado) if k.startswith("fala/k")]]
            r = [x for x in r if x and x["para"] == ident]
            return r if r and r[-1]["t"] == "fim" else None
        return [x["x"] for x in self.espera(f) if x["t"] == "fala"]

    def sinal(self, ident):
        def f():
            m = self.pagina.abre(Banco.dado.get("sinal") or "")
            return m if m and m["para"] == ident else None
        return self.espera(f)

    # ---------- cadeado
    def test_cadeado(self):
        a, b = lobo.Cofre(self.chave, "c"), lobo.Cofre(self.chave, "c", "pagina", "bispo")
        for x in ("", "oi", "ação 🐺" * 90):
            self.assertEqual(b.abre(a.fecha({"x": x}))["x"], x)
        t = a.fecha({"x": "oi"})
        self.assertNotEqual(t, a.fecha({"x": "oi"}), "cada recado sai diferente")
        self.assertIsNone(a.abre(t), "um lado não aceita o próprio recado de volta")
        self.assertIsNone(b.abre(t[:-3] + ("AAA" if t[-3:] != "AAA" else "BBB")))
        self.assertIsNone(lobo.Cofre(lobo.b64(b"x" * 32), "c", "pagina", "bispo").abre(t))
        self.assertIsNone(lobo.Cofre(self.chave, "outro", "pagina", "bispo").abre(t))
        for lixo in ("", "a", "é", "=" * 90, "A" * 200):
            self.assertIsNone(b.abre(lixo))

    def test_mesmo_cadeado_da_pagina(self):
        arq = AQUI / "recado_de_teste.txt"  # o testes/conversa.mjs abre este mesmo recado
        if arq.exists():
            c = lobo.Cofre(lobo.b64(b"1" * 32), "canal-de-teste", "pagina", "bispo")
            self.assertEqual(c.abre(arq.read_text().strip())["x"], "ação, coração e 🐺")

    # ---------- frases
    def test_frases(self):
        f = lambda *p: list(lobo.em_frases(p))
        self.assertEqual(f("Oi. Tu", "do bem", "? Sim"), ["Oi. Tudo bem?", "Sim"], "frase curtinha vai junto com a próxima")
        self.assertEqual(f("São 3.5 metros. Certo?"), ["São 3.5 metros.", "Certo?"])
        self.assertEqual(f("**Claro!** 😀\n- um\n- dois"), ["Claro!", "um", "dois"])
        self.assertEqual(f("Eu sou o B.I.S.P.O, prazer."), ["Eu sou o Bispo, prazer."])
        self.assertEqual(f("Uma frase inteira. Essa ficou pela met", None), ["Uma frase inteira."])
        self.assertEqual(f("só um pedaço", None), ["só um pedaço"], "sem nenhuma frase pronta, fala o que tem")
        longa = "palavra " * 9 + "aqui, e depois " + "outra " * 12 + "fim."
        self.assertGreater(len(f(longa)), 1)
        self.assertEqual(" ".join(f(longa)), " ".join(longa.split()))
        self.assertEqual(f("", "  ", "..."), [])

    # ---------- conversa inteira
    def test_conversa(self):
        self.liga()
        i = self.manda(t="oi", d="tel")
        self.espera(lambda: (self.pagina.abre(Banco.dado.get("sinal") or "") or {}).get("quente"))
        self.assertEqual(self.sinal(i)["s"], self.lobo.sessao)
        r = self.resposta(self.fala("eu tenho um cachorro chamado Lars"))
        self.assertEqual(" ".join(r), "Oi. Tudo certo por aqui! E você?")
        self.resposta(self.fala("e como ele chama?"))
        m = Memoria(self.arq)
        self.assertEqual([p for _, p, _ in m.recentes()], ["user", "assistant", "user", "assistant"])
        self.assertIn("Lars", m.resumo())
        # o começo da conversa não muda: é isso que deixa a resposta rápida
        q = [p["messages"] for p in Banco.pedidos]
        self.assertEqual(q[0][0], q[2][0])
        self.assertEqual(q[2][:len(q[1])], q[1])
        self.assertEqual({p["options"]["num_ctx"] for p in Banco.pedidos}, {4096})

    def test_telegram_no_meio(self):
        self.liga()
        self.resposta(self.fala("bom dia"))
        m = Memoria(self.arq)
        m.guardar("user", "eu comprei uma moto vermelha")
        m.guardar("assistant", "boa")
        self.resposta(self.fala("o que eu comprei?"))
        self.assertIn("moto vermelha", Banco.pedidos[-1]["messages"][0]["content"])

    def test_falou_por_cima(self):
        Banco.pensa, Banco.demora = [f"Frase número {i}. " for i in range(40)], .05
        self.liga()
        self.fala("conta uma história")
        self.espera(lambda: "fala/k002" in Banco.dado)
        Banco.pensa, Banco.demora = ["Parei. "], 0
        self.assertEqual(self.resposta(self.fala("para")), ["Parei."])
        self.assertIn("cortado", self.espera(lambda: [p for p in Banco.pedidos if p == "cortado"]))

    def test_recado_repetido_velho_ou_falso(self):
        self.liga()
        i = self.fala("oi")
        self.resposta(i)
        antes = len(Banco.pedidos)
        self.manda(t="diz", d="tel", s=self.lobo.sessao, n=9, x="oi", id=i)          # repetido
        self.manda(t="diz", d="tel", s=self.lobo.sessao, n=1, x="contador velho")      # fora de ordem
        falso = lobo.Cofre(lobo.b64(os.urandom(32)), self.canal, "pagina", "bispo")
        for alvo, fila in list(Banco.linhas):
            fila += [falso.fecha({"t": "diz", "id": "z", "s": self.lobo.sessao, "n": 99, "x": "invasor"}), "lixo", 7, {"a": 1}]
        j = self.manda(t="diz", d="tel", s="outra-sessao", n=10, x="de antes de reiniciar")
        self.assertTrue(self.sinal(j)["de_novo"])
        time.sleep(.3)
        self.assertEqual(len(Banco.pedidos), antes)
        self.assertEqual(len(Memoria(self.arq).recentes()), 2)

    def test_cerebro_fora(self):
        self.liga()
        certo, cerebro.URL = cerebro.URL, "http://127.0.0.1:1"
        try:
            i = self.fala("eu moro em Ribas do Rio Pardo")
            self.assertEqual(self.sinal(i)["t"], "erro")
        finally:
            cerebro.URL = certo
        self.assertIn("Ribas", Memoria(self.arq).resumo(), "o que ele contou não se perde")
        self.assertTrue(self.resposta(self.fala("e agora?")), "volta a responder sozinho")

    def test_regras_ligadas(self):
        Banco.tranca, guardado = True, []
        banco = lobo.Banco(self.url, self.canal, "chave-web", "", guardado.append)
        banco.poe("sinal", "x")
        self.assertEqual((Banco.dado["sinal"], guardado, len(Banco.entradas)), ("x", ["bilhete"], 1))
        outro = lobo.Banco(self.url, self.canal, "chave-web", "bilhete")
        outro.poe("sinal", "y")
        self.assertIn("renova", Banco.entradas[-1], "com o bilhete guardado, não cria outra conta")
        with self.assertRaises(lobo.Negado):
            lobo.Banco(self.url, self.canal).poe("sinal", "z")

    def test_desenho_vai_pro_telegram(self):
        self.liga()
        r = self.resposta(self.fala("desenha uma paisagem"))
        self.assertIn("Telegram", r[0])
        self.assertTrue(any(isinstance(x, bytes) and x[:4] == b"\x89PNG" for x in self.tg.enviadas))

    def test_link(self):
        par = {"canal": self.canal, "chave": self.chave}
        l = lobo.montar_link(par, {"LOBO_BANCO": "https://x.firebaseio.com/ ", "LOBO_CHAVE_WEB": "abc"})
        self.assertTrue(l.startswith(lobo.PAGINA + "#b="))
        d = json.loads(lobo.de64(l.split("#b=")[1]))
        self.assertEqual(d, {"v": 1, "u": "https://x.firebaseio.com", "c": self.canal, "k": self.chave, "a": "abc"})
        lobo.ARQUIVO_PAR = Path(self.pasta.name) / ".env.lobo"
        p = lobo.criar_par()
        self.assertEqual(lobo.ler_par(), p)
        self.assertEqual(lobo.ARQUIVO_PAR.stat().st_mode & 0o777, 0o600, "só o dono lê a chave")
        self.assertGreaterEqual(len(p["canal"]), 24)


if __name__ == "__main__":
    unittest.main(verbosity=1)
