"""
tools/ajustar_gemini.py — Ajusta as imagens geradas no Gemini ao padrão do jogo.

    python tools/ajustar_gemini.py                      # processa tudo que estiver em gemini/
    python tools/ajustar_gemini.py jefferson_serio      # só um ID
    python tools/ajustar_gemini.py --saida /tmp/teste   # grava em outra pasta (não mexe em assets/)

Como usar: baixe as imagens do Gemini para a pasta gemini/ na raiz do projeto,
cada uma com o NOME DO ID do manifesto (jefferson_serio.png, boitata_feixe.jpg,
logo_titulo.webp...). O script descobre pelo manifesto o que cada imagem é,
aplica o ajuste certo e grava no lugar e no tamanho que o jogo espera. O arquivo
antigo vai para assets/_backup/<data-hora>/ antes de ser substituído.

Ajuste por tipo (os prompts estão em docs/prompt_sprites_personagens.md e
docs/prompt_assets_faltantes.md):
  personagem  fundo chapado removido, figura com a altura_canvas do manifesto,
              centralizada, base em y=179, 180x180, alpha binário, ≤32 cores, contorno 1 px
  fundo       recorte 16:9 pelo centro, 320x180, ≤48 cores, sem transparência
              (com --fundo-1280: 1280x720 sem reduzir cores, para arte com detalhe fino)
  aditivo     (boitata_feixe) fundo preto mantido, quase-preto vira preto puro, 105x54
  luz         (vinheta_lamparina) máscara cinza: branco vira transparente, preto opaco
  sombra      (silhueta_janela) desenho cinza sobre branco vira vulto com alpha suave
  logo        fundo removido, cabe em 800x200, alpha binário
  caixa       fundo removido, 1200x200 esticado só no meio (bordas preservadas),
              interior semitransparente
  icone       fundo removido, 32x32 com contorno, ampliado ×4 para 128x128
"""

import argparse
import glob
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")   # Não abre janela

import pygame  # noqa: E402

from config import BASE_DIR, ASSETS_DIR  # noqa: E402
from engine.assets import AssetManager  # noqa: E402

ENTRADA_PADRAO = os.path.join(BASE_DIR, "gemini")
BACKUP_DIR = os.path.join(ASSETS_DIR, "_backup")
EXTENSOES = (".png", ".jpg", ".jpeg", ".webp", ".bmp")

CONTORNO = (26, 20, 32)          # #1A1420, mesma tinta das fichas de arte
COR_VINHETA = (38, 28, 0)        # #261C00, âmbar escuro da lamparina
COR_SILHUETA = (8, 8, 12)        # #08080C

# IDs com ajuste próprio; o resto sai da categoria (sprites -> personagem, backgrounds -> fundo).
MODOS_ESPECIAIS = {
    "boitata_feixe": "aditivo",
    "vinheta_lamparina": "luz",
    "silhueta_janela": "sombra",
    "logo_titulo": "logo",
    "caixa_dialogo": "caixa",
    "icone_telefone": "icone",
}

VERDE, VERMELHO, AMARELO, CINZA, FIM = "\033[92m", "\033[91m", "\033[93m", "\033[90m", "\033[0m"


# ------------------------------------------------------------ superfícies
def carregar(caminho):
    """Abre a imagem como Surface RGBA de 32 bits (sem precisar de janela)."""
    original = pygame.image.load(caminho)
    superficie = pygame.Surface(original.get_size(), pygame.SRCALPHA, 32)
    superficie.blit(original, (0, 0))
    return superficie


def para_bytes(superficie):
    return bytearray(pygame.image.tobytes(superficie, "RGBA"))


def de_bytes(buffer, tamanho):
    superficie = pygame.Surface(tamanho, pygame.SRCALPHA, 32)
    superficie.blit(pygame.image.frombytes(bytes(buffer), tamanho, "RGBA"), (0, 0))
    return superficie


