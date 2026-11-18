"""
engine/superficies.py — Superfícies reaproveitadas entre quadros.

Criar uma Surface de 1280x720 com SRCALPHA a cada quadro custa alocação e
preenchimento de ~3,6 MB. Véus, filtros e painéis de cor sólida não mudam
de um quadro para o outro, então ficam guardados aqui por (tamanho, cor).
"""

import functools

import pygame

from config import SCREEN_WIDTH, SCREEN_HEIGHT


@functools.lru_cache(maxsize=64)
def painel(largura, altura, cor):
    """Retângulo de cor sólida; `cor` com 4 componentes vira painel translúcido."""
    if len(cor) == 4:
        superficie = pygame.Surface((largura, altura), pygame.SRCALPHA)
    else:
        superficie = pygame.Surface((largura, altura))
    superficie.fill(cor)
    return superficie


def veu(cor):
    """Véu de tela cheia (ex.: (0, 0, 0, 150) escurece o fundo atrás de um menu)."""
    return painel(SCREEN_WIDTH, SCREEN_HEIGHT, tuple(cor))


@functools.lru_cache(maxsize=8)
def _cortina(cor):
    superficie = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    superficie.fill(cor)
    return superficie


def cortina(cor, alpha):
    """Tela cheia opaca de uma cor com alpha de superfície (fades e clarões)."""
    superficie = _cortina(tuple(cor))
    superficie.set_alpha(int(alpha))
    return superficie


def com_alpha(origem, alpha, guarda):
    """
    Versão de `origem` com alpha de superfície, sem copiar a cada quadro.

    `guarda` é um dict do chamador: a cópia é feita uma vez por imagem de
    origem e depois só o alpha muda (o asset original nunca é alterado).
    """
    if guarda.get("origem") is not origem:
        guarda["origem"] = origem
        guarda["copia"] = origem.copy()
    copia = guarda["copia"]
    copia.set_alpha(int(alpha))
    return copia


_nove_fatias = {}


def nove_fatias(imagem, largura, altura, borda=12, escala=2):
    """
    Estica uma moldura de pixel art para (largura, altura) sem deformar os cantos.

    A imagem é ampliada por `escala` (vizinho mais próximo) e cortada em 9
    partes com `borda` pixels lógicos: cantos ficam intactos, bordas esticam
    num eixo e o miolo nos dois. Resultado guardado por (imagem, tamanho).
    """
    chave = (id(imagem), largura, altura, borda, escala)
    pronta = _nove_fatias.get(chave)
    if pronta is not None:
        return pronta

    origem = pygame.transform.scale(
        imagem, (imagem.get_width() * escala, imagem.get_height() * escala))
    b = borda * escala
    w, h = origem.get_size()
    b = min(b, largura // 2, altura // 2, w // 2, h // 2)
    destino = pygame.Surface((largura, altura), pygame.SRCALPHA)

    xs = [(0, b, 0, b), (b, w - b, b, largura - b), (w - b, w, largura - b, largura)]
    ys = [(0, b, 0, b), (b, h - b, b, altura - b), (h - b, h, altura - b, altura)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            if sx1 <= sx0 or sy1 <= sy0 or dx1 <= dx0 or dy1 <= dy0:
                continue
            pedaco = origem.subsurface((sx0, sy0, sx1 - sx0, sy1 - sy0))
            if (dx1 - dx0, dy1 - dy0) != pedaco.get_size():
                pedaco = pygame.transform.scale(pedaco, (dx1 - dx0, dy1 - dy0))
            destino.blit(pedaco, (dx0, dy0))

    if len(_nove_fatias) > 64:
        _nove_fatias.clear()
    _nove_fatias[chave] = destino
    return destino
