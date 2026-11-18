"""
engine/transition.py — Fade de tela cheia entre cenas (preto → callback → volta).
"""


from engine import superficies

from config import BLACK


class Transition:
    """Fade out → executa o callback (troca de cena) → fade in."""

    def __init__(self, velocidade=420.0):
        self.ativo = False
        self.alpha = 0.0
        self.velocidade = velocidade   # Alpha por segundo
        self.escurecendo = True
        self.callback = None

    def iniciar(self, callback=None):
        self.ativo = True
        self.alpha = 0.0
        self.escurecendo = True
        self.callback = callback

    def update(self, dt):
        if not self.ativo:
            return
        if self.escurecendo:
            self.alpha = min(255.0, self.alpha + self.velocidade * dt)
            if self.alpha >= 255:
                if self.callback:
                    self.callback()
                    self.callback = None
                self.escurecendo = False
        else:
            self.alpha = max(0.0, self.alpha - self.velocidade * dt)
            if self.alpha <= 0:
                self.ativo = False

    def draw(self, tela):
        if not self.ativo:
            return
        tela.blit(superficies.cortina(BLACK, self.alpha), (0, 0))
