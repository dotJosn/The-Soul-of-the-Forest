"""
scenes/main_menu.py — Tela-título principal de "The Soul of the Forest".
"""


from engine import superficies

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, TITLE, AMBER, GRAY, STARTING_MONEY,
    GERADOR_TANQUE_INICIAL, GERADOR_LITROS_POR_GALAO,
)
from engine.scene_manager import Scene
from engine.choices import ChoiceMenu
from engine.transition import Transition
from engine.save_system import SaveSystem


class MainMenu(Scene):
    """Menu inicial com suporte a Novo Jogo, Continuar, Seleção de Noites e Galeria."""

    def __init__(self, game):
        super().__init__(game)
        self.fundo = game.assets.fundo("menu_titulo")
        self.logo = game.assets.ui("logo_titulo")
        self.tem_save = SaveSystem.existe()

        self.opcoes = []
        if self.tem_save:
            self.opcoes.append({"text": "Continuar Partida", "acao": "continuar"})

        self.opcoes.extend([
            {"text": "Novo Jogo — Iniciar Noite 1", "acao": "noite1"},
            {"text": "Noite 2 — A Escalada", "acao": "noite2"},
            {"text": "Noite 3 — O Julgamento", "acao": "noite3"},
            {"text": "Galeria de Arte (Conferir Assets)", "acao": "galeria"},
            {"text": "Sair", "acao": "sair"},
        ])

        # Pilha logo abaixo do título, no lugar de colada no rodapé da tela
        self.menu = ChoiceMenu(game.fontes["dialogo"], y_topo=236, assets=game.assets)
        self.menu.definir(self.opcoes, escurecer=False)
        self.transicao = Transition()
        self.acao_pendente = None

    def handle_events(self, eventos):
        for evento in eventos:
            escolhido = self.menu.handle_event(evento)
            if escolhido is not None:
                self.acao_pendente = self.opcoes[escolhido]["acao"]
                self.transicao.iniciar(self._executar_acao)

    def update(self, dt):
        self.transicao.update(dt)

    def draw(self, tela):
        tela.blit(self.fundo, (0, 0))

        tela.blit(superficies.veu((0, 0, 0, 115)), (0, 0))

        if self.logo is not None:
            tela.blit(self.logo, self.logo.get_rect(center=(SCREEN_WIDTH // 2, 130)))
        else:
            titulo = self.game.fontes["titulo"].render(TITLE, True, AMBER)
            tela.blit(titulo, titulo.get_rect(center=(SCREEN_WIDTH // 2, 120)))
            sub = self.game.fontes["hud"].render("Terror & Suspense no Parque Lago Azul", True, GRAY)
            tela.blit(sub, sub.get_rect(center=(SCREEN_WIDTH // 2, 165)))

        rodape = self.game.fontes["hud"].render(
            "F3 depuração · F5 recarregar arte · F11 tela cheia · F12 captura", True, GRAY
        )
        tela.blit(rodape, rodape.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 25)))

        self.menu.draw(tela)
        self.transicao.draw(tela)

    def _executar_acao(self):
        from scenes.asset_gallery import AssetGallery

        if self.acao_pendente == "continuar":
            save = SaveSystem.carregar()
            if save:
                self.game.game_state = save.get("game_state", self.game.game_state)
                arq = save.get("arquivo_roteiro", "script_noite1.json")
                bloco = save.get("bloco", "cena1")
                self.next_scene = self._criar_fluxo_noite(
                    arq, bloco,
                    indice=save.get("indice", 0),
                    fundo=save.get("fundo"),
                    hud_visivel=save.get("hud_visivel"),
                )
                return

        if self.acao_pendente == "noite1":
            self._resetar_estado(1)
            self.next_scene = self._criar_fluxo_noite("script_noite1.json", "cena1")
        elif self.acao_pendente == "noite2":
            self._resetar_estado(2)
            self.next_scene = self._criar_fluxo_noite("script_noite2.json", "cena1")
        elif self.acao_pendente == "noite3":
            self._resetar_estado(3)
            self.next_scene = self._criar_fluxo_noite("script_noite3.json", "cena1")
        elif self.acao_pendente == "galeria":
            self.next_scene = AssetGallery(self.game)
        elif self.acao_pendente == "sair":
            self.game.running = False

    # Seleção de noite é atalho de conferência: a Noite 2 e principalmente a
    # Noite 3 leem flags decididas nas noites anteriores. Começando tudo em
    # False, o julgamento do Curupira cai direto no pior desfecho e dois terços
    # dos blocos da Noite 3 ficam inalcançáveis. Por isso cada atalho parte de
    # uma partida anterior plausível — quem joga do começo sobrescreve tudo isto.
    HISTORICO_PRESUMIDO = {
        2: {
            "pagou_ricardo": True,
            "chamou_autoridades_eduardo": True,
            "viu_silhueta_noite1": True,
            "passou_numero_madeireira": True,
            "galao_retirado": True,
            "gerador_ligado": True,
            "gerador_tanque": GERADOR_TANQUE_INICIAL + GERADOR_LITROS_POR_GALAO,
        },
        3: {
            "pagou_ricardo": True,
            "chamou_autoridades_eduardo": True,
            "viu_silhueta_noite1": True,
            "salvou_antonio": True,
            "encontrou_tiago": True,
            "carolina_confia": True,
            "caminhao_apreendido": True,
            "galao_retirado": True,
            "gerador_ligado": True,
            "gerador_tanque": GERADOR_TANQUE_INICIAL + GERADOR_LITROS_POR_GALAO,
        },
    }

    def _resetar_estado(self, noite):
        self.game.game_state = {
            "dinheiro": STARTING_MONEY,
            "noite_atual": noite,
            "pagou_ricardo": False,
            "chamou_autoridades_eduardo": False,
            "salvou_antonio": False,
            "encontrou_tiago": False,
            "viu_silhueta_noite1": False,
            "carolina_confia": False,
            "passou_numero_madeireira": False,
            "pegou_fusivel": False,
            "caminhao_apreendido": False,
            "alma": 0,
            # Gerador a diesel: tanque no vermelho e o galão ainda no armário.
            "gerador_tanque": GERADOR_TANQUE_INICIAL,
            "gerador_ligado": False,
            "galao_retirado": False,
            "conheceu_gerador": False,
            "diesel_galoes": 0,
        }
        self.game.game_state.update(self.HISTORICO_PRESUMIDO.get(noite, {}))

    def _criar_fluxo_noite(self, arquivo, bloco, indice=0, fundo=None, hud_visivel=None):
        from scenes.night_scene import NightScene

        def ao_terminar_noite1():
            self.game.game_state["noite_atual"] = 2
            return NightScene(self.game, "script_noite2.json", "cena1", ao_terminar=ao_terminar_noite2)

        def ao_terminar_noite2():
            self.game.game_state["noite_atual"] = 3
            return NightScene(self.game, "script_noite3.json", "cena1", ao_terminar=ao_terminar_noite3)

        def ao_terminar_noite3():
            SaveSystem.apagar()
            return MainMenu(self.game)

        callback = None
        if "noite1" in arquivo:
            callback = ao_terminar_noite1
        elif "noite2" in arquivo:
            callback = ao_terminar_noite2
        elif "noite3" in arquivo:
            callback = ao_terminar_noite3

        return NightScene(self.game, arquivo, bloco, ao_terminar=callback,
                          indice_inicial=indice, fundo_inicial=fundo,
                          hud_visivel=hud_visivel)
