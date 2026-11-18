"""
tools/gerar_referencias.py — Gera os GABARITOS de pixel art em assets/_referencia/.

    python tools/gerar_referencias.py

Cada gabarito é um PNG no tamanho lógico (320x180 para cenário, 180x180 para
personagem), com linhas-guia de 1 px que marcam o que importa:

  cenário    → área coberta pela caixa de diálogo, linha de segurança, colunas
               onde os personagens aparecem
  personagem → linha da base do busto, altura do personagem no canvas,
               linha dos olhos e eixo central
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame  # noqa: E402

from config import REFERENCIA_DIR, BASE_DIR, SPRITE_POSITIONS  # noqa: E402
from engine.assets import AssetManager  # noqa: E402

GUIA_BASE = (220, 60, 60, 255)        # base do busto / limite inferior
GUIA_ALTURA = (60, 200, 120, 255)     # altura do personagem no canvas
GUIA_OLHOS = (240, 200, 60, 255)      # linha dos olhos
GUIA_EIXO = (80, 120, 220, 160)       # eixo central
GUIA_CAIXA = (200, 60, 120, 255)      # área da caixa de diálogo
GUIA_SEGURO = (240, 160, 60, 255)     # linha de segurança
GUIA_GRADE = (255, 255, 255, 26)      # grade discreta


def linha_h(sup, y, x0, x1, cor):
    for x in range(x0, x1):
        sup.set_at((x, y), cor)


def linha_v(sup, x, y0, y1, cor):
    for y in range(y0, y1):
        sup.set_at((x, y), cor)


def gabarito_cenario(canvas):
    largura, altura = canvas
    sup = pygame.Surface((largura, altura), pygame.SRCALPHA)

    for x in range(0, largura, 20):
        linha_v(sup, x, 0, altura, GUIA_GRADE)
    for y in range(0, altura, 20):
        linha_h(sup, y, 0, largura, GUIA_GRADE)

    for fracao in SPRITE_POSITIONS.values():
        linha_v(sup, int(largura * fracao), 20, altura, (60, 200, 120, 90))

    caixa_topo, caixa_base = int(altura - 240 / 4), int(altura - 40 / 4)
    margem = 10
    linha_h(sup, caixa_topo, margem, largura - margem, GUIA_CAIXA)
    linha_h(sup, caixa_base, margem, largura - margem, GUIA_CAIXA)
    linha_v(sup, margem, caixa_topo, caixa_base, GUIA_CAIXA)
    linha_v(sup, largura - margem - 1, caixa_topo, caixa_base, GUIA_CAIXA)

    linha_h(sup, caixa_topo - 5, 0, largura, GUIA_SEGURO)
    linha_v(sup, largura // 2, 0, altura, GUIA_EIXO)
    return sup


def gabarito_personagem(canvas, altura_personagem):
    largura, altura = canvas
    sup = pygame.Surface((largura, altura), pygame.SRCALPHA)

    for x in range(0, largura, 20):
        linha_v(sup, x, 0, altura, GUIA_GRADE)
    for y in range(0, altura, 20):
        linha_h(sup, y, 0, largura, GUIA_GRADE)

    linha_v(sup, largura // 2, 0, altura, GUIA_EIXO)
    linha_h(sup, altura - 1, 0, largura, GUIA_BASE)

    topo = altura - altura_personagem
    linha_h(sup, topo, 0, largura, GUIA_ALTURA)
    linha_h(sup, topo + int(altura_personagem * 0.40), 0, largura, GUIA_OLHOS)
    return sup


def indice(assets, gerados):
    linhas = ["# Gabaritos de pixel art", "",
              "Gerado por `tools/gerar_referencias.py`. Abra como camada de referência,",
              "desenhe por cima e apague a guia antes de exportar.", "",
              "| Gabarito | Canvas | Ficha |", "|---|---|---|"]
    for categoria, asset_id, arquivo, canvas in gerados:
        entrada = assets.manifesto[categoria][asset_id]
        doc = entrada.get("doc", "")
        ficha = f"[{os.path.basename(doc)}](../../{doc})" if doc else "—"
        linhas.append(f"| `{categoria}/{arquivo}` | {canvas[0]}×{canvas[1]} | {ficha} |")
    linhas += ["", "Guias: vermelho = base do busto · verde = altura do personagem ·",
               "amarelo = linha dos olhos · rosa = caixa de diálogo · laranja = linha de segurança."]
    caminho = os.path.join(REFERENCIA_DIR, "LEIA-ME.md")
    with open(caminho, "w", encoding="utf-8") as arquivo_md:
        arquivo_md.write("\n".join(linhas) + "\n")
    return caminho


def main():
    pygame.init()
    pygame.display.set_mode((1, 1))
    assets = AssetManager()
    specs = assets.manifesto["specs"]

    gerados = []
    for categoria in ("backgrounds", "sprites", "efeitos"):
        destino = os.path.join(REFERENCIA_DIR, categoria)
        os.makedirs(destino, exist_ok=True)
        for asset_id, entrada in assets.manifesto[categoria].items():
            canvas = entrada.get("canvas") or specs.get(categoria, {}).get("canvas")
            if not canvas:
                continue
            if categoria == "backgrounds" or asset_id == "vinheta_lamparina":
                imagem = gabarito_cenario(canvas)
            else:
                altura_personagem = entrada.get("altura_canvas", int(canvas[1] * 0.9))
                imagem = gabarito_personagem(canvas, altura_personagem)
            arquivo = os.path.splitext(entrada["arquivo"])[0] + "_GABARITO.png"
            pygame.image.save(imagem, os.path.join(destino, arquivo))
            gerados.append((categoria, asset_id, arquivo, canvas))

    caminho_indice = indice(assets, gerados)
    print(f"{len(gerados)} gabaritos gerados em {os.path.relpath(REFERENCIA_DIR, BASE_DIR)}/")
    print(f"índice em {os.path.relpath(caminho_indice, BASE_DIR)}")
    pygame.quit()


if __name__ == "__main__":
    main()
