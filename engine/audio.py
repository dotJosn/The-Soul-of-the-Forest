"""
engine/audio.py — Música ambiente e efeitos sonoros.
"""

import os
import pygame

from config import MUSIC_DIR, SFX_DIR


# O roteiro pede ".ogg"; o arquivo entregue pode ser ".wav" (é o que o gerador
# procedural grava). Procurar pelos dois evita editar roteiro a cada troca de áudio.
EXTENSOES = (".ogg", ".wav", ".mp3")


class AudioManager:
    """Toca música em loop e efeitos pontuais."""

    def __init__(self):
        self.musica_atual = None
        self.sons = {}
        self.ausentes = set()

    @staticmethod
    def _resolver(pasta, arquivo):
        """Caminho do som, aceitando qualquer extensão de áudio equivalente."""
        caminho = os.path.join(pasta, arquivo)
        if os.path.exists(caminho):
            return caminho
        base = os.path.splitext(caminho)[0]
        for ext in EXTENSOES:
            if os.path.exists(base + ext):
                return base + ext
        return None

    def play_music(self, arquivo, loops=-1, volume=0.5):
        caminho = self._resolver(MUSIC_DIR, arquivo)
        if caminho is None:
            self.ausentes.add(f"music/{arquivo}")
            return
        if self.musica_atual == caminho:
            return
        try:
            pygame.mixer.music.load(caminho)
            pygame.mixer.music.set_volume(volume)
            pygame.mixer.music.play(loops)
            self.musica_atual = caminho
        except pygame.error:
            pass

    def stop_music(self, fadeout_ms=1000):
        try:
            pygame.mixer.music.fadeout(fadeout_ms)
        except pygame.error:
            pass
        self.musica_atual = None

    def play_sfx(self, arquivo, volume=0.7):
        caminho = self._resolver(SFX_DIR, arquivo)
        if caminho is None:
            self.ausentes.add(f"sfx/{arquivo}")
            return
        try:
            if arquivo not in self.sons:
                self.sons[arquivo] = pygame.mixer.Sound(caminho)
            self.sons[arquivo].set_volume(volume)
            self.sons[arquivo].play()
        except pygame.error:
            pass
