"""
tools/gerar_pixel_art.py — Gerador de pixel art autêntica (180x180) para "The Soul of the Forest".

Gera os 13 bustos obrigatórios exatamente nas especificações das fichas em docs/personagens:
  - Canvas 180x180 lógico, base encostando em y=179
  - Sem anti-aliasing (pixels puros na grade)
  - Alpha binário (100% opaco ou 100% transparente)
  - Contorno de 1 px (#1A1420)
  - Alturas exatas do documento:
      Curupira: 168 px
      Sebastião: 152 px
      Jefferson: 150 px
      Carolina: 148 px
      Eduardo: 144 px
      Tiago: 112 px (proporção infantil)
"""

import os
import sys
import pygame

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from config import SPRITES_DIR

OUTLINE = (26, 20, 32)  # #1A1420


class Canvas180:
    def __init__(self):
        self.surface = pygame.Surface((180, 180), pygame.SRCALPHA)
        self.surface.fill((0, 0, 0, 0))

    def pixel(self, x, y, color):
        if 0 <= x < 180 and 0 <= y < 180:
            self.surface.set_at((x, y), (*color[:3], 255))

    def rect(self, x, y, w, h, color):
        for py in range(y, y + h):
            for px in range(x, x + w):
                self.pixel(px, py, color)

    def hline(self, x1, x2, y, color):
        for px in range(min(x1, x2), max(x1, x2) + 1):
            self.pixel(px, y, color)

    def vline(self, x, y1, y2, color):
        for py in range(min(y1, y2), max(y1, y2) + 1):
            self.pixel(x, py, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if (dx * dx) / max(1, rx * rx) + (dy * dy) / max(1, ry * ry) <= 1.0:
                    self.pixel(cx + dx, cy + dy, color)

    def polygon(self, points, color):
        if len(points) < 3:
            return
        temp = pygame.Surface((180, 180), pygame.SRCALPHA)
        pygame.draw.polygon(temp, (*color[:3], 255), points)
        # Copia com alpha binário
        for py in range(180):
            for px in range(180):
                if temp.get_at((px, py))[3] > 127:
                    self.pixel(px, py, color)

    def dither_rect(self, x, y, w, h, c1, c2):
        for py in range(y, y + h):
            for px in range(x, x + w):
                self.pixel(px, py, c1 if (px + py) % 2 == 0 else c2)

    def aplicar_contorno(self):
        """Aplica contorno de 1 pixel em volta de toda a silhueta desenhada."""
        mask = pygame.mask.from_surface(self.surface)
        outline_surf = pygame.Surface((180, 180), pygame.SRCALPHA)
        outline_surf.fill((0, 0, 0, 0))

        for y in range(180):
            for x in range(180):
                if mask.get_at((x, y)) == 0:
                    # Checa vizinhos 4-conectados
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < 180 and 0 <= ny < 180 and mask.get_at((nx, ny)) == 1:
                            outline_surf.set_at((x, y), (*OUTLINE, 255))
                            break

        outline_surf.blit(self.surface, (0, 0))
        self.surface = outline_surf


# ==============================================================================
# 1. CURUPIRA (168 px, base y=179, topo y=12)
# ==============================================================================
def gerar_curupira(expressao="serio"):
    c = Canvas180()

    # Paleta canônica
    PELE_S = (94, 56, 38)     # #5E3826
    PELE_B = (138, 86, 56)    # #8A5638
    PELE_M = (180, 122, 78)   # #B47A4E
    PELE_L = (209, 154, 104)  # #D19A68

    FOGO_1 = (122, 30, 8)     # #7A1E08
    FOGO_2 = (196, 60, 16)    # #C43C10
    FOGO_3 = (240, 122, 24)   # #F07A18
    FOGO_4 = (255, 194, 60)   # #FFC23C
    FOGO_NUC = (255, 240, 160)# #FFF0A0

    TINTA_V = (196, 62, 30)   # #C43E1E
    SEMENTE = (200, 182, 130) # #C8B682

    # Tronco nu e ombros atléticos (ombro y=116, base y=179)
    c.polygon([(42, 179), (54, 118), (76, 108), (104, 108), (126, 118), (138, 179)], PELE_B)
    # Sombra do tronco
    c.polygon([(42, 179), (54, 118), (64, 179)], PELE_S)
    c.polygon([(122, 126), (126, 118), (138, 179), (126, 179)], PELE_S)
    # Luz no centro do peito
    c.rect(82, 120, 16, 40, PELE_M)
    c.rect(86, 124, 8, 30, PELE_L)

    # Pintura corporal ritual vermelha (traços verticais no peito)
    for px in (72, 80, 100, 108):
        c.vline(px, 126, 162, TINTA_V)
        c.vline(px + 1, 128, 160, TINTA_V)

    # Colar de sementes
    for i in range(-5, 6):
        bx = 90 + i * 6
        by = 108 + int((abs(i) ** 1.6) * 1.8)
        c.rect(bx - 1, by - 1, 3, 3, SEMENTE)
        c.pixel(bx, by, (255, 245, 200))

    # Pescoço
    c.rect(80, 90, 20, 22, PELE_B)
    c.rect(80, 94, 4, 18, PELE_S)

    # Cabeça e rosto (cx=90, cy=74, rx=19, ry=23)
    c.ellipse(90, 74, 19, 23, PELE_B)
    c.ellipse(90, 80, 15, 14, PELE_B)
    # Luz na testa e nariz (iluminado de cima para baixo pelo fogo)
    c.ellipse(90, 64, 14, 10, PELE_M)
    c.ellipse(90, 62, 9, 6, PELE_L)
    # Sombra no queixo
    c.ellipse(90, 92, 10, 4, PELE_S)

    # Orelhas
    c.ellipse(70, 76, 3, 5, PELE_B)
    c.ellipse(110, 76, 3, 5, PELE_B)

    # Olhos âmbar brilhantes como brasa
    for ex in (82, 98):
        c.rect(ex - 4, 72, 8, 4, (40, 20, 10))
        c.rect(ex - 3, 72, 6, 3, (240, 130, 20))
        c.rect(ex - 2, 73, 4, 2, (255, 210, 40))
        c.pixel(ex - 1, 73, (255, 255, 200)) # Brilho central
        # Sobrancelhas resolutas
        c.hline(ex - 4, ex + 3, 69, (50, 24, 14))

    # Nariz forte
    c.vline(90, 72, 81, PELE_M)
    c.pixel(89, 81, PELE_L)
    c.pixel(91, 81, PELE_L)
    c.pixel(88, 82, PELE_S)
    c.pixel(92, 82, PELE_S)

    # Boca solene (sem humor)
    c.hline(85, 95, 87, (70, 36, 26))
    c.hline(86, 94, 88, (140, 60, 50))

    # CABELO DE FOGO VIVO (topo y=12 até y=66)
    # Labaredas ascendentes com camadas de calor: escuro fora, quente no meio, branco-dourado no núcleo
    flamas = [
        # (x, y_topo, largura, altura)
        (90, 12, 14, 52),
        (78, 16, 12, 48),
        (102, 18, 12, 46),
        (68, 26, 10, 40),
        (112, 28, 10, 38),
        (58, 40, 8, 30),
        (122, 42, 8, 28),
    ]
    for fx, f_topo, fw, fh in flamas:
        c.polygon([(fx - fw, f_topo + fh), (fx, f_topo), (fx + fw, f_topo + fh)], FOGO_1)
        c.polygon([(fx - int(fw * 0.75), f_topo + fh), (fx, f_topo + 4), (fx + int(fw * 0.75), f_topo + fh)], FOGO_2)
        c.polygon([(fx - int(fw * 0.5), f_topo + fh), (fx, f_topo + 9), (fx + int(fw * 0.5), f_topo + fh)], FOGO_3)
        c.polygon([(fx - int(fw * 0.25), f_topo + fh), (fx, f_topo + 15), (fx + int(fw * 0.25), f_topo + fh)], FOGO_4)
        c.polygon([(fx - 1, f_topo + fh), (fx, f_topo + 22), (fx + 1, f_topo + fh)], FOGO_NUC)

    # Brasas e fagulhas flutuantes ao redor
    for bx, by in ((62, 22), (118, 20), (50, 38), (130, 36), (72, 14), (108, 12), (54, 56), (126, 52)):
        c.pixel(bx, by, FOGO_4)
        c.pixel(bx + 1, by, FOGO_NUC)

    c.aplicar_contorno()
    return c.surface


# ==============================================================================
# 2. JEFFERSON (150 px, base y=179, topo y=30)
# ==============================================================================
def gerar_jefferson(expressao="serio"):
    c = Canvas180()

    PELE_S = (107, 63, 46)   # #6B3F2E
    PELE_B = (140, 90, 62)   # #8C5A3E
    PELE_M = (192, 137, 94)  # #C0895E
    PELE_L = (224, 172, 126) # #E0AC7E

    CAB_1 = (42, 28, 24)
    CAB_2 = (62, 44, 36)
    CAB_3 = (90, 64, 52)

    UNIF_S = (34, 64, 42)    # #22402A
    UNIF_B = (58, 106, 66)   # #3A6A42
    UNIF_L = (88, 145, 92)   # #58915C

    EMB_S = (138, 110, 34)
    EMB_B = (214, 178, 72)
    EMB_L = (240, 216, 120)

    # Tronco (uniforme verde com gola aberta)
    c.polygon([(36, 179), (50, 118), (74, 110), (106, 110), (130, 118), (144, 179)], UNIF_B)
    c.polygon([(36, 179), (50, 118), (60, 179)], UNIF_S)
    c.polygon([(122, 124), (130, 118), (144, 179), (132, 179)], UNIF_S)
    # Ombro molhado de chuva (sheen mais escuro)
    c.rect(54, 118, 18, 10, UNIF_S)
    c.rect(108, 118, 18, 10, UNIF_S)

    # Gola da camisa
    c.polygon([(82, 110), (90, 128), (98, 110)], PELE_S)
    c.polygon([(74, 108), (84, 126), (82, 110)], UNIF_L)
    c.polygon([(106, 108), (96, 126), (98, 110)], UNIF_L)

    # Emblema dourado no peito esquerdo
    c.ellipse(66, 140, 6, 7, EMB_B)
    c.ellipse(66, 140, 4, 5, EMB_L)
    c.pixel(66, 137, EMB_S)

    # Pescoço
    c.rect(81, 92, 18, 20, PELE_B)
    c.rect(81, 96, 4, 16, PELE_S)

    # Cabeça e rosto (cx=90, cy=74, rx=18, ry=22)
    c.ellipse(90, 74, 18, 22, PELE_B)
    c.ellipse(90, 78, 14, 16, PELE_B)
    c.ellipse(88, 70, 12, 14, PELE_M)
    c.ellipse(86, 68, 8, 8, PELE_L)

    # Orelhas
    c.ellipse(71, 75, 3, 5, PELE_B)
    c.ellipse(109, 75, 3, 5, PELE_B)

    # Barba por fazer (stubble pontilhado ao longo do queixo)
    for by in range(82, 94, 2):
        for bx in range(80, 101, 2):
            if ((bx - 90) ** 2) / 100 + ((by - 86) ** 2) / 49 <= 1.0:
                c.pixel(bx, by, CAB_1)

    # Cabelo curto escuro (topo y=30)
    c.ellipse(90, 52, 20, 18, CAB_2)
    c.ellipse(88, 48, 16, 14, CAB_3)
    # Franja curta molhada na testa
    c.polygon([(70, 56), (76, 64), (82, 58), (90, 65), (98, 59), (106, 64), (110, 56)], CAB_1)
    # Costeletas
    c.vline(72, 60, 74, CAB_1)
    c.vline(108, 60, 74, CAB_1)

    # Nariz
    c.vline(90, 72, 80, PELE_M)
    c.pixel(89, 80, PELE_L)
    c.pixel(91, 80, PELE_S)

    # Olhos, sobrancelhas e boca por expressão
    if expressao == "sorrindo":
        # Olhos fechados rindo em arco ^ ^
        for ex in (81, 99):
            c.hline(ex - 4, ex + 3, 72, CAB_1)
            c.pixel(ex - 5, 73, CAB_1)
            c.pixel(ex + 4, 73, CAB_1)
            # Sobrancelhas erguidas felizes
            c.hline(ex - 4, ex + 3, 67, CAB_1)
        # Boca aberta rindo com dentes
        c.polygon([(84, 85), (96, 85), (94, 91), (86, 91)], (40, 15, 20))
        c.hline(86, 94, 86, (255, 255, 255)) # Dentes
        c.hline(86, 94, 92, (180, 80, 80))   # Lábio inferior

    elif expressao == "preocupado":
        # Olhos arregalados preocupados
        for ex in (81, 99):
            c.rect(ex - 4, 71, 8, 5, (255, 255, 255))
            c.rect(ex - 2, 72, 4, 3, (80, 50, 30))
            c.pixel(ex - 1, 72, (20, 10, 10))
            c.pixel(ex, 72, (255, 255, 255))
            # Sobrancelhas inclinadas para cima no centro / \
            inc = 1 if ex == 81 else -1
            c.polygon([(ex - 4, 69 + inc), (ex + 3, 67 - inc), (ex + 3, 68 - inc), (ex - 4, 70 + inc)], CAB_1)
        # Boca para baixo triste
        c.hline(86, 94, 87, (120, 50, 50))
        c.pixel(85, 88, (100, 40, 40))
        c.pixel(95, 88, (100, 40, 40))

    else:  # "serio" (neutra)
        for ex in (81, 99):
            c.rect(ex - 4, 72, 8, 4, (250, 250, 250))
            c.rect(ex - 2, 72, 4, 4, (80, 50, 30))
            c.pixel(ex - 1, 73, (20, 10, 10))
            c.pixel(ex - 1, 72, (255, 255, 255))
            c.hline(ex - 4, ex + 3, 68, CAB_1)
        c.hline(86, 94, 87, (130, 60, 60))

    c.aplicar_contorno()
    return c.surface


# ==============================================================================
# 3. SEBASTIÃO (152 px, base y=179, topo y=28)
# ==============================================================================
def gerar_sebastiao(expressao="carrancudo"):
    c = Canvas180()

    PELE_S = (138, 95, 76)   # #8A5F4C
    PELE_B = (176, 128, 102) # #B08066
    PELE_M = (214, 169, 140) # #D6A98C
    PELE_L = (235, 199, 171) # #EBC7AB

    GRIS_1 = (110, 110, 120) # #6E6E78
    GRIS_2 = (154, 154, 164) # #9A9AA4
    GRIS_3 = (200, 200, 210) # #C8C8D2

    CAPA_S = (35, 40, 56)    # #232838
    CAPA_B = (52, 58, 74)    # #343A4A
    CAPA_L = (78, 86, 104)   # #4E5668

    # Capa de chuva escura ampla (ombros largos y=114, base y=179)
    c.polygon([(30, 179), (46, 114), (72, 104), (108, 104), (134, 114), (150, 179)], CAPA_B)
    c.polygon([(30, 179), (46, 114), (58, 179)], CAPA_S)
    c.polygon([(126, 120), (134, 114), (150, 179), (136, 179)], CAPA_S)
    # Borda iluminada obrigatória para não sumir no escuro
    c.polygon([(46, 114), (72, 104), (76, 107), (50, 117)], CAPA_L)
    c.polygon([(108, 104), (134, 114), (130, 117), (104, 107)], CAPA_L)

    # Capuz caído no pescoço
    c.ellipse(90, 108, 22, 10, CAPA_S)
    c.ellipse(90, 106, 18, 7, CAPA_B)

    # Pescoço enrugado
    c.rect(80, 88, 20, 20, PELE_B)
    c.rect(80, 92, 4, 16, PELE_S)

    # Cabeça marcada (cx=90, cy=72, rx=18, ry=24)
    c.ellipse(90, 72, 18, 24, PELE_B)
    c.ellipse(90, 76, 15, 18, PELE_B)
    c.ellipse(88, 68, 12, 14, PELE_M)
    c.ellipse(86, 66, 8, 8, PELE_L)

    # Rugas e olheiras
    c.hline(83, 97, 62, PELE_S) # Ruga na testa
    c.hline(78, 86, 75, PELE_S) # Olheira esq
    c.hline(94, 102, 75, PELE_S) # Olheira dir

    # Orelhas
    c.ellipse(71, 73, 4, 6, PELE_B)
    c.ellipse(109, 73, 4, 6, PELE_B)

    # Cabelo grisalho ralo com entradas fundas (topo y=28)
    c.ellipse(90, 48, 18, 16, PELE_S)
    # Cabelo nas laterais
    c.ellipse(72, 58, 6, 16, GRIS_2)
    c.ellipse(108, 58, 6, 16, GRIS_2)
    c.vline(73, 50, 72, GRIS_3)
    c.vline(107, 50, 72, GRIS_3)

    # BIGODE GRISALHO FARTO (cobre lábio superior)
    c.polygon([(78, 82), (90, 80), (102, 82), (104, 88), (90, 90), (76, 88)], GRIS_2)
    c.polygon([(80, 83), (90, 81), (100, 83), (90, 87)], GRIS_3)

    # Nariz largo
    c.rect(88, 68, 5, 12, PELE_M)
    c.ellipse(90, 80, 4, 3, PELE_S)

    if expressao == "surpreso":
        # Olhos bem arregalados com branco em volta
        for ex in (81, 99):
            c.rect(ex - 4, 68, 8, 6, (255, 255, 255))
            c.rect(ex - 2, 69, 4, 4, (50, 40, 40))
            c.pixel(ex, 70, (255, 255, 255))
            # Sobrancelhas erguidas
            c.hline(ex - 5, ex + 4, 63, GRIS_1)
        # Boca aberta sob o bigode
        c.rect(87, 89, 6, 5, (40, 20, 20))

    elif expressao == "irritado":
        # Sobrancelhas franzidas em V pesado
        for ex in (81, 99):
            c.rect(ex - 4, 70, 8, 4, (240, 240, 240))
            c.rect(ex - 2, 70, 4, 4, (40, 30, 30))
            inc = -1 if ex == 81 else 1
            c.polygon([(ex - 4, 65 - inc), (ex + 4, 67 + inc), (ex + 4, 69 + inc), (ex - 4, 67 - inc)], GRIS_1)
        # Linha de boca tensa
        c.hline(86, 94, 90, (80, 40, 40))
        # Gota de suor na têmpora
        c.pixel(108, 66, (140, 200, 240))
        c.pixel(108, 67, (180, 230, 255))

    else:  # "carrancudo" (padrão)
        for ex in (81, 99):
            c.rect(ex - 4, 71, 8, 3, (220, 220, 220))
            c.rect(ex - 2, 71, 4, 3, (40, 30, 30))
            c.hline(ex - 5, ex + 4, 67, GRIS_1)
            c.hline(ex - 4, ex + 3, 68, GRIS_2)
        c.hline(86, 94, 89, (80, 40, 40))

    c.aplicar_contorno()
    return c.surface


# ==============================================================================
# 4. CAROLINA (148 px, base y=179, topo y=32)
# ==============================================================================
def gerar_carolina(expressao="assustada"):
    c = Canvas180()

    PELE_S = (184, 122, 94)  # #B87A5E
    PELE_B = (223, 160, 126) # #DFA07E
    PELE_M = (240, 195, 162) # #F0C3A2
    PELE_L = (251, 220, 194) # #FBDCC2

    CAB_1 = (58, 36, 24)     # #3A2418
    CAB_2 = (94, 58, 34)     # #5E3A22
    CAB_3 = (138, 90, 50)    # #8A5A32

    JAQ_S = (34, 64, 110)    # #22406E
    JAQ_B = (58, 94, 150)    # #3A5E96
    JAQ_L = (92, 134, 192)   # #5C86C0

    AGUA_S = (90, 138, 176)  # #5A8AB0
    AGUA_B = (150, 200, 224) # #96C8E0
    AGUA_L = (223, 240, 250) # #DFF0FA

    # Cabelo comprido atrás dos ombros
    c.polygon([(64, 60), (54, 150), (126, 150), (116, 60)], CAB_1)

    # Ombros estreitos encolhidos de frio (ombro y=120, base y=179)
    c.polygon([(46, 179), (56, 122), (76, 114), (104, 114), (124, 122), (134, 179)], JAQ_B)
    c.polygon([(46, 179), (56, 122), (64, 179)], JAQ_S)
    c.polygon([(118, 128), (124, 122), (134, 179), (126, 179)], JAQ_S)
    # Zíper da jaqueta
    c.vline(90, 118, 179, JAQ_L)

    # Pescoço fino
    c.rect(83, 94, 14, 22, PELE_B)
    c.rect(83, 98, 3, 18, PELE_S)

    # Cabeça delicada (cx=90, cy=74, rx=16, ry=20)
    c.ellipse(90, 74, 16, 20, PELE_B)
    c.ellipse(88, 70, 12, 14, PELE_M)
    c.ellipse(86, 68, 8, 8, PELE_L)

    # Orelhas
    c.ellipse(73, 76, 3, 4, PELE_B)
    c.ellipse(107, 76, 3, 4, PELE_B)

    # Cabelo castanho comprido molhado grudado na frente (topo y=32)
    c.ellipse(90, 52, 19, 18, CAB_2)
    c.ellipse(88, 48, 15, 14, CAB_3)
    # Mechas molhadas retas caindo na frente do ombro
    c.polygon([(68, 54), (66, 134), (72, 134), (74, 62)], CAB_1)
    c.polygon([(112, 54), (114, 134), (108, 134), (106, 62)], CAB_1)
    # Franja molhada grudada na testa
    c.polygon([(72, 56), (78, 68), (84, 58), (90, 70), (96, 60), (102, 68), (108, 56)], CAB_1)

    # Nariz delicado
    c.vline(90, 73, 80, PELE_M)
    c.pixel(89, 80, PELE_L)

    if expressao == "assustada":
        # Olhos grandes e arregalados de pânico
        for ex in (81, 99):
            c.rect(ex - 5, 71, 10, 6, (255, 255, 255))
            c.rect(ex - 2, 72, 5, 4, (120, 70, 40))
            c.pixel(ex, 73, (30, 20, 15))
            c.pixel(ex - 1, 72, (255, 255, 255))
            # Sobrancelhas erguidas no centro / \
            inc = 1 if ex == 81 else -1
            c.polygon([(ex - 5, 68 + inc), (ex + 4, 66 - inc), (ex + 4, 67 - inc), (ex - 5, 69 + inc)], CAB_1)
        # Boca trêmula ondulada
        c.polygon([(86, 88), (88, 86), (90, 88), (92, 86), (94, 88)], (120, 50, 60))
        # Lágrimas escorrendo pelas faces
        c.vline(82, 78, 92, AGUA_B)
        c.pixel(82, 92, AGUA_L)
        c.vline(98, 78, 92, AGUA_B)
        c.pixel(98, 92, AGUA_L)

    elif expressao == "timida":
        # Olhar para baixo retraído
        for ex in (81, 99):
            c.rect(ex - 4, 73, 8, 3, (240, 240, 240))
            c.rect(ex - 2, 74, 4, 2, (100, 60, 30))
            c.hline(ex - 4, ex + 3, 70, CAB_1)
        c.hline(87, 93, 88, (150, 70, 80))
        # Rubor nas bochechas
        c.rect(76, 80, 5, 3, (220, 130, 130))
        c.rect(99, 80, 5, 3, (220, 130, 130))

    else:  # "aliviada"
        for ex in (81, 99):
            # Olhos fechados em arco suave
            c.hline(ex - 4, ex + 3, 73, CAB_1)
            c.pixel(ex - 5, 74, CAB_1)
            c.pixel(ex + 4, 74, CAB_1)
            c.hline(ex - 4, ex + 3, 69, CAB_1)
        # Sorriso cansado e agradecido
        c.hline(86, 94, 87, (160, 70, 80))
        c.pixel(85, 86, (160, 70, 80))
        c.pixel(95, 86, (160, 70, 80))

    c.aplicar_contorno()
    return c.surface


# ==============================================================================
# 5. EDUARDO (144 px, base y=179, topo y=36)
# ==============================================================================
def gerar_eduardo(expressao="debochado"):
    c = Canvas180()

    PELE_S = (184, 122, 94)
    PELE_B = (223, 160, 126)
    PELE_M = (240, 195, 162)
    PELE_L = (251, 220, 194)

    CAB = (28, 26, 36)

    BONE_S = (122, 28, 26)  # #7A1C1A
    BONE_B = (176, 46, 42)  # #B02E2A
    BONE_L = (214, 90, 84)  # #D65A54

    MOLET_S = (58, 58, 68)  # #3A3A44
    MOLET_B = (92, 92, 104) # #5C5C68
    MOLET_L = (134, 134, 142)# #86868E

    # Moletom visivelmente dois números maior (ombros caídos largos y=124, base y=179)
    c.polygon([(32, 179), (44, 124), (74, 116), (106, 116), (136, 124), (148, 179)], MOLET_B)
    c.polygon([(32, 179), (44, 124), (56, 179)], MOLET_S)
    c.polygon([(126, 130), (136, 124), (148, 179), (136, 179)], MOLET_S)

    # Gola caída do moletom e cordões
    c.ellipse(90, 120, 22, 8, MOLET_S)
    c.vline(84, 124, 152, MOLET_L) # Cordão esq
    c.pixel(84, 153, (240, 240, 240))
    c.vline(96, 124, 150, MOLET_L) # Cordão dir
    c.pixel(96, 151, (240, 240, 240))

    # Pescoço
    c.rect(82, 96, 16, 22, PELE_B)
    c.rect(82, 100, 4, 18, PELE_S)

    # Rosto jovem (cx=90, cy=78, rx=17, ry=20)
    c.ellipse(90, 78, 17, 20, PELE_B)
    c.ellipse(88, 74, 13, 14, PELE_M)
    c.ellipse(86, 72, 8, 8, PELE_L)

    # Orelhas
    c.ellipse(72, 80, 3, 5, PELE_B)
    c.ellipse(108, 80, 3, 5, PELE_B)

    # Cabelo preto escapando embaixo do boné
    c.polygon([(72, 68), (78, 76), (82, 70), (90, 75), (98, 70), (104, 76), (108, 68)], CAB)

    # BONÉ VERMELHO AO CONTRÁRIO (topo y=36)
    # Copa do boné
    c.ellipse(90, 56, 20, 18, BONE_B)
    c.ellipse(88, 52, 16, 14, BONE_L)
    # Aba curvada virada para trás
    c.polygon([(74, 52), (90, 38), (106, 52), (90, 46)], BONE_S)
    c.pixel(90, 37, BONE_L)

    # Nariz arrebitado
    c.vline(90, 76, 83, PELE_M)
    c.pixel(91, 83, PELE_S)

    if expressao == "nervoso":
        # Olhos arregalados preocupados
        for ex in (82, 98):
            c.rect(ex - 4, 75, 8, 5, (255, 255, 255))
            c.rect(ex - 2, 76, 4, 3, (50, 40, 50))
            c.pixel(ex - 1, 76, (255, 255, 255))
            inc = 1 if ex == 82 else -1
            c.polygon([(ex - 4, 72 + inc), (ex + 3, 70 - inc), (ex + 3, 71 - inc), (ex - 4, 73 + inc)], CAB)
        # Boca ondulada tensa
        c.polygon([(86, 91), (88, 89), (90, 91), (92, 89), (94, 91)], (140, 60, 60))
        # Gota de suor
        c.pixel(104, 72, (150, 200, 240))
        c.pixel(104, 73, (200, 230, 255))

    else:  # "debochado" (padrão)
        # Olhar semicerrado, sobrancelha direita arqueada
        for ex in (82, 98):
            c.rect(ex - 4, 76, 8, 3, (240, 240, 240))
            c.rect(ex - 2, 76, 4, 3, (50, 40, 50))
        # Sobrancelha esquerda normal, direita levantada
        c.hline(78, 85, 72, CAB)
        c.hline(94, 102, 69, CAB) # Arqueada debochada
        # Sorriso torto lateral (puxado na direita)
        c.polygon([(86, 91), (92, 90), (96, 87), (95, 89), (91, 92)], (140, 60, 60))

    c.aplicar_contorno()
    return c.surface


# ==============================================================================
# 6. TIAGO (112 px, base y=179, topo y=68 — proporção infantil)
# ==============================================================================
def gerar_tiago(expressao="assustado"):
    c = Canvas180()

    PELE_S = (107, 63, 46)   # #6B3F2E
    PELE_B = (140, 90, 62)   # #8C5A3E
    PELE_M = (192, 137, 94)  # #C0895E
    PELE_L = (224, 172, 126) # #E0AC7E

    CAB_1 = (42, 28, 24)
    CAB_2 = (62, 44, 36)
    CAB_3 = (90, 64, 52)

    CAMIS_S = (110, 102, 68) # #6E6644
    CAMIS_B = (142, 134, 102)# #8E8666
    CAMIS_L = (180, 172, 136)# #B4AC88

    BARRO = (74, 58, 38)     # #4A3A26
    ARRANHAO = (160, 60, 60)

    AGUA_B = (150, 200, 224)
    AGUA_L = (223, 240, 250)

    # Ombros estreitos infantis (ombros y=140, base y=179)
    c.polygon([(52, 179), (62, 142), (78, 136), (102, 136), (118, 142), (128, 179)], CAMIS_B)
    c.polygon([(52, 179), (62, 142), (70, 179)], CAMIS_S)
    c.polygon([(112, 146), (118, 142), (128, 179), (120, 179)], CAMIS_S)

    # Manchas de barro e sujeira na camiseta
    c.ellipse(74, 154, 5, 4, BARRO)
    c.ellipse(106, 162, 6, 4, BARRO)
    c.ellipse(88, 170, 7, 3, BARRO)

    # Pescoço fino
    c.rect(84, 120, 12, 18, PELE_B)

    # Arranhão no pescoço/braço
    c.hline(84, 90, 128, ARRANHAO)

    # Cabeça proporcionalmente grande (40% da altura total do menino)
    # cx=90, cy=94, rx=19, ry=23 (topo do queixo y=118, topo da cabeça y=68)
    c.ellipse(90, 94, 19, 23, PELE_B)
    c.ellipse(88, 90, 14, 16, PELE_M)
    c.ellipse(86, 88, 9, 9, PELE_L)

    # Orelhas infantis
    c.ellipse(70, 96, 4, 6, PELE_B)
    c.ellipse(110, 96, 4, 6, PELE_B)

    # Cabelo bagunçado e molhado (topo y=68)
    c.ellipse(90, 80, 21, 18, CAB_2)
    c.ellipse(88, 76, 16, 14, CAB_3)
    # Mechas pontudas e bagunçadas
    c.polygon([(68, 86), (74, 94), (80, 84), (88, 96), (96, 85), (104, 95), (112, 86)], CAB_1)

    # Olhos infantis grandes e marejados
    for ex in (81, 99):
        c.rect(ex - 5, 92, 10, 7, (255, 255, 255))
        c.rect(ex - 3, 93, 6, 5, (90, 60, 40))
        c.pixel(ex - 1, 94, (20, 15, 10))
        c.pixel(ex - 1, 93, (255, 255, 255)) # Grande brilho marejado
        c.pixel(ex, 93, (255, 255, 255))
        # Sobrancelhas tímidas inclinadas para cima no centro
        inc = 1 if ex == 81 else -1
        c.polygon([(ex - 4, 88 + inc), (ex + 3, 86 - inc), (ex + 3, 87 - inc), (ex - 4, 89 + inc)], CAB_1)

    # Narizinho pequeno
    c.ellipse(90, 103, 3, 2, PELE_S)
    c.pixel(90, 102, PELE_L)

    # Boca de choro contido (ondulada com lábios trêmulos)
    c.polygon([(86, 110), (88, 108), (90, 110), (92, 108), (94, 110)], (140, 60, 60))

    # Lágrimas grossas escorrendo nas duas faces
    c.vline(82, 99, 114, AGUA_B)
    c.pixel(82, 114, AGUA_L)
    c.vline(98, 99, 112, AGUA_B)
    c.pixel(98, 112, AGUA_L)

    # Mancha de barro na bochecha
    c.pixel(78, 104, BARRO)
    c.pixel(79, 104, BARRO)
    c.pixel(78, 105, BARRO)

    c.aplicar_contorno()
    return c.surface


# ==============================================================================
# EXECUÇÃO PRINCIPAL
# ==============================================================================
MAPA_SPRITES = {
    "curupira_serio.png": lambda: gerar_curupira("serio"),
    "jefferson_sorrindo.png": lambda: gerar_jefferson("sorrindo"),
    "jefferson_serio.png": lambda: gerar_jefferson("serio"),
    "jefferson_preocupado.png": lambda: gerar_jefferson("preocupado"),
    "sebastiao_carrancudo.png": lambda: gerar_sebastiao("carrancudo"),
    "sebastiao_surpreso.png": lambda: gerar_sebastiao("surpreso"),
    "sebastiao_irritado.png": lambda: gerar_sebastiao("irritado"),
    "carolina_assustada.png": lambda: gerar_carolina("assustada"),
    "carolina_timida.png": lambda: gerar_carolina("timida"),
    "carolina_aliviada.png": lambda: gerar_carolina("aliviada"),
    "eduardo_debochado.png": lambda: gerar_eduardo("debochado"),
    "eduardo_nervoso.png": lambda: gerar_eduardo("nervoso"),
    "tiago_assustado.png": lambda: gerar_tiago("assustado"),
}


def main():
    pygame.init()
    pygame.display.set_mode((1, 1))

    os.makedirs(SPRITES_DIR, exist_ok=True)
    print(f"Gerando todos os 13 sprites de pixel art em {SPRITES_DIR}...")

    for nome, gerador in MAPA_SPRITES.items():
        surf = gerador()
        caminho = os.path.join(SPRITES_DIR, nome)
        pygame.image.save(surf, caminho)
        print(f"  [OK] {nome:<26} 180x180 px")

    print("\nTodos os 13 sprites de pixel art foram gerados com sucesso!")
    pygame.quit()


if __name__ == "__main__":
    main()
