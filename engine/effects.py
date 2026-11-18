"""
engine/effects.py — Efeitos visuais sobre a cena (nó "screen_effect" do roteiro).
"""

import math
import random

import pygame

from engine import superficies

from config import SCREEN_WIDTH, SCREEN_HEIGHT, AMBER, RED_FIRE, WHITE

SILHUETA_DURACAO = 3.5           # Segundos que o vulto fica na tela
JANELA_ESQUERDA = pygame.Rect(698, 116, 348, 268)   # Vão do vidro da janela em sala_esquerda


class EffectsLayer:
    """Guarda o estado de todos os efeitos ativos e os desenha por cima da cena."""

    def __init__(self, assets):
        self.assets = assets

        self.blackout = False
        self.blackout_alpha = 0.0        # 0-235, sobe/desce suavemente
        self.flash_alpha = 0.0
        self.shake_tempo = 0.0
        self.shake_forca = 0

        self.chuva_ativa = False
        self.gotas = []                  # [x, y, comprimento, velocidade]

        self.boitata_ativo = False
        self.chamas_ativas = False
        self.chamas_tempo = 0.0

        self.silhueta_tempo = 0.0        # Segundos restantes do vulto na janela

        self._vinheta = None             # Cache da vinheta procedural
        self._vinheta_escalada = (None, None)   # (asset original, versão 1280x720)
        self._silhueta = {}              # Cópia reaproveitada para o fade do vulto
        self._boitata_janela = None      # Recorte estático da janela com o Boitatá ao fundo

    def aplicar(self, nome, ligado=True):
        """Ponto de entrada usado pelo roteiro: aplicar('blackout')."""
        if nome == "blackout":
            self.blackout = ligado
        elif nome == "flash":
            self.flash_alpha = 255.0
        elif nome == "shake":
            self.shake_tempo, self.shake_forca = 0.6, 8
        elif nome == "chuva":
            self.definir_chuva(ligado)
        elif nome == "boitata":
            self.boitata_ativo = ligado
        elif nome == "chamas":
            self.chamas_ativas = ligado
            if ligado:
                self.chamas_tempo = 0.0
        elif nome == "silhueta":
            # Relâmpago + corte rápido para o vulto na janela
            self.silhueta_tempo = SILHUETA_DURACAO if ligado else 0.0
            self.flash_alpha = 255.0

    def encerrar_corte(self):
        """
        Close da janela e Boitatá pertencem ao momento em que aparecem:
        somem quando o cenário muda ou um personagem entra, para nunca
        ficarem desenhados por cima de alguém.
        """
        self.silhueta_tempo = 0.0
        self.boitata_ativo = False
        self.chamas_ativas = False
        self.chamas_ativas = False
        self.chamas_tempo = 0.0

    def definir_chuva(self, ligado):
        """Liga/desliga a chuva e sorteia as gotas iniciais."""
        self.chuva_ativa = ligado
        if ligado and not self.gotas:
            self.gotas = [
                [random.uniform(0, SCREEN_WIDTH), random.uniform(0, SCREEN_HEIGHT),
                 random.randint(8, 22), random.uniform(700, 1200)]
                for _ in range(180)
            ]

    def offset(self):
        """Deslocamento do tremor — a cena soma isto ao desenhar o mundo."""
        if self.shake_tempo <= 0:
            return (0, 0)
        return (random.randint(-self.shake_forca, self.shake_forca),
                random.randint(-self.shake_forca, self.shake_forca))

    def update(self, dt):
        """Avança todos os efeitos. dt em segundos."""
        alvo = 235.0 if self.blackout else 0.0
        if self.blackout_alpha < alvo:
            self.blackout_alpha = min(alvo, self.blackout_alpha + 220 * dt)
        elif self.blackout_alpha > alvo:
            self.blackout_alpha = max(alvo, self.blackout_alpha - 320 * dt)

        if self.flash_alpha > 0:
            self.flash_alpha = max(0.0, self.flash_alpha - 600 * dt)
        if self.shake_tempo > 0:
            self.shake_tempo = max(0.0, self.shake_tempo - dt)

        if self.chuva_ativa:
            for gota in self.gotas:
                gota[1] += gota[3] * dt
                if gota[1] > SCREEN_HEIGHT:
                    gota[0] = random.uniform(0, SCREEN_WIDTH)
                    gota[1] = -gota[2]

        if self.silhueta_tempo > 0:
            self.silhueta_tempo = max(0.0, self.silhueta_tempo - dt)

        if self.chamas_ativas:
            self.chamas_tempo += dt

    def draw_mundo(self, superficie):
        """Efeitos que ficam DENTRO do mundo (antes da interface): chuva."""
        if self.chuva_ativa:
            for x, y, comprimento, _ in self.gotas:
                pygame.draw.line(superficie, (200, 210, 235), (x, y), (x - 2, y + comprimento), 1)

    def draw_tela(self, tela):
        """Efeitos de tela cheia, desenhados antes da interface: blackout, vulto e flash."""
        if self.blackout_alpha > 0:
            tela.blit(self._camada_blackout(int(self.blackout_alpha)), (0, 0))
        if self.boitata_ativo:
            # O Boitatá é luz: brilha mesmo com a guarita no escuro
            self._desenhar_boitata(tela)
        if self.chamas_ativas:
            self._desenhar_chamas(tela)
        if self.silhueta_tempo > 0:
            # Por cima do blecaute: o relâmpago é que deixa ver a janela
            self._desenhar_silhueta(tela)
        if self.flash_alpha > 0:
            tela.blit(superficies.cortina(WHITE, self.flash_alpha), (0, 0))

    def _camada_blackout(self, alpha):
        """Escurece a tela deixando um halo de lamparina no centro."""
        if self.assets.existe("efeitos", "vinheta_lamparina"):
            imagem = self.assets.efeito("vinheta_lamparina")
            if self._vinheta_escalada[0] is not imagem:
                self._vinheta_escalada = (
                    imagem, pygame.transform.smoothscale(imagem, (SCREEN_WIDTH, SCREEN_HEIGHT)))
            camada = self._vinheta_escalada[1]
        else:
            camada = self._vinheta_procedural()
        # Camadas são cópias nossas (escala/procedural): mudar o alpha não toca no asset
        camada.set_alpha(alpha)
        return camada

    def _vinheta_procedural(self):
        """Vinheta feita por código: preto com clareira circular âmbar no centro."""
        if self._vinheta is not None:
            return self._vinheta
        camada = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        camada.fill((0, 0, 0, 255))
        centro = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40)
        for raio in range(340, 0, -4):
            fator = raio / 340
            alpha = int(255 * fator ** 1.6)
            cor = (int(AMBER[0] * 0.15), int(AMBER[1] * 0.12), 0, alpha)
            pygame.draw.circle(camada, cor, centro, raio)
        self._vinheta = camada
        return camada

    def _desenhar_silhueta(self, superficie):
        """Close da janela com o vulto: entra rápido, segura e some devagar."""
        if not self.assets.existe("efeitos", "silhueta_janela"):
            return
        decorrido = SILHUETA_DURACAO - self.silhueta_tempo
        alpha = min(1.0, decorrido / 0.15, self.silhueta_tempo / 1.0)
        imagem = superficies.com_alpha(self.assets.efeito("silhueta_janela"),
                                       255 * alpha, self._silhueta)
        # Acima da caixa de diálogo, centralizado
        superficie.blit(imagem, imagem.get_rect(midtop=(SCREEN_WIDTH // 2, 50)))

    def _desenhar_boitata(self, superficie):
        """Sprite estático na vertical sobrepondo a lua ao fundo da janela, sem animação."""
        if self._boitata_janela is None:
            self._boitata_janela = self._montar_janela_boitata()
        if self._boitata_janela is not None:
            superficie.blit(self._boitata_janela, JANELA_ESQUERDA.topleft)

    def _montar_janela_boitata(self):
        """Compõe o sprite do Boitatá na vertical ao longe, atrás da linha de árvores e sobre a lua."""
        if not self.assets.existe("efeitos", "boitata_feixe"):
            return None

        w_j, h_j = JANELA_ESQUERDA.size
        comp = pygame.Surface((w_j, h_j), pygame.SRCALPHA)

        arvores = None
        if self.assets.existe("backgrounds", "sala_esquerda"):
            fundo = self.assets.fundo("sala_esquerda")
            recorte = fundo.subsurface(JANELA_ESQUERDA)
            arvores = pygame.Surface((w_j, h_j), pygame.SRCALPHA)
            for y in range(h_j):
                for x in range(w_j):
                    r, gr, b, _ = recorte.get_at((x, y))
                    if b < 80:
                        arvores.set_at((x, y), (r, gr, b, 255))

        img_4x = self.assets.efeito("boitata_feixe")
        img_1x = pygame.transform.scale(img_4x, (105, 54))
        peq_base = pygame.transform.scale(img_1x, (54, 28))
        rot_logico = pygame.transform.rotate(peq_base, 48)
        rw, rh = rot_logico.get_size()

        for y in range(rh):
            for x in range(rw):
                r, gr, b, a = rot_logico.get_at((x, y))
                if a > 40:
                    rot_logico.set_at(
                        (x, y),
                        (int(r * 0.82), int(gr * 0.75), int(b * 0.85 + 15), 255)
                    )
                else:
                    rot_logico.set_at((x, y), (0, 0, 0, 0))

        sprite_distante = pygame.transform.scale(rot_logico, (rw * 4, rh * 4))
        pos_x = 189 - sprite_distante.get_width() // 2 - 12
        pos_y = -24
        comp.blit(sprite_distante, (pos_x, pos_y))
        if arvores is not None:
            comp.blit(arvores, (0, 0))
        return comp

    def _desenhar_chamas(self, superficie):
        """Labaredas em pixel art (grade 4x4) subindo ao redor das paredes da cabana."""
        lw, lh = 320, 180
        fogo = pygame.Surface((lw, lh), pygame.SRCALPHA)

        fogo_1 = (122, 30, 8, 235)
        fogo_2 = (196, 60, 16, 245)
        fogo_3 = (240, 122, 24, 255)
        fogo_4 = (255, 194, 60, 255)
        fogo_nuc = (255, 240, 160, 255)

        t = self.chamas_tempo
        subida = min(1.0, t / 0.8)

        calor = pygame.Surface((lw, lh), pygame.SRCALPHA)
        calor.fill((140, 28, 6, int(75 * subida)))
        fogo.blit(calor, (0, 0))

        for x in range(lw):
            dist_parede = min(x, lw - 1 - x) / (lw / 2)
            envelope_parede = 1.0 + 0.85 * ((1.0 - dist_parede) ** 1.6)
            onda = (
                math.sin(x * 0.18 + t * 7.0) * 9.0
                + math.sin(x * 0.43 - t * 11.0) * 6.0
                + math.cos(x * 0.09 + t * 5.0) * 7.0
            )
            h_col = max(0, int((48 + onda) * envelope_parede * subida))
            if h_col <= 0:
                continue
            y_base = lh - 1
            y_1 = max(0, y_base - h_col)
            y_2 = max(0, y_base - int(h_col * 0.82))
            y_3 = max(0, y_base - int(h_col * 0.58))
            y_4 = max(0, y_base - int(h_col * 0.32))
            y_5 = max(0, y_base - int(h_col * 0.14))
            pygame.draw.line(fogo, fogo_1, (x, y_base), (x, y_1))
            pygame.draw.line(fogo, fogo_2, (x, y_base), (x, y_2))
            pygame.draw.line(fogo, fogo_3, (x, y_base), (x, y_3))
            pygame.draw.line(fogo, fogo_4, (x, y_base), (x, y_4))
            pygame.draw.line(fogo, fogo_nuc, (x, y_base), (x, y_5))

        for i in range(45):
            sx = int((i * 73 + t * 18) % lw)
            sy = int((i * 41 - t * 45) % (lh - 30))
            cor_b = fogo_nuc if i % 3 == 0 else fogo_4
            fogo.set_at((sx, sy), cor_b)
            if sx + 1 < lw:
                fogo.set_at((sx + 1, sy), fogo_3)

        superficie.blit(pygame.transform.scale(fogo, (SCREEN_WIDTH, SCREEN_HEIGHT)), (0, 0))
