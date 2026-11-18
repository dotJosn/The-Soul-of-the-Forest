"""
scenes/night_scene.py — Cena genérica que executa um turno noturno via roteiro JSON.
"""

import json
import os
import pygame

from config import DATA_DIR, SCREEN_WIDTH, SCREEN_HEIGHT
from engine.scene_manager import Scene
from engine.background import BackgroundLayer
from engine.sprites import SpriteLayer
from engine.effects import EffectsLayer
from engine.dialogue import DialogueBox
from engine.choices import ChoiceMenu
from engine.hud import HUD
from engine.transition import Transition
from engine.script_player import ScriptPlayer
from engine.phone import PhoneSystem
from engine.computer import ComputerSystem


class NightScene(Scene):
    """Monta todas as camadas visuais, auditivas e interativas de uma noite."""

    def __init__(self, game, arquivo_roteiro, bloco_inicial="cena1", ao_terminar=None,
                 indice_inicial=0, fundo_inicial=None, hud_visivel=None):
        super().__init__(game)
        self.arquivo_roteiro = arquivo_roteiro
        self.ao_terminar = ao_terminar

        caminho_roteiro = os.path.join(DATA_DIR, arquivo_roteiro)
        with open(caminho_roteiro, encoding="utf-8") as f:
            roteiro = json.load(f)

        # Camadas visuais
        self.fundos = BackgroundLayer(game.assets)
        self.personagens = SpriteLayer(game.assets)
        self.efeitos = EffectsLayer(game.assets)

        # Interface e subsistemas
        self.dialogo = DialogueBox(game.fontes["dialogo"], game.fontes["nome"], game.assets)
        self.escolhas = ChoiceMenu(game.fontes["dialogo"], game.game_state, assets=game.assets)
        self.hud = HUD(game.fontes["hud"], game.game_state)
        self.transicao = Transition()

        self.telefone = PhoneSystem(game.fontes, game.assets)
        self.computador = ComputerSystem(game.fontes, game.assets)

        self.roteiro = ScriptPlayer(
            roteiro=roteiro,
            fundos=self.fundos,
            personagens=self.personagens,
            efeitos=self.efeitos,
            dialogo=self.dialogo,
            escolhas=self.escolhas,
            hud=self.hud,
            game_state=game.game_state,
            audio=game.audio,
            telefone=self.telefone,
            computador=self.computador,
            nome_arquivo_roteiro=arquivo_roteiro,
        )
        self.roteiro.ir_para(bloco_inicial)

        # Retomada de um save: volta ao ponto exato do bloco e repinta o cenário
        # e o HUD que já estavam na tela quando o jogo foi salvo.
        if not fundo_inicial and (indice_inicial or bloco_inicial != "cena1"):
            # Save antigo, sem o campo: deduz o cenário pelo próprio roteiro.
            fundo_inicial = self.roteiro.fundo_em_vigor(bloco_inicial, indice_inicial)
        if fundo_inicial:
            self.fundos.trocar(fundo_inicial, "cut")
        if hud_visivel is not None:
            self.hud.visivel = hud_visivel
        if indice_inicial:
            self.roteiro.indice = min(indice_inicial, len(roteiro[bloco_inicial]))

        self.mundo = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self._saindo = False

    def handle_events(self, eventos):
        for evento in eventos:
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                # Se telefone ou computador estiver ativo, eles tratam o Esc
                if self.telefone.ativo:
                    self.telefone.handle_event(evento)
                    return
                if self.computador.ativo:
                    self.computador.handle_event(evento)
                    return
                # Caso contrário, volta ao menu
                self._voltar_ao_menu()
                return

            self.roteiro.handle_event(evento)

    def update(self, dt):
        self.roteiro.update(dt)
        self.fundos.update(dt)
        self.personagens.update(dt)
        self.efeitos.update(dt)
        self.transicao.update(dt)

        if self.roteiro.terminou and not self._saindo:
            self._saindo = True
            self.transicao.iniciar(self._concluir_cena)

    def draw(self, tela):
        # 1. Mundo (fundo + sprites + chuva / boitatá)
        self.fundos.draw(self.mundo)
        self.personagens.draw(self.mundo)
        self.efeitos.draw_mundo(self.mundo)

        # 2. Deslocamento com tremor
        tela.blit(self.mundo, self.efeitos.offset())

        # 3. Pós-processamento de tela cheia (blecaute e clarão)
        self.efeitos.draw_tela(tela)

        # 4. Interface (HUD, diálogo, escolhas)
        self.hud.draw(tela)
        self.dialogo.draw(tela)
        self.escolhas.draw(tela)

        # 5. Aparelhos (se ativos)
        if self.telefone.ativo:
            self.telefone.draw(tela)
        if self.computador.ativo:
            self.computador.draw(tela)

        # 6. Transição de fade
        self.transicao.draw(tela)

    def _concluir_cena(self):
        """Ao terminar o roteiro, avança para a próxima noite ou menu."""
        if self.ao_terminar:
            proxima = self.ao_terminar()
            self.next_scene = proxima
        else:
            self._voltar_ao_menu()

    def _voltar_ao_menu(self):
        from scenes.main_menu import MainMenu
        self.next_scene = MainMenu(self.game)
