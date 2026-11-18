"""
engine/hud.py — Informações persistentes na tela (orçamento do parque e turno atual).
"""

import pygame

from config import SCREEN_WIDTH, AMBER, WHITE, GRAY


class HUD:
    """Caixinha no canto superior direito com o dinheiro disponível e indicador de noite."""

    def __init__(self, fonte, game_state):
        self.fonte = fonte
        self.game_state = game_state
        self.visivel = False

    def draw(self, tela):
        if not self.visivel:
            return

        linhas = [
            (f"Noite {self.game_state.get('noite_atual', 1)}", WHITE),
            (f"Orçamento: R$ {self.game_state.get('dinheiro', 0)}", AMBER),
        ]
        bolso = self.itens_no_bolso()
        if bolso:
            linhas.append((f"No bolso: {', '.join(bolso)}", GRAY))

        chave = tuple(linhas)
        if getattr(self, "_cache", (None,))[0] != chave:
            self._cache = (chave, self._montar(linhas))
        caixa = self._cache[1]
        tela.blit(caixa, (SCREEN_WIDTH - caixa.get_width() - 20, 16))

    def _montar(self, linhas):
        """Caixa do HUD pronta; só é refeita quando noite, verba ou bolso mudam."""
        renders = [self.fonte.render(texto, True, cor) for texto, cor in linhas]
        largura = max(r.get_width() for r in renders) + 32
        altura = sum(r.get_height() + 4 for r in renders) + 20
        caixa = pygame.Surface((largura, altura), pygame.SRCALPHA)
        caixa.fill((8, 8, 14, 190))
        pygame.draw.rect(caixa, (150, 120, 60, 200), caixa.get_rect(), 1, border_radius=6)
        y = 10
        for render in renders:
            caixa.blit(render, (16, y))
            y += render.get_height() + 4
        return caixa

    def itens_no_bolso(self):
        """O que o jogador está carregando — some da tela quando ele usa o item."""
        itens = []
        galoes = self.game_state.get("diesel_galoes", 0)
        if galoes == 1:
            itens.append("galão de diesel")
        elif galoes > 1:
            itens.append(f"{galoes} galões de diesel")
        if self.game_state.get("pegou_fusivel"):
            itens.append("fusível reserva")
        return itens
