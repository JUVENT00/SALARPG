# Oficina

Tem duas oficinas aqui. A primeira (`tools/`) esculpiu o lobo detalhado da página [lobo.html](../lobo.html). A segunda (`bichos/`, `sala-leve/` e `ui/`) prepara a mesa do RPG, com bichos leves. Ela está explicada no fim.

Aqui ficam os escultores: programas em Python que fazem o lobo, a roupa, a sala e a luz. Nada disso roda no celular. O site só usa o resultado, que já está em `assets/`.

Testado no Python 3.13, com `numpy numba scipy pillow trimesh embreex scikit-image fast-simplification bpy`, mais o Node pra empacotar.

## Ordem pra refazer tudo do zero

| Passo | Comando (dentro de `oficina/`) | O que sai |
| --- | --- | --- |
| 1 | `python3 tools/baixa.py` | texturas e objetos CC0 do Poly Haven, em `tex/` |
| 2 | `python3 tools/lobo_cabeca.py 0.1` e `python3 tools/pelo.py 60000` | cabeça e pelo do rosto |
| 3 | `python3 tools/lobo_corpo.py 0.2` e `python3 tools/pelo_maos.py` | corpo, mãos, garras e pelo do braço |
| 4 | `python3 tools/roupa.py mangas,capa,gola` | pano caindo de verdade em cima do corpo (uns 3 minutos) |
| 5 | `python3 tools/vestir.py` e `python3 tools/couro.py` | costura, remendo, fivela, broche, cadarço |
| 6 | `python3 tools/texturas.py` e `python3 tools/iris.py` | texturas do lobo |
| 7 | `python3 tools/motivos.py`, `cadeira.py`, `sala_monta.py`, `texsala.py` | cadeiras entalhadas e a sala |
| 8 | `python3 tools/exporta_lobo.py` | o lobo pronto, em `out/` |
| 9 | `python3 tools/luz.py 1.2` e `python3 tools/exporta_sala.py` | luz e sombra da sala, em `out_sala/` |
| 10 | `python3 tools/leves.py` | texturas menores pra celular simples |
| 11 | na raiz: `node empacota.mjs oficina/out_sala sala`, `node empacota.mjs oficina/out lobo`, `node monta.mjs` | arquivos finais em `assets/` e `js/` |

Se mexer só no rosto: passos 2, 8, 10 e 11. Se mexer só na sala: 7, 9, 10 e 11.

## Esqueleto

São 18 ossos, na mesma ordem pra todo bicho: raiz, peito, pescoço, cabeça, orelha esquerda, orelha direita, 5 dedos da mão esquerda, 5 da direita, mandíbula e língua. Quem dá vida a eles é o `src/vida.js`, e os gestos ficam no `src/gestos.js`. Bicho novo que usar essa ordem já respira, pisca, olha, batuca o dedo e fala sem código novo.

A boca é esculpida aberta (14 graus) e fechada pela pose, pra ter céu da boca, gengiva e garganta de verdade lá dentro. `python3 tools/ver_boca.py foto.png` mostra como ficou.

## A mesa do RPG

Os bichos são modelos prontos (a lista está em [CREDITOS.md](../CREDITOS.md)) que passam por uma linha de montagem até caberem sentados, dez de uma vez, num celular.

| Arquivo | O que faz |
| --- | --- |
| `bichos/elenco.py` | qual modelo é cada bicho, e o que sai fora (arma solta, rabo que atravessa a cadeira) |
| `bichos/config.py` | juntas marcadas no olho, pose na cadeira, olhos e quantos triângulos cada um pode gastar |
| `bichos/limpa.py` | abre o modelo, tira o que ninguém vê e deixa em pé, com altura 1 |
| `bichos/rig.py` | calcula o peso de cada osso andando por dentro do corpo, e senta o bicho com a mão na mesa |
| `bichos/pinta.py` e `contas.py` | retoques: verruga do sapo, ouro da coroa, breu do capuz, contas de madeira da tartaruga |
| `bichos/assa.py` | corta os triângulos, desdobra numa textura só e assa cor, relevo e a sombra do próprio corpo |
| `bichos/leva.py` | espreme e põe em `assets/rpg/` |
| `bichos/caras.py` | tira o retratinho de cada um pra conversa e pra vitrine |
| `sala-leve/` | enxuga a taverna, abre espaço na mesa pros dados e assa a luz em 16 canais, pra cada vela acender sozinha |
| `ui/papel.py` | pinta o papel rasgado dos botões e das folhas |

Pra refazer um bicho: `python3 bichos/assa.py gato` e depois `python3 bichos/leva.py gato`. Leva uns dois minutos. Os modelos originais (GLB) não vão no repositório: baixa pelo link dos créditos e põe em `bichos/fonte/`, com o começo do código do Sketchfab no nome, como está no `elenco.py`. Os caminhos dentro dos programas apontam pra `/home/claude/bichos`: troca pela pasta que você usar.

Bicho novo: uma linha no `elenco.py`, as juntas no `config.py`, `assa.py`, `leva.py`, e o nome, a classe e a cor dele no `ELENCO` de `src/rpg/bichos.js`.

## Os itens, os monstros e as cenas (`partida/`)

Tudo parte de modelos prontos do Sketchfab com licença livre (lista em [CREDITOS.md](../CREDITOS.md)) e de panoramas do Poly Haven.

| Arquivo | O que faz |
| --- | --- |
| `partida/busca.py`, `indice.py`, `pega.py`, `baixa.py` | acham e baixam os modelos. O que foi escolhido, com autor e licença, está em `escolhidos.json` |
| `partida/itens.py`, `litens.json`, `estudio/foto.mjs` | fotografam cada item com luz de estúdio pra virar desenho da mochila |
| `partida/minis_cfg.py`, `mini.py`, `leva_minis.py` | reduzem cada monstro a uma miniatura de até 3 mil triângulos, com base de terra ou de pedra |
| `partida/cenas.py`, `estudio/cena.mjs`, `pinta.py` | montam o lugar com os bonecos e passam o pincel por cima |
| `partida/monta_ui.py`, `ui/couro.py` | juntam os desenhos numa folha só e fazem o couro, o bronze e a moldura das cartas |
| `partida/creditos.py` | refaz a lista de créditos do jogo e do CREDITOS.md |

Os caminhos dentro dos programas apontam pra pasta onde eles rodaram (`/home/claude/arte`). Pra usar em outro lugar, troca isso primeiro.

