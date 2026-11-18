"""
tools/gerar_sprites.py — Gera os bustos dos personagens em estilo cartoon.

    python tools/gerar_sprites.py             # gera todos
    python tools/gerar_sprites.py jefferson   # só um personagem

Técnica: tudo é desenhado num canvas de 2048x2048 (supersampling 2x) e reduzido
para 1024x1024 no final — as bordas saem suaves, sem serrilhado, dando o
acabamento de ilustração em vez de pixel art. As sombras são camadas
desfocadas recortadas pela silhueta, e o contorno de tinta é gerado a partir da
própria silhueta do personagem.

A arte é paramétrica: cada personagem é uma receita (paleta de pele, cabelo,
roupa) e cada expressão é uma combinação de olho + sobrancelha + boca. Para
mexer num rosto, edite a receita em PERSONAGENS e rode de novo.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame  # noqa: E402

from config import SPRITES_DIR, BASE_DIR  # noqa: E402

BASE = 1024          # Tamanho final do PNG
SS = 2               # Supersampling: desenha em 2048 e reduz
LADO = BASE * SS
TINTA = (34, 26, 34)          # Cor do contorno


# --------------------------------------------------------------- utilitários
def e(valor):
    """Converte coordenada do espaço de projeto (1024) para o canvas real."""
    return int(round(valor * SS))


def camada():
    """Camada transparente do tamanho do canvas."""
    return pygame.Surface((LADO, LADO), pygame.SRCALPHA)


def elipse(sup, cx, cy, rx, ry, cor, espessura=0):
    pygame.draw.ellipse(sup, cor, pygame.Rect(e(cx - rx), e(cy - ry), e(rx * 2), e(ry * 2)),
                        e(espessura) if espessura else 0)


def poligono(sup, pontos, cor):
    pygame.draw.polygon(sup, cor, [(e(x), e(y)) for x, y in pontos])


def linha(sup, pontos, cor, espessura):
    pygame.draw.lines(sup, cor, False, [(e(x), e(y)) for x, y in pontos], e(espessura))


def desfocar(sup, fator=28):
    """Desfoque barato: reduz e amplia de volta (aproxima um gaussiano)."""
    pequeno = pygame.transform.smoothscale(sup, (max(1, LADO // fator), max(1, LADO // fator)))
    return pygame.transform.smoothscale(pequeno, (LADO, LADO))


def recortar(sup, mascara):
    """Mantém só a parte da camada que cai dentro da silhueta."""
    sup.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return sup


def tom(cor, fator):
    """Clareia (fator > 1) ou escurece (fator < 1) uma cor."""
    return tuple(max(0, min(255, int(c * fator))) for c in cor[:3])


def arco(cx, cy, rx, ry, ini, fim, passos=24):
    """Lista de pontos de um arco elíptico (ângulos em graus)."""
    return [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))
            for a in (ini + (fim - ini) * i / passos for i in range(passos + 1))]


# ------------------------------------------------------------------- paletas
PELE = {
    "clara":  (238, 194, 166),
    "media":  (206, 152, 114),
    "morena": (158, 108, 78),
    "idosa":  (218, 176, 150),
}
CABELO = {
    "castanho_escuro": (62, 44, 36),
    "grisalho":        (172, 172, 180),
    "castanho":        (110, 72, 44),
    "preto":           (44, 40, 52),
    "fogo":            (240, 110, 26),
}
OLHOS = {
    "castanho": (96, 62, 36),
    "mel":      (150, 106, 48),
    "verde":    (88, 122, 74),
    "escuro":   (58, 44, 40),
    "fogo":     (240, 158, 40),
}
ROUPAS = {
    "uniforme_verde": (58, 106, 66),
    "poncho_escuro":  (52, 58, 74),
    "jaqueta_azul":   (58, 88, 134),
    "moletom_cinza":  (98, 98, 110),
    "camiseta_suja":  (146, 136, 106),
    "pele_curupira":  (158, 108, 78),
}


class Medidas:
    """Pontos-chave do busto. A criança tem cabeça maior e ombro estreito."""

    def __init__(self, crianca=False):
        self.crianca = crianca
        self.cx = 512
        if crianca:
            self.cabeca_cy, self.cabeca_rx, self.cabeca_ry = 372, 208, 222
            self.ombro_y, self.larg_ombro, self.larg_base = 730, 470, 720
        else:
            self.cabeca_cy, self.cabeca_rx, self.cabeca_ry = 372, 192, 208
            self.ombro_y, self.larg_ombro, self.larg_base = 706, 610, 900
        self.queixo = self.cabeca_cy + self.cabeca_ry * 0.98
        self.topo = self.cabeca_cy - self.cabeca_ry
        self.olho_y = self.cabeca_cy + (34 if crianca else 26)
        self.olho_dx = 88 if crianca else 84
        self.nariz_y = self.olho_y + (78 if crianca else 88)
        self.boca_y = self.olho_y + (112 if crianca else 126)


# -------------------------------------------------------------------- corpo
def silhueta_corpo(sup, m, cor_pele, cor_roupa):
    """Tronco, pescoço, cabeça e orelhas em cores chapadas."""
    # Tronco: uma silhueta só, com os ombros arredondados por arcos
    meio_ombro = m.larg_ombro / 2
    meio_base = m.larg_base / 2
    raio = 96 if not m.crianca else 78
    contorno = (arco(m.cx - meio_ombro + raio, m.ombro_y + raio, raio, raio, 180, 270, 14)
                + arco(m.cx + meio_ombro - raio, m.ombro_y + raio, raio, raio, 270, 360, 14)
                + [(m.cx + meio_base, 1024), (m.cx - meio_base, 1024)])
    poligono(sup, contorno, cor_roupa)

    # Pescoço
    largura_pescoco = 78 if not m.crianca else 66
    poligono(sup, [(m.cx - largura_pescoco, m.queixo - 70), (m.cx + largura_pescoco, m.queixo - 70),
                   (m.cx + largura_pescoco + 14, m.ombro_y + 30),
                   (m.cx - largura_pescoco - 14, m.ombro_y + 30)], cor_pele)

    # Orelhas
    for lado in (-1, 1):
        elipse(sup, m.cx + lado * (m.cabeca_rx - 6), m.cabeca_cy + 34, 30, 44, cor_pele)

    # Cabeça: crânio + mandíbula (duas elipses formam o ovo do rosto)
    elipse(sup, m.cx, m.cabeca_cy, m.cabeca_rx, m.cabeca_ry, cor_pele)
    elipse(sup, m.cx, m.cabeca_cy + m.cabeca_ry * 0.34, m.cabeca_rx * 0.86,
           m.cabeca_ry * 0.72, cor_pele)


def sombrear(alvo, mascara, m, cor_pele, cor_roupa):
    """Volume: sombras e luzes suaves recortadas pela silhueta."""
    sombra = camada()
    escuro = (*tom(cor_pele, 0.80), 115)
    # Lateral direita do rosto
    elipse(sombra, m.cx + m.cabeca_rx * 0.62, m.cabeca_cy + 20,
           m.cabeca_rx * 0.5, m.cabeca_ry * 0.82, escuro)
    # Sombra do queixo no pescoço
    elipse(sombra, m.cx, m.queixo + 80, 76, 24, (*tom(cor_pele, 0.70), 90))
    # Testa sombreada pela raiz do cabelo
    elipse(sombra, m.cx, m.topo + 70, m.cabeca_rx * 0.9, 66, (*tom(cor_pele, 0.78), 110))
    # Vinco do tronco
    elipse(sombra, m.cx + m.larg_base * 0.3, m.ombro_y + 200,
           m.larg_base * 0.22, 190, (*tom(cor_roupa, 0.6), 170))
    alvo.blit(recortar(desfocar(sombra, 26), mascara), (0, 0))

    luz = camada()
    elipse(luz, m.cx - m.cabeca_rx * 0.42, m.cabeca_cy - 26,
           m.cabeca_rx * 0.44, m.cabeca_ry * 0.6, (*tom(cor_pele, 1.16), 150))
    elipse(luz, m.cx - m.larg_base * 0.26, m.ombro_y + 170,
           m.larg_base * 0.2, 170, (*tom(cor_roupa, 1.3), 120))
    alvo.blit(recortar(desfocar(luz, 30), mascara), (0, 0))


# ------------------------------------------------------------- traços do rosto
def desenhar_olhos(sup, m, tipo, cor_iris, cor_pele):
    """
    Olhos em formato de amêndoa. A esclera e a íris são desenhadas numa camada
    à parte e recortadas pela silhueta do olho — assim a pálpebra não precisa
    ser um retângulo de pele por cima (que aparecia como um bloco no rosto).
    """
    alturas = {"arregalado": (36, 30), "aberto": (28, 26), "semi": (17, 22)}
    for lado in (-1, 1):
        cx, cy = m.cx + lado * m.olho_dx, m.olho_y
        rx = 48

        if tipo == "feliz":
            # Olho fechado sorrindo: arco para cima, com cílio na ponta
            linha(sup, arco(cx, cy + 12, 44, 30, 200, 340, 20), TINTA, 9)
            linha(sup, [(cx + lado * 46, cy - 6), (cx + lado * 62, cy - 16)], TINTA, 6)
            continue

        cima, baixo = alturas[tipo]
        amendoa = arco(cx, cy, rx, cima, 180, 360, 22) + arco(cx, cy, rx, baixo, 0, 180, 22)

        olho = camada()
        elipse(olho, cx, cy, rx + 4, max(cima, baixo) + 8, (250, 248, 244))
        elipse(olho, cx, cy + 2, 27, 27, cor_iris)
        elipse(olho, cx, cy + 2, 27, 27, tom(cor_iris, 0.5), 4)
        elipse(olho, cx, cy + 2, 13, 13, (26, 22, 28))
        elipse(olho, cx - 10, cy - 9, 10, 10, (255, 255, 255))
        elipse(olho, cx + 9, cy + 11, 5, 5, (255, 255, 255, 170))
        # Sombra da pálpebra dentro do olho
        elipse(olho, cx, cy - cima, rx, 16, (0, 0, 0, 55))

        recorte = camada()
        poligono(recorte, amendoa, (255, 255, 255, 255))
        sup.blit(recortar(olho, recorte), (0, 0))

        # Traço da pálpebra superior (cílios) e dobra suave em cima
        linha(sup, arco(cx, cy, rx, cima, 181, 359, 22), TINTA, 9)
        linha(sup, arco(cx, cy - 12, rx - 8, cima, 195, 345, 16), (*tom(cor_pele, 0.66), 130), 5)
        # Pálpebra inferior
        linha(sup, arco(cx, cy, rx - 4, baixo, 12, 168, 16), (*tom(cor_pele, 0.6), 140), 4)


def desenhar_sobrancelhas(sup, m, tipo, cor):
    """Sobrancelhas em forma de gota, inclinadas conforme a expressão."""
    base_y = m.olho_y - 62
    for lado in (-1, 1):
        cx = m.cx + lado * m.olho_dx
        interno, externo = cx + lado * -46, cx + lado * 50
        alt_int, alt_ext = base_y, base_y + 4
        if tipo == "brava":
            alt_int, alt_ext = base_y + 26, base_y - 6
        elif tipo == "preocupada":
            alt_int, alt_ext = base_y - 22, base_y + 16
        elif tipo == "erguida":
            alt_int, alt_ext = base_y - 26, base_y - 18
        poligono(sup, [(interno, alt_int - 3), (externo, alt_ext - 1),
                       (externo, alt_ext + 9), (interno, alt_int + 14)], cor)


def desenhar_nariz(sup, m, cor_pele):
    """Nariz: sombra estreita num lado do dorso, ponta com luz e narinas discretas."""
    sombra = camada()
    poligono(sombra, [(m.cx + 10, m.nariz_y - 60), (m.cx + 22, m.nariz_y + 2),
                      (m.cx + 4, m.nariz_y + 6)], (*tom(cor_pele, 0.8), 90))
    elipse(sombra, m.cx, m.nariz_y + 10, 22, 11, (*tom(cor_pele, 0.78), 80))
    sup.blit(desfocar(sombra, 60), (0, 0))
    elipse(sup, m.cx - 2, m.nariz_y - 2, 17, 11, (*tom(cor_pele, 1.09), 135))
    for lado in (-1, 1):
        elipse(sup, m.cx + lado * 18, m.nariz_y + 11, 6, 4, (*tom(cor_pele, 0.62), 175))


def desenhar_boca(sup, m, tipo, cor_pele):
    """Lábios com dois tons; boca aberta ganha interior e dentes."""
    cx, cy = m.cx, m.boca_y
    labio = (150, 74, 78)
    labio_claro = (198, 112, 110)
    interior = (96, 40, 48)

    if tipo == "sorriso":
        pontos = arco(cx, cy - 12, 62, 34, 25, 155, 22)
        linha(sup, pontos, TINTA, 8)
        poligono(sup, pontos + [(cx + 40, cy + 20), (cx - 40, cy + 20)], labio_claro)
        linha(sup, arco(cx, cy - 6, 44, 30, 30, 150, 16), (*tom(labio, 0.8), 150), 5)
    elif tipo == "sorriso_grande":
        boca_pts = arco(cx, cy - 26, 78, 66, 18, 162, 26)
        poligono(sup, boca_pts + [(cx - 74, cy - 20)], interior)
        poligono(sup, arco(cx, cy - 26, 74, 40, 20, 160, 20) + [(cx - 70, cy - 24)],
                 (252, 250, 246))                                   # dentes de cima
        linha(sup, boca_pts, TINTA, 8)
        elipse(sup, cx, cy + 24, 46, 16, labio_claro)               # lábio inferior
    elif tipo == "aberta":
        elipse(sup, cx, cy, 42, 54, interior)
        elipse(sup, cx, cy - 34, 36, 16, (252, 250, 246))
        elipse(sup, cx, cy, 42, 54, TINTA, 7)
    elif tipo == "neutra":
        linha(sup, arco(cx, cy - 10, 46, 14, 30, 150, 18), TINTA, 7)
        elipse(sup, cx, cy + 8, 34, 12, (*labio_claro, 210))
        linha(sup, arco(cx, cy + 2, 36, 12, 25, 155, 14), (*tom(labio, 0.9), 130), 3)
    elif tipo == "brava":
        poligono(sup, arco(cx, cy + 28, 52, 28, 210, 330, 18) + [(cx + 38, cy + 32)], labio)
        linha(sup, arco(cx, cy + 28, 54, 30, 208, 332, 18), TINTA, 8)
    elif tipo == "triste":
        elipse(sup, cx, cy + 4, 38, 13, labio_claro)
        linha(sup, arco(cx, cy + 20, 42, 20, 212, 328, 16), TINTA, 7)
    elif tipo == "torta":
        linha(sup, [(cx - 54, cy + 10), (cx - 10, cy + 16), (cx + 30, cy - 4), (cx + 56, cy - 26)],
              TINTA, 9)
        elipse(sup, cx - 4, cy + 24, 34, 12, labio_claro)
    elif tipo == "ondulada":
        elipse(sup, cx, cy + 22, 30, 11, labio_claro)
        pontos = [(cx - 42 + i * 21, cy + (11 if i % 2 else -7)) for i in range(5)]
        linha(sup, pontos, TINTA, 8)


def desenhar_extras(sup, m, lista, cor_pele):
    """Gota de suor, lágrimas e rubor."""
    if "suor" in lista:
        x, y = m.cx + m.cabeca_rx - 40, m.topo + 96
        poligono(sup, [(x, y - 34), (x + 17, y + 10), (x - 17, y + 10)], (146, 206, 236))
        elipse(sup, x, y + 8, 18, 16, (146, 206, 236))
        elipse(sup, x - 6, y + 2, 6, 5, (232, 248, 255))
    if "lagrima" in lista:
        for lado in (-1, 1):
            x = m.cx + lado * (m.olho_dx + 30)
            elipse(sup, x, m.olho_y + 46, 15, 24, (150, 208, 240, 235))
            elipse(sup, x - 4, m.olho_y + 38, 5, 8, (240, 252, 255, 230))
    if "rubor" in lista:
        rubor = camada()
        for lado in (-1, 1):
            elipse(rubor, m.cx + lado * 126, m.olho_y + 62, 38, 20, (222, 130, 122, 95))
        sup.blit(desfocar(rubor, 52), (0, 0))


# ------------------------------------------------------------------- cabelo
def cabelo_atras(sup, m, estilo, cor):
    """Volume de cabelo desenhado ANTES da cabeça (fica por trás)."""
    if estilo == "longo":
        escuro = tom(cor, 0.7)
        poligono(sup, [(m.cx - m.cabeca_rx - 34, m.topo + 70),
                       (m.cx + m.cabeca_rx + 34, m.topo + 70),
                       (m.cx + m.cabeca_rx + 62, m.ombro_y + 60),
                       (m.cx + m.cabeca_rx - 10, m.ombro_y + 90),
                       (m.cx - m.cabeca_rx + 10, m.ombro_y + 90),
                       (m.cx - m.cabeca_rx - 62, m.ombro_y + 60)], escuro)
        elipse(sup, m.cx, m.cabeca_cy - 30, m.cabeca_rx + 30, m.cabeca_ry + 20, escuro)
    elif estilo == "fogo":
        brilho = camada()
        elipse(brilho, m.cx, m.topo + 30, m.cabeca_rx + 40, 140, (255, 130, 30, 120))
        sup.blit(desfocar(brilho, 22), (0, 0))


def franja(sup, m, cor, mechas):
    """
    Franja em mechas pontudas sobre a testa.
    mechas: lista de (posição relativa -1..1, comprimento em px).
    """
    largura = m.cabeca_rx + 14
    pontos = [(m.cx - largura, m.topo + 40)]
    for i, (frac, comprimento) in enumerate(mechas):
        x = m.cx + frac * largura
        pontos.append((x, m.topo + comprimento))                 # ponta da mecha
        if i < len(mechas) - 1:
            prox = m.cx + mechas[i + 1][0] * largura
            pontos.append(((x + prox) / 2, m.topo + 56))          # vão entre mechas
    pontos.append((m.cx + largura, m.topo + 40))
    poligono(sup, pontos, cor)


def cabelo_frente(sup, m, estilo, cor):
    """Cabelo que cobre a testa e emoldura o rosto."""
    escuro, claro = tom(cor, 0.72), tom(cor, 1.22)

    if estilo == "curto":
        elipse(sup, m.cx, m.topo + 118, m.cabeca_rx + 14, 126, cor)
        elipse(sup, m.cx, m.topo + 96, m.cabeca_rx + 6, 96, cor)
        franja(sup, m, cor, [(-1.0, 96), (-0.55, 132), (-0.05, 102), (0.45, 136), (1.0, 92)])
        for lado in (-1, 1):        # costeletas curtas
            poligono(sup, [(m.cx + lado * (m.cabeca_rx - 16), m.topo + 132),
                           (m.cx + lado * (m.cabeca_rx + 12), m.topo + 126),
                           (m.cx + lado * (m.cabeca_rx + 2), m.cabeca_cy + 10)], escuro)
        linha(sup, arco(m.cx - 24, m.topo + 118, 118, 58, 205, 305, 14), claro, 11)

    elif estilo == "longo":
        elipse(sup, m.cx, m.topo + 128, m.cabeca_rx + 26, 140, cor)
        elipse(sup, m.cx, m.topo + 100, m.cabeca_rx + 14, 104, cor)
        for lado in (-1, 1):        # mechas laterais afinando até o ombro
            poligono(sup, [(m.cx + lado * (m.cabeca_rx - 20), m.topo + 84),
                           (m.cx + lado * (m.cabeca_rx + 30), m.topo + 150),
                           (m.cx + lado * (m.cabeca_rx + 20), m.ombro_y + 44),
                           (m.cx + lado * (m.cabeca_rx - 34), m.ombro_y + 12)], cor)
        franja(sup, m, cor, [(-1.0, 112), (-0.5, 152), (0.1, 118), (0.6, 148), (1.0, 108)])
        linha(sup, arco(m.cx - 20, m.topo + 128, 128, 66, 205, 310, 16), claro, 12)

    elif estilo == "ralo":
        for lado in (-1, 1):
            elipse(sup, m.cx + lado * (m.cabeca_rx - 26), m.cabeca_cy - 20, 52, 92, cor)
        elipse(sup, m.cx, m.topo + 64, m.cabeca_rx - 30, 40, (*cor, 220))
        for lado in (-1, 1):
            linha(sup, arco(m.cx + lado * (m.cabeca_rx - 30), m.cabeca_cy - 30, 40, 70,
                            250, 300, 10), claro, 7)

    elif estilo == "fogo":
        pontas = [(-190, 96), (-130, 168), (-60, 130), (0, 200), (66, 140), (130, 176), (188, 92)]
        for cor_chama, escala in (((214, 58, 16), 1.0), ((250, 138, 24), 0.78), ((255, 214, 92), 0.5)):
            pontos = [(m.cx, m.topo + 130)]
            for dx, altura in pontas:
                pontos.append((m.cx + dx * (0.6 + 0.4 * escala), m.topo + 90 - altura * escala))
                pontos.append((m.cx + dx * 1.05, m.topo + 108))
            pontos.append((m.cx, m.topo + 130))
            poligono(sup, pontos, cor_chama)
        elipse(sup, m.cx, m.topo + 106, m.cabeca_rx + 6, 54, (214, 58, 16))
        for dx, dy, raio in ((-250, -70, 13), (240, -120, 11), (280, 30, 9), (-280, 40, 8)):
            elipse(sup, m.cx + dx, m.topo + dy, raio, raio, (255, 196, 70))

    elif estilo == "bone":
        vermelho, sombra_bone = (176, 46, 42), (128, 28, 26)
        # Aba virada para trás, curva e apontando para cima
        aba = (arco(m.cx + m.cabeca_rx - 20, m.topo + 118, 132, 46, 300, 30, 16)
               + arco(m.cx + m.cabeca_rx - 20, m.topo + 128, 108, 30, 30, 300, 16)[::-1])
        poligono(sup, aba, sombra_bone)
        # Copa
        elipse(sup, m.cx, m.topo + 104, m.cabeca_rx + 16, 116, vermelho)
        poligono(sup, [(m.cx - m.cabeca_rx - 16, m.topo + 126),
                       (m.cx + m.cabeca_rx + 16, m.topo + 126),
                       (m.cx + m.cabeca_rx + 16, m.topo + 30),
                       (m.cx - m.cabeca_rx - 16, m.topo + 30)], vermelho)
        linha(sup, arco(m.cx, m.topo + 118, m.cabeca_rx + 8, 96, 200, 340, 18), sombra_bone, 7)
        elipse(sup, m.cx - 52, m.topo + 58, 66, 24, (214, 96, 90))
        # Franja escapando por baixo do boné
        poligono(sup, [(m.cx - m.cabeca_rx - 8, m.topo + 122), (m.cx - 40, m.topo + 176),
                       (m.cx + 66, m.topo + 154), (m.cx + m.cabeca_rx + 8, m.topo + 124)], cor)


def barba_por_fazer(sup, m, cor_pele):
    """Sombra leve de barba acompanhando o maxilar (não pode virar mancha)."""
    barba = camada()
    elipse(barba, m.cx, m.boca_y + 46, 132, 76, (70, 56, 60, 70))
    for lado in (-1, 1):        # costeletas descendo até o maxilar
        elipse(barba, m.cx + lado * 118, m.boca_y - 6, 40, 84, (70, 56, 60, 60))
    sup.blit(desfocar(barba, 40), (0, 0))


def bigode(sup, m, cor):
    poligono(sup, [(m.cx - 88, m.boca_y - 54), (m.cx + 88, m.boca_y - 54),
                   (m.cx + 74, m.boca_y - 8), (m.cx, m.boca_y - 22),
                   (m.cx - 74, m.boca_y - 8)], cor)
    linha(sup, [(m.cx - 70, m.boca_y - 46), (m.cx, m.boca_y - 34), (m.cx + 70, m.boca_y - 46)],
          tom(cor, 1.2), 6)


# -------------------------------------------------------------------- roupas
def detalhes_roupa(sup, m, tipo, cor):
    """Gola, dobras e adereços de cada figurino."""
    escuro, claro = tom(cor, 0.66), tom(cor, 1.24)
    y = m.ombro_y
    meio = m.larg_base / 2

    if tipo == "uniforme":
        poligono(sup, [(m.cx - 96, y + 10), (m.cx, y + 150), (m.cx + 96, y + 10),
                       (m.cx + 40, y - 4), (m.cx - 40, y - 4)], tom(cor, 0.5))
        for lado in (-1, 1):        # bicos da gola
            poligono(sup, [(m.cx + lado * 44, y - 4), (m.cx + lado * 138, y + 40),
                           (m.cx + lado * 70, y + 112), (m.cx + lado * 22, y + 38)],
                     tom(cor, 1.12))
        elipse(sup, m.cx - 190, y + 150, 44, 34, (214, 178, 72))      # emblema
        elipse(sup, m.cx - 190, y + 150, 44, 34, tom((214, 178, 72), 0.6), 5)
        linha(sup, [(m.cx + 150, y + 120), (m.cx + 230, y + 150)], escuro, 6)

    elif tipo == "poncho":
        poligono(sup, [(m.cx - 150, y - 30), (m.cx + 150, y - 30),
                       (m.cx + 250, y + 130), (m.cx - 250, y + 130)], escuro)
        elipse(sup, m.cx, y + 20, 150, 74, tom(cor, 0.8))             # capuz caído
        linha(sup, [(m.cx, y + 60), (m.cx, 1024)], tom(cor, 0.45), 8)
        linha(sup, [(m.cx - 210, y + 210), (m.cx - 150, 1024)], escuro, 7)
        linha(sup, [(m.cx + 190, y + 200), (m.cx + 250, 1024)], escuro, 7)

    elif tipo == "jaqueta":
        poligono(sup, [(m.cx - 104, y - 18), (m.cx + 104, y - 18),
                       (m.cx + 76, y + 44), (m.cx - 76, y + 44)], escuro)   # gola atrás
        for lado in (-1, 1):                                                # lapelas
            poligono(sup, [(m.cx + lado * 8, y + 6), (m.cx + lado * 120, y + 34),
                           (m.cx + lado * 58, y + 160)], escuro)
        linha(sup, [(m.cx, y + 70), (m.cx, 1024)], claro, 9)          # zíper
        for lado in (-1, 1):
            linha(sup, [(m.cx + lado * 40, y + 80), (m.cx + lado * 120, 1024)], escuro, 6)
        poligono(sup, [(m.cx - 260, y + 230), (m.cx - 170, y + 250),
                       (m.cx - 180, 1024), (m.cx - 280, 1024)], tom(cor, 0.82))

    elif tipo == "moletom":
        elipse(sup, m.cx, y + 40, 190, 92, escuro)                    # capuz
        poligono(sup, [(m.cx - 130, y), (m.cx + 130, y), (m.cx + 100, y + 110),
                       (m.cx - 100, y + 110)], tom(cor, 0.8))
        for lado in (-1, 1):                                          # cordões
            linha(sup, [(m.cx + lado * 52, y + 90), (m.cx + lado * 66, y + 250)], claro, 8)
            elipse(sup, m.cx + lado * 66, y + 258, 12, 12, claro)
        linha(sup, [(m.cx - 200, y + 260), (m.cx - 150, 1024)], escuro, 6)

    elif tipo == "camiseta":
        poligono(sup, [(m.cx - 90, y - 10), (m.cx + 90, y - 10), (m.cx + 60, y + 70),
                       (m.cx - 60, y + 70)], escuro)
        for dx, dy, rx, ry in ((-140, 190, 40, 26), (110, 250, 34, 22), (-20, 300, 28, 18)):
            elipse(sup, m.cx + dx, y + dy, rx, ry, tom(cor, 0.72))    # manchas de barro

    elif tipo == "curupira":
        for i in range(13):         # colar de sementes
            ang = math.radians(200 + i * 11)
            elipse(sup, m.cx + math.cos(ang) * 190, y + 90 + math.sin(ang) * 120 + 60,
                   17, 17, (238, 216, 168))
        for lado in (-1, 1):        # pintura corporal
            for i in range(3):
                elipse(sup, m.cx + lado * (90 + i * 74), y + 250, 15, 62, (196, 62, 30))


# ----------------------------------------------------------------- receitas
PERSONAGENS = {
    "jefferson": {
        "pele": "media", "cabelo": "castanho_escuro", "estilo_cabelo": "curto",
        "olhos": "castanho", "roupa": "uniforme_verde", "figurino": "uniforme", "barba": True,
        "expressoes": {
            "sorrindo":   {"olho": "feliz", "sobrancelha": "erguida", "boca": "sorriso_grande"},
            "serio":      {"olho": "aberto", "sobrancelha": "neutra", "boca": "neutra"},
            "preocupado": {"olho": "arregalado", "sobrancelha": "preocupada", "boca": "triste"},
        },
    },
    "sebastiao": {
        "pele": "idosa", "cabelo": "grisalho", "estilo_cabelo": "ralo",
        "olhos": "escuro", "roupa": "poncho_escuro", "figurino": "poncho", "bigode": True,
        "expressoes": {
            "carrancudo": {"olho": "semi", "sobrancelha": "brava", "boca": "brava"},
            "surpreso":   {"olho": "arregalado", "sobrancelha": "erguida", "boca": "aberta"},
            "irritado":   {"olho": "aberto", "sobrancelha": "brava", "boca": "neutra",
                           "extras": ["suor"]},
        },
    },
    "carolina": {
        "pele": "clara", "cabelo": "castanho", "estilo_cabelo": "longo",
        "olhos": "mel", "roupa": "jaqueta_azul", "figurino": "jaqueta",
        "expressoes": {
            "assustada": {"olho": "arregalado", "sobrancelha": "preocupada", "boca": "ondulada",
                          "extras": ["lagrima"]},
            "timida":    {"olho": "semi", "sobrancelha": "preocupada", "boca": "triste",
                          "extras": ["rubor"]},
            "aliviada":  {"olho": "feliz", "sobrancelha": "neutra", "boca": "sorriso"},
        },
    },
    "curupira": {
        "pele": "morena", "cabelo": "fogo", "estilo_cabelo": "fogo",
        "olhos": "fogo", "roupa": "pele_curupira", "figurino": "curupira",
        "expressoes": {
            "serio": {"olho": "aberto", "sobrancelha": "neutra", "boca": "neutra"},
        },
    },
    "eduardo": {
        "pele": "clara", "cabelo": "preto", "estilo_cabelo": "bone",
        "olhos": "escuro", "roupa": "moletom_cinza", "figurino": "moletom",
        "expressoes": {
            "debochado": {"olho": "semi", "sobrancelha": "erguida", "boca": "torta"},
            "nervoso":   {"olho": "arregalado", "sobrancelha": "preocupada", "boca": "ondulada",
                          "extras": ["suor"]},
        },
    },
    "tiago": {
        "pele": "media", "cabelo": "castanho_escuro", "estilo_cabelo": "curto",
        "olhos": "castanho", "roupa": "camiseta_suja", "figurino": "camiseta", "crianca": True,
        "expressoes": {
            "assustado": {"olho": "arregalado", "sobrancelha": "preocupada", "boca": "ondulada",
                          "extras": ["lagrima"]},
        },
    },
}


def contornar(personagem):
    """Contorno de tinta: a própria silhueta repetida em volta, atrás da arte."""
    mascara = pygame.mask.from_surface(personagem)
    traco = mascara.to_surface(setcolor=TINTA, unsetcolor=(0, 0, 0, 0))
    traco.set_colorkey(None)
    resultado = camada()
    raio = e(4)
    for ang in range(0, 360, 30):
        deslocamento = (int(raio * math.cos(math.radians(ang))),
                        int(raio * math.sin(math.radians(ang))))
        resultado.blit(traco, deslocamento)
    resultado.blit(personagem, (0, 0))
    return resultado


def desenhar(personagem, expressao):
    """Monta o busto completo e devolve a Surface final de 1024x1024."""
    receita = PERSONAGENS[personagem]
    traços = receita["expressoes"][expressao]
    cor_pele = PELE[receita["pele"]]
    cor_cabelo = CABELO[receita["cabelo"]]
    cor_roupa = ROUPAS[receita["roupa"]]
    cor_iris = OLHOS[receita["olhos"]]
    m = Medidas(crianca=receita.get("crianca", False))

    arte = camada()
    cabelo_atras(arte, m, receita["estilo_cabelo"], cor_cabelo)
    silhueta_corpo(arte, m, cor_pele, cor_roupa)

    # Máscara da silhueta, usada para recortar sombras e luzes
    mascara = pygame.mask.from_surface(arte).to_surface(
        setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
    sombrear(arte, mascara, m, cor_pele, cor_roupa)

    detalhes_roupa(arte, m, receita["figurino"], cor_roupa)
    cabelo_frente(arte, m, receita["estilo_cabelo"], cor_cabelo)

    desenhar_nariz(arte, m, cor_pele)
    desenhar_olhos(arte, m, traços["olho"], cor_iris, cor_pele)
    desenhar_sobrancelhas(arte, m, traços["sobrancelha"], tom(cor_cabelo, 0.8))
    if receita.get("barba"):
        barba_por_fazer(arte, m, cor_pele)
    desenhar_boca(arte, m, traços["boca"], cor_pele)
    if receita.get("bigode"):
        bigode(arte, m, cor_cabelo)
    desenhar_extras(arte, m, traços.get("extras", []), cor_pele)

    return pygame.transform.smoothscale(contornar(arte), (BASE, BASE))


def main():
    pygame.init()
    pygame.display.set_mode((1, 1))
    alvo = sys.argv[1] if len(sys.argv) > 1 else None

    gerados = []
    for personagem, receita in PERSONAGENS.items():
        if alvo and personagem != alvo:
            continue
        for expressao in receita["expressoes"]:
            arte = desenhar(personagem, expressao)
            nome = f"{personagem}_{expressao}.png"
            pygame.image.save(arte, os.path.join(SPRITES_DIR, nome))
            gerados.append(nome)

    print(f"{len(gerados)} sprites gerados em {os.path.relpath(SPRITES_DIR, BASE_DIR)}/")
    pygame.quit()


if __name__ == "__main__":
    main()
