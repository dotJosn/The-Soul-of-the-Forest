"""
config.py — Constantes globais de "The Soul of the Forest".

Tudo que é ajuste de tela, cor, tempo ou caminho de arquivo mora aqui.
Nenhum outro módulo deve declarar caminhos ou cores "na mão".
"""

import os
import sys

# ---------------------------------------------------------------- Tela
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 30
TITLE = "The Soul of the Forest"

# ---------------------------------------------------------------- Cores
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
DARK_GREEN = (0, 26, 0)
AMBER = (255, 191, 0)
DARK_BLUE = (10, 10, 40)
RED_FIRE = (255, 80, 20)
GRAY = (170, 170, 170)
DARK_GRAY = (40, 40, 40)
DIALOG_BG = (0, 0, 0, 200)        # Preto semitransparente (exige Surface com SRCALPHA)
CHOICE_NORMAL = (40, 40, 60)
CHOICE_HOVER = (70, 70, 100)
CHOICE_DISABLED = (30, 30, 40)
THOUGHT_COLOR = (176, 196, 222)   # Azul claro: pensamento do protagonista
CRT_GREEN = (47, 191, 63)         # Verde-fósforo do monitor CRT

# ---------------------------------------------------------------- Caixa de diálogo
DIALOG_BOX_HEIGHT = 200
DIALOG_BOX_MARGIN = 40
DIALOG_PADDING = 44               # Folga para a moldura (e as folhas do canto) de caixa_dialogo.png
TEXT_SPEED = 0.03                 # Segundos entre cada caractere (efeito typewriter)
FONT_SIZE_DIALOG = 26
FONT_SIZE_NAME = 28
FONT_SIZE_HUD = 21
FONT_SIZE_TITLE = 64
FONT_SIZE_SUBTITLE = 32

# ---------------------------------------------------------------- Caminhos
if getattr(sys, "frozen", False):
    # Executável gerado pelo PyInstaller: recursos ficam em _MEIPASS,
    # o save fica ao lado do .exe (persistente entre execuções).
    BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    SAVE_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    SAVE_DIR = BASE_DIR
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
DATA_DIR = os.path.join(BASE_DIR, "data")

BACKGROUNDS_DIR = os.path.join(ASSETS_DIR, "backgrounds")
SPRITES_DIR = os.path.join(ASSETS_DIR, "sprites")
UI_DIR = os.path.join(ASSETS_DIR, "ui")
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")
SFX_DIR = os.path.join(ASSETS_DIR, "sfx")
MUSIC_DIR = os.path.join(ASSETS_DIR, "music")

FONT_PATH = os.path.join(FONTS_DIR, "main_font.ttf")   # Se não existir, cai na fonte padrão do Pygame
ASSETS_MANIFEST = os.path.join(DATA_DIR, "assets_manifest.json")
REFERENCIA_DIR = os.path.join(ASSETS_DIR, "_referencia")   # Gabaritos gerados por tools/gerar_referencias.py
SAVE_FILE = os.path.join(SAVE_DIR, "savegame.json")

# ---------------------------------------------------------------- Economia
STARTING_MONEY = 250             # Não dá para pagar tudo: as escolhas pesam

# ---------------------------------------------------------------- Gerador
# O gerador a diesel da sala direita é a energia reserva da guarita. O tanque
# começa abaixo do mínimo de arranque de propósito: o terminal avisa isso na
# aba "Status Gerador" antes do primeiro apagão, e o galão reserva está no
# armário da sala esquerda — achar, carregar e abastecer é o sistema inteiro.
GERADOR_TANQUE_INICIAL = 15      # % no tanque no começo da campanha
GERADOR_MINIMO_ARRANQUE = 20     # % abaixo disso o motor tosse e morre
GERADOR_LITROS_POR_GALAO = 45    # % que um galão de 20 litros acrescenta
GERADOR_GASTO_POR_NOITE = 15     # % queimado cada vez que ele segura um apagão

# ---------------------------------------------------------------- Personagens
# Nome exibido na caixa de diálogo -> cor do nome.
CHARACTER_COLORS = {
    "Eu": WHITE,
    "Jefferson": (76, 175, 80),
    "Sebastião": (255, 152, 0),
    "Carolina": (156, 39, 176),
    "Curupira": (255, 87, 34),
    "Tomás": (244, 67, 54),
    "Ricardo": (121, 85, 72),
    "Antônio": (96, 125, 139),
    "Vera": (233, 30, 99),
    "Eduardo": (139, 195, 74),
    "Tiago": (0, 188, 212),      # Azul turquesa / ciano
    "Boitatá": RED_FIRE,         # Fogo sobrenatural
    None: WHITE,                 # Narrador
}

# ---------------------------------------------------------------- Sprites em cena
# Posições nomeadas usadas pelo nó "show_sprite" do roteiro.
# Valor = fração da largura da tela onde fica o CENTRO horizontal do sprite.
SPRITE_POSITIONS = {
    "far_left": 0.15,
    "left": 0.28,
    "center": 0.50,
    "right": 0.72,
    "far_right": 0.85,
}

# Linha de apoio dos sprites: fração da altura da tela onde a BASE do sprite encosta.
# 0.72 deixa o busto apoiado logo acima da caixa de diálogo, entrando poucos pixels
# atrás dela — o enquadramento clássico de visual novel.
SPRITE_GROUND_Y = 0.72

# Ampliação dos bustos. O canvas é 135x135 e a 4x ocupa 540px de altura — a
# MESMA escala 4x dos cenários (320x180 lógicos), então o pixel do personagem
# tem o mesmo tamanho do pixel da guarita. (Antes era 180px a 3x: pixel menor
# e mais "ruidoso" que o do fundo.)
SPRITE_CANVAS_SCALE = 4

# Profundidade do busto em cena, usada pelo campo "depth" do nó show_sprite.
# O valor multiplica o tamanho já ampliado: 1/4 e 3/4 caem exatamente em 1x e
# 3x do canvas de 135px, então o pixel art encolhe sem meio pixel na borda.
SPRITE_DEPTHS = {
    "far": 1 / 4,    # Vulto na porta, na beira do breu
    "mid": 3 / 4,    # Já dentro da sala, reconhecível
    "near": 1.0,     # Enquadramento normal de conversa
}
SPRITE_DEPTH_PADRAO = 1.0       # Quem entra sem "depth" entra perto, como sempre foi

# Ao encolher, a base do busto sobe da linha de apoio até esta altura. A margem
# é curta de propósito: o corte do peito precisa continuar escondido atrás da
# caixa de diálogo (topo em y=480), senão aparece a borda reta do recorte.
SPRITE_HORIZON_Y = 0.68

# Névoa da distância: quanto o busto ao fundo escurece (0 = desligado). A
# guarita é escura; sem isso o vulto distante parece um adesivo colado no fundo.
SPRITE_DEPTH_SHADE = 0.45

SPRITE_DEPTH_SPEED = 0.6        # Profundidade por segundo: o passo da aproximação

SPRITE_FADE_SPEED = 900.0       # Alpha por segundo na entrada/saída de sprites
BACKGROUND_FADE_SPEED = 600.0    # Alpha por segundo no crossfade de fundos

# ---------------------------------------------------------------- Depuração de arte
USE_PLACEHOLDERS = True
DEBUG_ASSETS = False
