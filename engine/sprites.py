"""
engine/sprites.py — Camada de personagens em cena.
"""

import pygame

from engine import superficies

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, SPRITE_POSITIONS, SPRITE_GROUND_Y, SPRITE_FADE_SPEED,
    SPRITE_DEPTHS, SPRITE_DEPTH_PADRAO, SPRITE_HORIZON_Y, SPRITE_DEPTH_SHADE,
    SPRITE_DEPTH_SPEED,
)


def escala_de_profundidade(profundidade, padrao=SPRITE_DEPTH_PADRAO):
    """Converte o "depth" do roteiro ("far", 0.5, None) em fator de escala."""
    if profundidade is None:
        return padrao
    if isinstance(profundidade, (int, float)) and not isinstance(profundidade, bool):
        return max(0.1, min(1.0, float(profundidade)))
    return SPRITE_DEPTHS.get(profundidade, padrao)


def _busto_distante(superficie, profundidade):
    """Cópia do busto no tamanho da profundidade, já com a névoa da distância."""
    largura = max(1, round(superficie.get_width() * profundidade))
    altura = max(1, round(superficie.get_height() * profundidade))
    # scale (vizinho mais próximo) e não smoothscale: nas profundidades nomeadas
    # a conta cai em 1x e 2x do canvas original e o pixel art continua duro.
    quadro = pygame.transform.scale(superficie, (largura, altura))

    sombra = 1.0 - SPRITE_DEPTH_SHADE * (1.0 - profundidade)
    if sombra < 1.0:
        tom = int(255 * sombra)
        tinta = pygame.Surface(quadro.get_size(), pygame.SRCALPHA)
        tinta.fill((tom, tom, tom, 255))
        quadro.blit(tinta, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    return quadro


class PersonagemEmCena:
    """Um sprite visível: qual imagem, onde, quão longe, e em que ponto do fade está."""

    def __init__(self, superficie, posicao, alpha=0.0, profundidade=SPRITE_DEPTH_PADRAO):
        self.superficie = superficie
        self.posicao = posicao          # Nome da posição ("left", "center"...)
        self.alpha = alpha              # 0-255, controla entrada/saída suave
        self.alvo = 255.0               # Para onde o alpha está indo
        self.removendo = False          # True = some da lista ao chegar em 0
        self.profundidade = profundidade        # 1.0 = perto; frações = longe
        self.profundidade_alvo = profundidade   # Para onde ele está caminhando
        self._cache = (None, None, None)        # (busto, profundidade, quadro pronto)
        self._fade = {}                         # Cópia reaproveitada durante o fade

    def quadro(self):
        """Imagem a desenhar agora — reduzida e escurecida se estiver ao fundo."""
        if self.profundidade >= 1.0:
            return self.superficie
        base, prof, pronto = self._cache
        atual = round(self.profundidade, 3)
        if base is not self.superficie or prof != atual:
            pronto = _busto_distante(self.superficie, atual)
            self._cache = (self.superficie, atual, pronto)
        return pronto

    def rect(self):
        """Retângulo na tela: centralizado na posição, base encostando no chão."""
        fracao_x = SPRITE_POSITIONS.get(self.posicao, 0.5)
        centro_x = int(SCREEN_WIDTH * fracao_x)
        # Quem encolhe também sobe um pouco, senão parece pequeno em vez de
        # distante. A base caminha da linha de apoio rumo à do horizonte.
        fracao_y = SPRITE_HORIZON_Y + (SPRITE_GROUND_Y - SPRITE_HORIZON_Y) * self.profundidade
        base_y = int(SCREEN_HEIGHT * fracao_y)
        return self.quadro().get_rect(midbottom=(centro_x, base_y))


class SpriteLayer:
    """Gerencia todos os personagens desenhados sobre o fundo."""

    def __init__(self, assets):
        self.assets = assets
        self.personagens = {}   # chave do personagem (ex.: "jefferson") -> PersonagemEmCena

    def mostrar(self, personagem, expressao, posicao="center", instantaneo=False,
                profundidade=None):
        """Coloca (ou atualiza) um personagem em cena."""
        asset_id = f"{personagem}_{expressao}"
        superficie = self.assets.sprite(asset_id)
        existente = self.personagens.get(personagem)

        if existente is not None:
            existente.superficie = superficie
            existente.posicao = posicao or existente.posicao
            existente.removendo = False
            existente.alvo = 255.0
            # Sem "depth" no nó, quem já está em cena não anda: só um show_sprite
            # que fala de profundidade manda o personagem se aproximar ou recuar.
            existente.profundidade_alvo = escala_de_profundidade(
                profundidade, existente.profundidade_alvo)
            if instantaneo:
                existente.profundidade = existente.profundidade_alvo
        else:
            # Quem ainda está saindo do mesmo lugar sai de vez: dois bustos
            # sobrepostos no mesmo ponto parecem um defeito, não uma transição.
            for chave, outro in list(self.personagens.items()):
                if outro.removendo and outro.posicao == posicao:
                    del self.personagens[chave]
            alpha_inicial = 255.0 if instantaneo else 0.0
            self.personagens[personagem] = PersonagemEmCena(
                superficie, posicao, alpha_inicial, escala_de_profundidade(profundidade))

    def esconder(self, personagem, instantaneo=False):
        """Faz o personagem sair de cena (com fade, salvo se instantaneo=True)."""
        atual = self.personagens.get(personagem)
        if atual is None:
            return
        if instantaneo:
            del self.personagens[personagem]
        else:
            atual.alvo = 0.0
            atual.removendo = True

    def limpar(self, instantaneo=True):
        """Tira todo mundo de cena (usado na virada de cena/noite)."""
        if instantaneo:
            self.personagens.clear()
        else:
            for personagem in list(self.personagens):
                self.esconder(personagem)

    def em_cena(self, personagem):
        """True se o personagem está visível agora."""
        return personagem in self.personagens

    def update(self, dt):
        """Avança os fades de entrada/saída e os passos de aproximação. dt em segundos."""
        for chave in list(self.personagens):
            item = self.personagens[chave]
            if item.alpha < item.alvo:
                item.alpha = min(item.alvo, item.alpha + SPRITE_FADE_SPEED * dt)
            elif item.alpha > item.alvo:
                item.alpha = max(item.alvo, item.alpha - SPRITE_FADE_SPEED * dt)

            passo = SPRITE_DEPTH_SPEED * dt
            if item.profundidade < item.profundidade_alvo:
                item.profundidade = min(item.profundidade_alvo, item.profundidade + passo)
            elif item.profundidade > item.profundidade_alvo:
                item.profundidade = max(item.profundidade_alvo, item.profundidade - passo)

            if item.removendo and item.alpha <= 0:
                del self.personagens[chave]

    def draw(self, tela):
        """Desenha do mais distante para o mais próximo, para quem está ao fundo ficar atrás."""
        for item in sorted(self.personagens.values(), key=lambda p: p.profundidade):
            quadro = item.quadro()
            if item.alpha >= 255:
                tela.blit(quadro, item.rect())
            else:
                tela.blit(superficies.com_alpha(quadro, item.alpha, item._fade), item.rect())
