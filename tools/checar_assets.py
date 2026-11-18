"""
tools/checar_assets.py — Relatório de imagens: o que já existe e o que falta.

    python tools/checar_assets.py

Também valida os roteiros: confere se todo "background" e todo "show_sprite"
citado no JSON existe no manifesto (pega erro de digitação antes de rodar o jogo).
Sai com código 1 se faltar alguma imagem obrigatória.
"""

import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")   # Não abre janela

import pygame  # noqa: E402

from config import DATA_DIR, BASE_DIR  # noqa: E402
from engine.assets import AssetManager  # noqa: E402

VERDE, VERMELHO, AMARELO, CINZA, FIM = "\033[92m", "\033[91m", "\033[93m", "\033[90m", "\033[0m"


def relatorio_imagens(assets):
    """Imprime o estado de cada imagem do manifesto, agrupado por categoria."""
    linhas = assets.relatorio()
    faltando_obrigatorias = 0
    categoria_atual = None

    for item in linhas:
        if item["categoria"] != categoria_atual:
            categoria_atual = item["categoria"]
            print(f"\n{categoria_atual.upper()}")
        if item["existe"]:
            marca, cor = "OK        ", VERDE
        elif item["obrigatorio"]:
            marca, cor = "FALTA     ", VERMELHO
            faltando_obrigatorias += 1
        else:
            marca, cor = "opcional  ", AMARELO
        print(f"  {cor}{marca}{FIM} {item['id']:<26} {CINZA}{item['arquivo']}{FIM}")

    total = len(linhas)
    prontas = sum(1 for i in linhas if i["existe"])
    print(f"\n{prontas}/{total} imagens entregues · {faltando_obrigatorias} obrigatórias faltando")
    return faltando_obrigatorias


def validar_dimensoes(assets):
    """Confere se cada imagem entregue está no canvas de pixel art do manifesto."""
    specs = assets.manifesto["specs"]
    escala = specs.get("pixel_art", {}).get("escala", 4)
    problemas = []

    for item in assets.relatorio():
        if not item["existe"] or item["categoria"] == "ui":
            continue
        entrada = assets.manifesto[item["categoria"]][item["id"]]
        canvas = entrada.get("canvas") or specs.get(item["categoria"], {}).get("canvas")
        if not canvas:
            continue
        largura, altura = pygame.image.load(assets.caminho(item["categoria"], item["id"])).get_size()
        esperado = (tuple(canvas), (canvas[0] * escala, canvas[1] * escala))
        if (largura, altura) not in esperado:
            problemas.append(
                f"{item['id']}: {largura}x{altura} — esperado {canvas[0]}x{canvas[1]} "
                f"(ou {canvas[0] * escala}x{canvas[1] * escala} já ampliado)")

    print("\nDIMENSÕES (pixel art)")
    if problemas:
        for problema in problemas:
            print(f"  {AMARELO}FORA DO PADRÃO{FIM} {problema}")
        print(f"  {CINZA}arte fora do padrão ainda roda, mas é escalada com suavização{FIM}")
    else:
        print(f"  {VERDE}OK{FIM} todas as imagens entregues estão no canvas correto")
    return len(problemas)


def validar_roteiros(assets):
    """Confere se os IDs citados nos roteiros existem no manifesto."""
    problemas = []
    for caminho in sorted(glob.glob(os.path.join(DATA_DIR, "script_*.json"))):
        with open(caminho, encoding="utf-8") as arquivo:
            roteiro = json.load(arquivo)
        nome = os.path.basename(caminho)
        for bloco, nos in roteiro.items():
            if not isinstance(nos, list):
                continue   # Chaves de metadados como "_leia_me"
            for no in nos:
                tipo = no.get("type")
                if tipo == "background":
                    asset_id = os.path.splitext(no["image"])[0]
                    if asset_id not in assets.manifesto["backgrounds"]:
                        problemas.append(f"{nome}:{bloco} → fundo '{asset_id}' não está no manifesto")
                elif tipo == "show_sprite":
                    asset_id = f"{no['character']}_{no.get('expression', 'serio')}"
                    if asset_id not in assets.manifesto["sprites"]:
                        problemas.append(f"{nome}:{bloco} → sprite '{asset_id}' não está no manifesto")
                elif tipo in ("jump", "check_flag", "check_var", "phone_incoming", "computer",
                              "phone_contacts"):
                    alvos = [no.get(c) for c in ("target", "if_true", "if_false", "on_atender",
                                                 "on_ignorar", "on_close")]
                    alvos += [c.get("jump") for c in no.get("contacts", [])]
                    for alvo in alvos:
                        if alvo and alvo not in roteiro:
                            problemas.append(f"{nome}:{bloco} → bloco '{alvo}' não existe")
                elif tipo in ("choice", "navigation"):
                    for opcao in no["options"]:
                        alvo = opcao.get("jump") or opcao.get("destination")
                        if alvo and alvo not in roteiro:
                            problemas.append(f"{nome}:{bloco} → bloco '{alvo}' não existe")

    print("\nROTEIROS")
    if problemas:
        for problema in problemas:
            print(f"  {VERMELHO}ERRO{FIM} {problema}")
    else:
        print(f"  {VERDE}OK{FIM} todos os IDs de imagem e blocos conferem")
    return len(problemas)


def validar_audio():
    """Confere se todo som citado nos roteiros tem arquivo tocável no disco."""
    from engine.audio import AudioManager
    from config import MUSIC_DIR, SFX_DIR

    pedidos = set()
    for nome in sorted(os.listdir(DATA_DIR)):
        if not nome.startswith("script_") or not nome.endswith(".json"):
            continue
        with open(os.path.join(DATA_DIR, nome), encoding="utf-8") as f:
            roteiro = json.load(f)
        for bloco, nos in roteiro.items():
            if not isinstance(nos, list):
                continue
            for no in nos:
                if isinstance(no, dict) and no.get("type") in ("music", "sfx"):
                    pedidos.add((no["type"], no["file"]))

    print("\nSOM")
    faltando = 0
    for tipo, arquivo in sorted(pedidos):
        pasta = MUSIC_DIR if tipo == "music" else SFX_DIR
        caminho = AudioManager._resolver(pasta, arquivo)
        if caminho:
            print(f"  {VERDE}OK        {FIM} {arquivo:24} {CINZA}{os.path.relpath(caminho, BASE_DIR)}{FIM}")
        else:
            faltando += 1
            print(f"  {VERMELHO}FALTANDO  {FIM} {arquivo:24} {CINZA}(rode tools/gerar_audio.py){FIM}")
    print(f"\n{len(pedidos) - faltando}/{len(pedidos)} sons disponíveis")
    return faltando


def main():
    pygame.init()
    pygame.display.set_mode((1, 1))
    assets = AssetManager()

    print(f"Projeto: {BASE_DIR}")
    faltando = relatorio_imagens(assets)
    fora_padrao = validar_dimensoes(assets)
    erros = validar_roteiros(assets)
    faltando += validar_audio()
    if fora_padrao:
        print(f"\n{AMARELO}{fora_padrao} imagem(ns) fora do canvas de pixel art{FIM}")
    pygame.quit()
    return 1 if (faltando or erros) else 0


if __name__ == "__main__":
    sys.exit(main())
