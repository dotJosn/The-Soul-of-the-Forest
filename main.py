"""
main.py — Ponto de entrada de "The Soul of the Forest" (v2).

    python main.py            → Menu principal
    python main.py --demo     → Roteiro de demonstração técnica
    python main.py --noite1   → Direto para a Noite 1
    python main.py --noite2   → Direto para a Noite 2
    python main.py --noite3   → Direto para a Noite 3
    python main.py --galeria  → Galeria de inspeção de arte
"""

import sys

from engine.game import Game


def main():
    jogo = Game()

    if "--galeria" in sys.argv:
        from scenes.asset_gallery import AssetGallery
        cena = AssetGallery(jogo)
    elif "--demo" in sys.argv:
        from scenes.night_scene import NightScene
        cena = NightScene(jogo, "script_demo.json", "cena1")
    elif "--noite1" in sys.argv:
        from scenes.night_scene import NightScene
        jogo.game_state["noite_atual"] = 1
        cena = NightScene(jogo, "script_noite1.json", "cena1")
    elif "--noite2" in sys.argv:
        from scenes.night_scene import NightScene
        jogo.game_state["noite_atual"] = 2
        cena = NightScene(jogo, "script_noite2.json", "cena1")
    elif "--noite3" in sys.argv:
        from scenes.night_scene import NightScene
        jogo.game_state["noite_atual"] = 3
        cena = NightScene(jogo, "script_noite3.json", "cena1")
    else:
        from scenes.main_menu import MainMenu
        cena = MainMenu(jogo)

    jogo.run(cena)


if __name__ == "__main__":
    main()