def recortar_proporcao(superficie, largura, altura):
    """Recorta pelo centro até a proporção largura:altura (estilo 'cover')."""
    w, h = superficie.get_size()
    alvo = largura / altura
    if w / h > alvo:
        nova_w = round(h * alvo)
        rect = pygame.Rect((w - nova_w) // 2, 0, nova_w, h)
    else:
        nova_h = round(w / alvo)
        rect = pygame.Rect(0, (h - nova_h) // 2, w, nova_h)
    return superficie.subsurface(rect).copy()


def brilho(r, g, b):
    return (r * 299 + g * 587 + b * 114) // 1000


# ------------------------------------------------------------ fundo chapado
def detectar_fundo(superficie):
    """Cor média dos quatro cantos: é o fundo chapado pedido ao Gemini."""
    w, h = superficie.get_size()
    lado = max(2, min(w, h) // 64)
    amostras = []
    for x0, y0 in ((0, 0), (w - lado, 0), (0, h - lado), (w - lado, h - lado)):
        for y in range(y0, y0 + lado):
            for x in range(x0, x0 + lado):
                amostras.append(superficie.get_at((x, y))[:3])
    media = tuple(sum(c[i] for c in amostras) // len(amostras) for i in range(3))
    espalhamento = max(abs(c[i] - media[i]) for c in amostras for i in range(3))
    if espalhamento > 60:
        print(f"    {AMARELO}aviso: os cantos não têm a mesma cor — o fundo pode não ser chapado. "
              f"Use --cor-fundo se o recorte sair errado.{FIM}")
    return media


def mascara_figura(superficie, cor_fundo, tolerancia, erosao=2):
    """
    Máscara (pygame.Mask) do que NÃO é fundo. A borda é corroída alguns pixels
    para tirar o halo rosado que o Gemini deixa entre a figura e o magenta, e
    pedacinhos soltos (ruído do JPEG) são descartados.
    """
    fundo = pygame.mask.from_threshold(superficie, (*cor_fundo, 255),
                                       (tolerancia, tolerancia, tolerancia, 255))
    for _ in range(erosao):
        crescido = fundo.copy()
        for deslocamento in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            crescido.draw(fundo, deslocamento)
        fundo = crescido
    figura = fundo.copy()
    figura.invert()

    w, h = superficie.get_size()
    limpa = pygame.mask.Mask((w, h))
    for pedaco in figura.connected_components(minimum=max(16, w * h // 4000)):
        limpa.draw(pedaco, (0, 0))
    if limpa.count() == 0:
        raise ValueError("nada sobrou depois de tirar o fundo — confira a cor do fundo/tolerância")
    return limpa


def caixa_envolvente(mascara):
    rects = mascara.get_bounding_rects()
    return rects[0].unionall(rects[1:])


def recortar_mascara(mascara, rect):
    nova = pygame.mask.Mask(rect.size)
    nova.draw(mascara, (-rect.x, -rect.y))
    return nova


def reduzir_recortado(superficie, mascara, tamanho):
    """
    Reduz a figura sem misturar a cor do fundo nas bordas: a cor é multiplicada
    pela máscara antes do smoothscale e dividida de volta depois (alpha
    pré-multiplicado). O alpha final é binário: corte em 50%.
    """
    branca = mascara.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 255))
    cor = pygame.Surface(superficie.get_size(), 0, 32)
    cor.blit(superficie, (0, 0))
    cor.blit(branca, (0, 0), special_flags=pygame.BLEND_RGB_MULT)

    cor = pygame.image.tobytes(pygame.transform.smoothscale(cor, tamanho), "RGB")
    alfa = pygame.image.tobytes(pygame.transform.smoothscale(branca, tamanho), "RGB")

    saida = bytearray(tamanho[0] * tamanho[1] * 4)
    for i in range(tamanho[0] * tamanho[1]):
        a = alfa[i * 3]
        if a >= 128:
            saida[i * 4:i * 4 + 4] = bytes((min(255, cor[i * 3] * 255 // a),
                                            min(255, cor[i * 3 + 1] * 255 // a),
                                            min(255, cor[i * 3 + 2] * 255 // a), 255))
    return de_bytes(saida, tamanho)


def isolar(superficie, args):
    """Tira o fundo chapado e devolve (figura recortada rente, máscara recortada)."""
    w, h = superficie.get_size()
    opacos = pygame.mask.from_surface(superficie, 127)
    if not args.cor_fundo and opacos.count() < w * h * 0.95:
        # Imagem que já vem com transparência: a máscara é o próprio alpha
        # (tirar "o preto do fundo" apagaria cabelo e contornos escuros).
        print(f"    {CINZA}fundo: já transparente{FIM}")
        mascara = opacos
        rect = caixa_envolvente(mascara)
        return superficie.subsurface(rect).copy(), recortar_mascara(mascara, rect)

    cor_fundo = args.cor_fundo or detectar_fundo(superficie)
    print(f"    {CINZA}fundo: #{cor_fundo[0]:02X}{cor_fundo[1]:02X}{cor_fundo[2]:02X}{FIM}")
    mascara = mascara_figura(superficie, cor_fundo, args.tolerancia)
    rect = caixa_envolvente(mascara)
    return superficie.subsurface(rect).copy(), recortar_mascara(mascara, rect)


# ------------------------------------------------------------ paleta
def corte_mediano(contagem, n):
    """Paleta de até n cores pelo algoritmo de corte mediano (ponderado pela frequência)."""
    caixas = [list(contagem.items())]
    while len(caixas) < n:
        melhor, melhor_nota, melhor_canal = None, 0, 0
        for indice, caixa in enumerate(caixas):
            if len(caixa) < 2:
                continue
            faixas = [max(c[0][k] for c in caixa) - min(c[0][k] for c in caixa) for k in range(3)]
            canal = faixas.index(max(faixas))
            nota = faixas[canal] * sum(c[1] for c in caixa)
            if nota > melhor_nota:
                melhor, melhor_nota, melhor_canal = indice, nota, canal
        if melhor is None:
            break
        caixa = sorted(caixas.pop(melhor), key=lambda c: c[0][melhor_canal])
        metade, acumulado, corte = sum(c[1] for c in caixa) / 2, 0, 1
        for corte, (_, quantidade) in enumerate(caixa, start=1):
            acumulado += quantidade
            if acumulado >= metade:
                break
        corte = min(max(corte, 1), len(caixa) - 1)
        caixas += [caixa[:corte], caixa[corte:]]

    paleta = []
    for caixa in caixas:
        total = sum(q for _, q in caixa)
        paleta.append(tuple(sum(c[k] * q for c, q in caixa) // total for k in range(3)))
    return paleta


def quantizar(superficie, n):
    """Reduz os pixels opacos a no máximo n cores."""
    buffer = para_bytes(superficie)
    contagem = {}
    for i in range(0, len(buffer), 4):
        if buffer[i + 3]:
            cor = (buffer[i], buffer[i + 1], buffer[i + 2])
            contagem[cor] = contagem.get(cor, 0) + 1
    if len(contagem) <= n:
        return superficie

    paleta = corte_mediano(contagem, n)
    mais_proxima = {}
    for cor in contagem:
        mais_proxima[cor] = min(paleta, key=lambda p: (p[0] - cor[0]) ** 2 + (p[1] - cor[1]) ** 2
                                + (p[2] - cor[2]) ** 2)
    for i in range(0, len(buffer), 4):
        if buffer[i + 3]:
            buffer[i:i + 3] = bytes(mais_proxima[(buffer[i], buffer[i + 1], buffer[i + 2])])
    return de_bytes(buffer, superficie.get_size())


def aplicar_contorno(superficie, base_aberta=False):
    """
    Pinta de CONTORNO os pixels opacos que encostam no transparente (vizinhança
    de 4). Com base_aberta, a borda de baixo do canvas não conta: é o corte do
    busto, que não leva contorno.
    """
    w, h = superficie.get_size()
    buffer = para_bytes(superficie)
    alfa = buffer[3::4]

    def transparente(x, y):
        if y >= h:
            return not base_aberta
        if x < 0 or x >= w or y < 0:
            return True
        return alfa[y * w + x] == 0

    for y in range(h):
        for x in range(w):
            if alfa[y * w + x] and (transparente(x - 1, y) or transparente(x + 1, y)
                                    or transparente(x, y - 1) or transparente(x, y + 1)):
                buffer[(y * w + x) * 4:(y * w + x) * 4 + 3] = bytes(CONTORNO)
    return de_bytes(buffer, (w, h))


# ------------------------------------------------------------ modos
def corte_so_nos_ombros(mascara, rect):
    """True se o que fica fora de rect está todo na metade de baixo da figura."""
    w, h = mascara.get_size()
    for y in range(h // 2):
        for x in list(range(0, rect.left)) + list(range(rect.right, w)):
            if mascara.get_at((x, y)):
                return False
    return True


def modo_personagem(imagem, entrada, specs, args):
    largura_canvas, altura_canvas = entrada.get("canvas", specs["sprites"]["canvas"])
    altura = entrada["altura_canvas"]
    figura, mascara = isolar(imagem, args)

    fator = altura / figura.get_height()
    largura = round(figura.get_width() * fator)
    if largura > largura_canvas:
        largura_origem = round(largura_canvas / fator)
        rect = pygame.Rect((figura.get_width() - largura_origem) // 2, 0,
                           largura_origem, figura.get_height())
        if corte_so_nos_ombros(mascara, rect):
            # Só os ombros passam do canvas: corta as laterais, a altura é que manda.
            figura, mascara = figura.subsurface(rect).copy(), recortar_mascara(mascara, rect)
            largura = largura_canvas
        else:
            # Cabeça/cabelo passariam do canvas: reduz a figura inteira até caber.
            fator = largura_canvas / figura.get_width()
            largura, altura = largura_canvas, round(figura.get_height() * fator)

    busto = reduzir_recortado(figura, mascara, (largura, altura))
    cores = specs["pixel_art"]["cores_max"]["sprites"]
    if args.sem_contorno:
        busto = quantizar(busto, cores)
    else:
        busto = aplicar_contorno(quantizar(busto, cores - 1), base_aberta=True)

    canvas = pygame.Surface((largura_canvas, altura_canvas), pygame.SRCALPHA, 32)
    canvas.blit(busto, ((largura_canvas - largura) // 2, altura_canvas - altura))
    return canvas


def modo_fundo(imagem, entrada, specs, args):
    tamanho = tuple(entrada.get("canvas", specs["backgrounds"]["canvas"]))
    if args.fundo_1280:
        # Arte com mais detalhe do que cabe em 320x180 (texto pequeno, linhas de CRT):
        # entrega no tamanho já ampliado, que o manifesto também aceita.
        escala = specs["backgrounds"].get("escala", 4)
        tamanho = (tamanho[0] * escala, tamanho[1] * escala)
        final = pygame.transform.smoothscale(recortar_proporcao(imagem, *tamanho), tamanho)
    else:
        reduzida = pygame.transform.smoothscale(recortar_proporcao(imagem, *tamanho), tamanho)
        final = quantizar(reduzida, specs["pixel_art"]["cores_max"]["backgrounds"])
    opaca = pygame.Surface(tamanho, 0, 24)   # Fundo não tem transparência
    opaca.blit(final, (0, 0))
    return opaca


def modo_aditivo(imagem, entrada, specs, args):
    """Boitatá: o jogo soma as cores à cena (BLEND_ADD), então preto = invisível."""
    tamanho = tuple(entrada["canvas"])
    reduzida = pygame.transform.smoothscale(recortar_proporcao(imagem, *tamanho), tamanho)
    final = quantizar(reduzida, specs["pixel_art"]["cores_max"]["sprites"])
    buffer = para_bytes(final)
    for i in range(0, len(buffer), 4):
        if max(buffer[i:i + 3]) < args.limiar_preto:
            buffer[i:i + 3] = b"\x00\x00\x00"
        buffer[i + 3] = 255
    return de_bytes(buffer, tamanho)


def modo_luz(imagem, entrada, specs, args):
    """Vinheta: branco da máscara vira transparente, preto vira opaco."""
    tamanho = tuple(entrada["canvas"])
    reduzida = pygame.transform.smoothscale(recortar_proporcao(imagem, *tamanho), tamanho)
    buffer = para_bytes(reduzida)
    for i in range(0, len(buffer), 4):
        luz = brilho(buffer[i], buffer[i + 1], buffer[i + 2])
        buffer[i:i + 4] = bytes((COR_VINHETA[0] * luz // 255, COR_VINHETA[1] * luz // 255,
                                 COR_VINHETA[2] * luz // 255, 255 - luz))
    return de_bytes(buffer, tamanho)


def modo_sombra(imagem, entrada, specs, args):
    """Silhueta: desenho cinza sobre branco vira vulto quase preto com alpha suave."""
    largura_canvas, altura_canvas = entrada["canvas"]
    fundo = pygame.mask.from_threshold(imagem, (255, 255, 255, 255), (40, 40, 40, 255))
    fundo.invert()
    rect = caixa_envolvente(fundo)
    vulto = imagem.subsurface(rect).copy()

    fator = min(largura_canvas / rect.w, altura_canvas / rect.h)
    tamanho = (max(1, round(rect.w * fator)), max(1, round(rect.h * fator)))
    buffer = para_bytes(pygame.transform.smoothscale(vulto, tamanho))
    for i in range(0, len(buffer), 4):
        buffer[i:i + 4] = bytes((*COR_SILHUETA, 255 - brilho(buffer[i], buffer[i + 1], buffer[i + 2])))

    canvas = pygame.Surface((largura_canvas, altura_canvas), pygame.SRCALPHA, 32)
    canvas.blit(de_bytes(buffer, tamanho), ((largura_canvas - tamanho[0]) // 2, altura_canvas - tamanho[1]))
    return canvas


def modo_logo(imagem, entrada, specs, args):
    """Logo: desenhado sem redimensionar, centrado em y=130 — não pode passar de 200 px de altura."""
    limite_w, limite_h = args.tamanho or (800, 200)
    figura, mascara = isolar(imagem, args)
    fator = min(limite_w / figura.get_width(), limite_h / figura.get_height())
    tamanho = (round(figura.get_width() * fator), round(figura.get_height() * fator))
    return reduzir_recortado(figura, mascara, tamanho)


def modo_caixa(imagem, entrada, specs, args):
    """Caixa de diálogo: o jogo estica para 1200x200, então já entregamos nesse tamanho."""
    largura, altura = args.tamanho or (1200, 200)
    figura, mascara = isolar(imagem, args)
    fator = altura / figura.get_height()
    reduzida = reduzir_recortado(figura, mascara, (max(1, round(figura.get_width() * fator)), altura))

    # Esticar só o miolo horizontal preserva cantoneiras e pregos (9-slice simplificado).
    borda = min(args.borda, reduzida.get_width() // 2 - 1)
    caixa = pygame.Surface((largura, altura), pygame.SRCALPHA, 32)
    caixa.blit(reduzida.subsurface((0, 0, borda, altura)), (0, 0))
    caixa.blit(reduzida.subsurface((reduzida.get_width() - borda, 0, borda, altura)), (largura - borda, 0))
    miolo = reduzida.subsurface((borda, 0, reduzida.get_width() - 2 * borda, altura))
    caixa.blit(pygame.transform.smoothscale(miolo, (largura - 2 * borda, altura)), (borda, 0))

    # Interior: região contínua da cor do centro, deixada semitransparente como DIALOG_BG.
    if args.alpha_interior < 255:
        centro = (largura // 2, altura // 2)
        parecidos = pygame.mask.from_threshold(caixa, caixa.get_at(centro), (28, 28, 28, 255))
        interior = parecidos.connected_component(centro)
        buffer = para_bytes(caixa)
        for y in range(altura):
            for x in range(largura):
                if interior.get_at((x, y)):
                    buffer[(y * largura + x) * 4 + 3] = args.alpha_interior
        caixa = de_bytes(buffer, (largura, altura))
    return caixa


def modo_icone(imagem, entrada, specs, args):
    """Ícone: pixel art 32x32 com contorno, ampliada ×4 por vizinho mais próximo."""
    figura, mascara = isolar(imagem, args)
    lado = max(figura.get_size())
    quadrado = pygame.Rect(0, 0, lado, lado)
    quadrado.center = (figura.get_width() // 2, figura.get_height() // 2)
    base = pygame.Surface((lado, lado), pygame.SRCALPHA, 32)
    base.blit(figura, (-quadrado.x, -quadrado.y))
    mascara_quadrada = pygame.mask.Mask((lado, lado))
    mascara_quadrada.draw(mascara, (-quadrado.x, -quadrado.y))

    icone = reduzir_recortado(base, mascara_quadrada, (30, 30))
    com_margem = pygame.Surface((32, 32), pygame.SRCALPHA, 32)
    com_margem.blit(quantizar(icone, 15), (1, 1))
    return pygame.transform.scale(aplicar_contorno(com_margem), (128, 128))


MODOS = {
    "personagem": modo_personagem,
    "fundo": modo_fundo,
    "aditivo": modo_aditivo,
    "luz": modo_luz,
    "sombra": modo_sombra,
    "logo": modo_logo,
    "caixa": modo_caixa,
    "icone": modo_icone,
}


# ------------------------------------------------------------ fluxo
def localizar(manifesto, asset_id):
    """(categoria, entrada) de um ID do manifesto, ou (None, None)."""
    for categoria in ("backgrounds", "sprites", "efeitos", "ui"):
        if asset_id in manifesto.get(categoria, {}):
            return categoria, manifesto[categoria][asset_id]
    return None, None


def modo_de(categoria, asset_id):
    if asset_id in MODOS_ESPECIAIS:
        return MODOS_ESPECIAIS[asset_id]
    return {"sprites": "personagem", "backgrounds": "fundo"}.get(categoria)


def arquivos_de_entrada(pasta):
    """{id: caminho} — se houver duas versões do mesmo ID, fica a mais recente."""
    encontrados = {}
    for caminho in sorted(glob.glob(os.path.join(pasta, "*")), key=os.path.getmtime):
        nome, extensao = os.path.splitext(os.path.basename(caminho))
        if extensao.lower() in EXTENSOES:
            if nome in encontrados:
                print(f"{AMARELO}aviso: '{nome}' tem mais de um arquivo; usando {os.path.basename(caminho)}{FIM}")
            encontrados[nome] = caminho
    return encontrados


def exibir(caminho):
    """Caminho relativo ao projeto quando está dentro dele; absoluto quando não."""
    relativo = os.path.relpath(caminho, BASE_DIR)
    return caminho if relativo.startswith("..") else relativo


def fazer_backup(destino, carimbo):
    if not os.path.exists(destino):
        return
    copia = os.path.join(BACKUP_DIR, carimbo, os.path.relpath(destino, ASSETS_DIR))
    os.makedirs(os.path.dirname(copia), exist_ok=True)
    shutil.copy2(destino, copia)


def ler_argumentos():
    def cor_hex(texto):
        texto = texto.lstrip("#")
        return tuple(int(texto[i:i + 2], 16) for i in (0, 2, 4))

    def tamanho(texto):
        largura, altura = texto.lower().split("x")
        return int(largura), int(altura)

    parser = argparse.ArgumentParser(description="Ajusta imagens do Gemini ao padrão do jogo.")
    parser.add_argument("ids", nargs="*", help="IDs a processar (padrão: todos da pasta de entrada)")
    parser.add_argument("--entrada", default=ENTRADA_PADRAO, help="pasta com as imagens do Gemini")
    parser.add_argument("--saida", help="grava aqui em vez de assets/ (para testar sem mexer no jogo)")
    parser.add_argument("--sem-backup", action="store_true", help="não copia o arquivo antigo para assets/_backup/")
    parser.add_argument("--cor-fundo", type=cor_hex, help="cor do fundo a remover, ex.: FF00FF (padrão: detecta pelos cantos)")
    parser.add_argument("--tolerancia", type=int, default=60, help="quanto uma cor pode variar e ainda contar como fundo (0-255)")
    parser.add_argument("--sem-contorno", action="store_true", help="não pinta o contorno #1A1420 nos personagens")
    parser.add_argument("--tamanho", type=tamanho, help="logo/caixa: tamanho alvo, ex.: 1000x200")
    parser.add_argument("--borda", type=int, default=60, help="caixa: largura das laterais preservadas ao esticar")
    parser.add_argument("--alpha-interior", type=int, default=200, help="caixa: opacidade do interior (255 = opaco)")
    parser.add_argument("--fundo-1280", action="store_true", help="cenários: entrega em 1280x720 em vez de 320x180 (preserva detalhe fino)")
    parser.add_argument("--limiar-preto", type=int, default=24, help="boitatá: cores mais escuras que isso viram preto puro")
    return parser.parse_args()


def main():
    args = ler_argumentos()
    pygame.init()
    assets = AssetManager()
    manifesto = assets.manifesto
    specs = manifesto["specs"]

    if not os.path.isdir(args.entrada):
        os.makedirs(args.entrada)
        print(f"Pasta criada: {os.path.relpath(args.entrada, BASE_DIR)}/")
        print("Coloque lá as imagens do Gemini com o nome do ID (ex.: jefferson_serio.png) e rode de novo.")
        return 0

    encontrados = arquivos_de_entrada(args.entrada)
    ids = args.ids or list(encontrados)
    if not ids:
        print(f"Nenhuma imagem em {os.path.relpath(args.entrada, BASE_DIR)}/")
        return 0

    carimbo = time.strftime("%Y%m%d-%H%M%S")
    falhas = 0
    for asset_id in ids:
        categoria, entrada = localizar(manifesto, asset_id)
        modo = modo_de(categoria, asset_id)
        if modo is None:
            print(f"{VERMELHO}IGNORADO{FIM}  {asset_id}: não é um ID do manifesto (o nome do arquivo deve ser o ID)")
            falhas += 1
            continue
        if asset_id not in encontrados:
            print(f"{VERMELHO}FALTA{FIM}     {asset_id}: nenhum arquivo em {os.path.relpath(args.entrada, BASE_DIR)}/")
            falhas += 1
            continue

        print(f"{asset_id}  {CINZA}({modo}, {os.path.basename(encontrados[asset_id])}){FIM}")
        try:
            resultado = MODOS[modo](carregar(encontrados[asset_id]), entrada, specs, args)
        except (ValueError, pygame.error) as erro:
            print(f"    {VERMELHO}ERRO: {erro}{FIM}")
            falhas += 1
            continue

        destino = assets.caminho(categoria, asset_id)
        if args.saida:
            destino = os.path.join(args.saida, os.path.basename(destino))
        elif not args.sem_backup:
            fazer_backup(destino, carimbo)
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        pygame.image.save(resultado, destino)
        largura, altura = resultado.get_size()
        print(f"    {VERDE}OK{FIM} {largura}x{altura} -> {exibir(destino)}")

    if not args.saida and not args.sem_backup and os.path.isdir(os.path.join(BACKUP_DIR, carimbo)):
        print(f"\nArquivos antigos guardados em {os.path.relpath(os.path.join(BACKUP_DIR, carimbo), BASE_DIR)}/")
    print("Confira com: python tools/checar_assets.py  e  python main.py --galeria")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
