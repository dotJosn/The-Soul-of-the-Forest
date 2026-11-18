"""
engine/scene_manager.py — Classe base para todas as cenas do jogo.
"""


class Scene:
    """Classe base para todas as cenas. Toda cena deve herdar dela."""

    def __init__(self, game):
        self.game = game
        self.next_scene = None  # Definir para trocar de cena no loop principal

    def handle_events(self, eventos):
        """Processa eventos do Pygame (mouse, teclado)."""
        raise NotImplementedError

    def update(self, dt):
        """Atualiza a lógica da cena. dt em segundos."""
        raise NotImplementedError

    def draw(self, tela):
        """Desenha a cena na tela."""
        raise NotImplementedError
