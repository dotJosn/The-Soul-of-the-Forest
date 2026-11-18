"""
engine/background.py — Camada de fundo, com transição suave entre imagens.
"""


from engine import superficies

from config import BACKGROUND_FADE_SPEED, BLACK


class BackgroundLayer:
    """Guarda o fundo atual e faz o crossfade quando a cena troca de lugar."""

    def __init__(self, assets):
        self.assets = assets
        self.atual = None        # Surface visível agora
        self.anterior = None     # Surface que está saindo (durante o fade)
        self.asset_id = None     # ID do fundo atual (útil para depuração/HUD)
        self.alpha = 255         # Opacidade do fundo NOVO durante a transição
        self._fade = {}          # Cópia do fundo novo reaproveitada no crossfade

    def trocar(self, asset_id, transicao="fade"):
        """Troca o fundo. transicao: 'fade' (crossfade) ou 'cut' (corte seco)."""
        if asset_id == self.asset_id:
            return
        nova = self.assets.fundo(asset_id)
        if transicao == "fade" and self.atual is not None:
            self.anterior = self.atual
            self.alpha = 0
        else:
            self.anterior = None
            self.alpha = 255
        self.atual = nova
        self.asset_id = asset_id

    def em_transicao(self):
        """True enquanto o crossfade não terminou."""
        return self.anterior is not None

    def update(self, dt):
        """Avança o crossfade. dt em segundos."""
        if self.anterior is None:
            return
        self.alpha = min(255, self.alpha + BACKGROUND_FADE_SPEED * dt)
        if self.alpha >= 255:
            self.anterior = None
            self.alpha = 255

    def draw(self, tela):
        """Desenha o fundo (ou preto, se nenhuma imagem foi definida ainda)."""
        if self.atual is None:
            tela.fill(BLACK)
            return
        if self.anterior is not None:
            tela.blit(self.anterior, (0, 0))
            # Uma cópia por troca de cenário, não uma por quadro do crossfade
            tela.blit(superficies.com_alpha(self.atual, self.alpha, self._fade), (0, 0))
        else:
            tela.blit(self.atual, (0, 0))
