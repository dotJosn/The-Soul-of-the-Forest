"""
engine/assets.py — Gerenciador de imagens (o "encanamento" da arte do jogo).

Ideia central: o código nunca escreve nome de arquivo. Ele pede um ID
("sala_centro", "jefferson_sorrindo") e este módulo resolve o caminho lendo
data/assets_manifest.json, carrega, escala, guarda em cache e devolve a Surface.

Se o arquivo ainda não existe, devolve um PLACEHOLDER desenhado em tempo real
(retângulo com o nome do asset escrito). Assim o jogo roda do começo ao fim
mesmo sem nenhuma arte pronta, e cada imagem entregue substitui um placeholder
sem tocar em uma linha de código.
"""

import json
import os

import pygame

from config import (
    ASSETS_MANIFEST, BASE_DIR, BACKGROUNDS_DIR, SPRITES_DIR, UI_DIR,
    SCREEN_WIDTH, SCREEN_HEIGHT, USE_PLACEHOLDERS, WHITE, GRAY, SPRITE_CANVAS_SCALE,
)

# Pasta padrão de cada categoria do manifesto.
PASTAS_PADRAO = {
    "backgrounds": BACKGROUNDS_DIR,
    "sprites": SPRITES_DIR,
    "ui": UI_DIR,
    "efeitos": SPRITES_DIR,
}


class AssetError(Exception):
    """Erro de asset (arquivo ausente com placeholders desligados, ID inválido...)."""


class AssetManager:
    """Carrega, escala e guarda em cache todas as imagens do jogo."""

    def __init__(self, caminho_manifesto=ASSETS_MANIFEST):
        self.caminho_manifesto = caminho_manifesto
        self.manifesto = self._carregar_manifesto()
        self.cache = {}          # (categoria, id) -> Surface pronta para blit
        self.ausentes = set()    # (categoria, id) dos assets que caíram em placeholder
        self._fonte_placeholder = None

    # ------------------------------------------------------------------ setup
    def _carregar_manifesto(self):
        """Lê o JSON que descreve todas as imagens esperadas."""
        with open(self.caminho_manifesto, encoding="utf-8") as arquivo:
            return json.load(arquivo)

    def _entrada(self, categoria, asset_id):
        """Devolve o dicionário de metadados de um asset, ou levanta erro."""
        try:
            return self.manifesto[categoria][asset_id]
        except KeyError:
            raise AssetError(
                f"Asset '{asset_id}' não existe na categoria '{categoria}' "
                f"do arquivo {os.path.basename(self.caminho_manifesto)}."
            )

    def caminho(self, categoria, asset_id):
        """Caminho absoluto do arquivo de imagem de um asset."""
        entrada = self._entrada(categoria, asset_id)
        if "pasta" in entrada:
            pasta = os.path.join(BASE_DIR, entrada["pasta"])
        else:
            pasta = PASTAS_PADRAO[categoria]
        return os.path.join(pasta, entrada["arquivo"])

    # ------------------------------------------------------------ API pública
    def fundo(self, asset_id):
        """Imagem de fundo já ajustada para 1280x720 (recorte central tipo 'cover')."""
        return self._obter("backgrounds", asset_id)

    def sprite(self, asset_id):
        """Sprite de personagem escalado pela altura definida no manifesto."""
        return self._obter("sprites", asset_id)

    def efeito(self, asset_id):
        """Imagem de efeito (silhueta, feixe do Boitatá, vinheta)."""
        return self._obter("efeitos", asset_id)

    def ui(self, asset_id, obrigatorio=False):
        """Elemento de interface. Devolve None se opcional e ausente."""
        if not obrigatorio and not os.path.exists(self.caminho("ui", asset_id)):
            return None
        return self._obter("ui", asset_id)

    def existe(self, categoria, asset_id):
        """True se o arquivo de imagem realmente está no disco."""
        return os.path.exists(self.caminho(categoria, asset_id))

    def recarregar(self):
        """Limpa o cache e relê o manifesto (F5)."""
        self.cache.clear()
        self.ausentes.clear()
        self.manifesto = self._carregar_manifesto()

    def relatorio(self):
        """Percorre o manifesto e devolve o estado de cada imagem."""
        linhas = []
        for categoria in ("backgrounds", "sprites", "efeitos", "ui"):
            for asset_id, entrada in self.manifesto.get(categoria, {}).items():
                linhas.append({
                    "categoria": categoria,
                    "id": asset_id,
                    "arquivo": os.path.relpath(self.caminho(categoria, asset_id), BASE_DIR),
                    "existe": self.existe(categoria, asset_id),
                    "obrigatorio": entrada.get("obrigatorio", False),
                    "descricao": entrada.get("descricao", ""),
                })
        return linhas

    # ------------------------------------------------------------ carregamento
    def _obter(self, categoria, asset_id):
        """Carrega (ou pega do cache) uma imagem já escalada."""
        chave = (categoria, asset_id)
        if chave in self.cache:
            return self.cache[chave]

        entrada = self._entrada(categoria, asset_id)
        caminho = self.caminho(categoria, asset_id)

        if os.path.exists(caminho):
            imagem = pygame.image.load(caminho)
            imagem = imagem.convert_alpha() if categoria != "backgrounds" else imagem.convert()
            superficie = self._escalar(categoria, entrada, imagem)
        else:
            if not USE_PLACEHOLDERS:
                raise AssetError(f"Imagem obrigatória ausente: {caminho}")
            self.ausentes.add(chave)
            superficie = self._placeholder(categoria, asset_id, entrada)

        self.cache[chave] = superficie
        return superficie

    def _escalar(self, categoria, entrada, imagem):
        """Ajusta a imagem carregada ao tamanho que o jogo espera."""
        if categoria == "backgrounds":
            return self._ajustar_fundo(imagem)
        if categoria in ("sprites", "efeitos"):
            return self._ajustar_sprite(categoria, entrada, imagem)
        return imagem

    def _ajustar_fundo(self, imagem):
        """Fundo: amplia em fator inteiro se der; senão recorta estilo 'cover'."""
        largura, altura = imagem.get_size()
        if (largura, altura) == (SCREEN_WIDTH, SCREEN_HEIGHT):
            return imagem
        fator = self._fator_inteiro((largura, altura), (SCREEN_WIDTH, SCREEN_HEIGHT))
        if fator:
            return pygame.transform.scale(imagem, (SCREEN_WIDTH, SCREEN_HEIGHT))
        return self._cover(imagem, SCREEN_WIDTH, SCREEN_HEIGHT)

    def _ajustar_sprite(self, categoria, entrada, imagem):
        """Personagem/efeito: escala por pixel art ou por altura relativa."""
        canvas = entrada.get("canvas")
        # Bustos usam uma ampliação própria: a dos efeitos cobriria a tela toda.
        if categoria == "sprites":
            escala = SPRITE_CANVAS_SCALE
        else:
            escala = self.manifesto["specs"].get("pixel_art", {}).get("escala", 4)
        if canvas and imagem.get_size() == tuple(canvas):
            return pygame.transform.scale(imagem, (canvas[0] * escala, canvas[1] * escala))
        if canvas:
            fator = self._fator_inteiro(tuple(canvas), imagem.get_size())
            if fator == escala:
                return imagem

        altura_rel = entrada.get("altura_relativa")
        if not altura_rel:
            return imagem
        alvo_h = int(SCREEN_HEIGHT * altura_rel)
        proporcao = imagem.get_width() / imagem.get_height()
        return pygame.transform.smoothscale(imagem, (int(alvo_h * proporcao), alvo_h))

    @staticmethod
    def _fator_inteiro(origem, destino):
        """Fator de ampliação inteiro e igual nos dois eixos, ou None."""
        (lo, ao), (ld, ad) = origem, destino
        if lo and ao and ld % lo == 0 and ad % ao == 0 and ld // lo == ad // ao:
            return ld // lo
        return None

    @staticmethod
    def _cover(imagem, largura, altura):
        """Escala mantendo proporção até cobrir a tela e recorta pelo centro."""
        if imagem.get_size() == (largura, altura):
            return imagem
        escala = max(largura / imagem.get_width(), altura / imagem.get_height())
        nova = pygame.transform.smoothscale(
            imagem,
            (max(1, round(imagem.get_width() * escala)), max(1, round(imagem.get_height() * escala))),
        )
        recorte = pygame.Surface((largura, altura))
        recorte.blit(nova, ((largura - nova.get_width()) // 2, (altura - nova.get_height()) // 2))
        return recorte

    # ------------------------------------------------------------ placeholders
    def _fonte(self, tamanho=22):
        if not pygame.font.get_init():
            pygame.font.init()
        return pygame.font.SysFont("monospace", tamanho, bold=True)

    def _placeholder(self, categoria, asset_id, entrada):
        if categoria == "backgrounds":
            return self._placeholder_fundo(asset_id, entrada)
        return self._placeholder_sprite(categoria, asset_id, entrada)

    def _placeholder_fundo(self, asset_id, entrada):
        cor = tuple(entrada.get("cor_placeholder", (30, 30, 40)))
        superficie = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        superficie.fill(cor)

        cor_grade = tuple(min(255, c + 18) for c in cor)
        for x in range(0, SCREEN_WIDTH, 80):
            pygame.draw.line(superficie, cor_grade, (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, 80):
            pygame.draw.line(superficie, cor_grade, (0, y), (SCREEN_WIDTH, y))

        pygame.draw.rect(superficie, cor_grade, pygame.Rect(40, SCREEN_HEIGHT - 240, SCREEN_WIDTH - 80, 200), 1)

        fonte_g = self._fonte(34)
        fonte_p = self._fonte(18)
        titulo = fonte_g.render(f"[FUNDO] {asset_id}", True, WHITE)
        arquivo = fonte_p.render(entrada.get("arquivo", ""), True, GRAY)
        dica = fonte_p.render("1280x720 — assets/backgrounds/", True, GRAY)
        superficie.blit(titulo, titulo.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40)))
        superficie.blit(arquivo, arquivo.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 4)))
        superficie.blit(dica, dica.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30)))

        y = SCREEN_HEIGHT // 2 + 70
        for linha in self._quebrar(entrada.get("descricao", ""), fonte_p, 900):
            texto = fonte_p.render(linha, True, GRAY)
            superficie.blit(texto, texto.get_rect(center=(SCREEN_WIDTH // 2, y)))
            y += 24
        return superficie

    def _placeholder_sprite(self, categoria, asset_id, entrada):
        altura_rel = entrada.get("altura_relativa", 0.85)
        altura = int(SCREEN_HEIGHT * altura_rel)
        largura = int(altura * 0.9)
        superficie = pygame.Surface((largura, altura), pygame.SRCALPHA)

        cor = (120, 130, 150, 170)
        raio = int(altura * 0.20)
        centro_x = largura // 2
        pygame.draw.circle(superficie, cor, (centro_x, int(altura * 0.26)), raio)
        y_ombros = int(altura * 0.50)
        pygame.draw.polygon(superficie, cor, [
            (centro_x - raio, y_ombros - int(altura * 0.06)),
            (centro_x + raio, y_ombros - int(altura * 0.06)),
            (largura - int(largura * 0.08), altura),
            (int(largura * 0.08), altura),
        ])
        pygame.draw.rect(superficie, (230, 230, 240, 220), superficie.get_rect(), 2)

        fonte = self._fonte(20)
        rotulo = entrada.get("personagem", asset_id)
        expressao = entrada.get("expressao", categoria)
        for i, linha in enumerate((rotulo, expressao, entrada.get("arquivo", ""))):
            texto = fonte.render(linha, True, WHITE)
            superficie.blit(texto, texto.get_rect(center=(centro_x, int(altura * 0.62) + i * 26)))
        return superficie

    @staticmethod
    def _quebrar(texto, fonte, largura_max):
        palavras, linhas, atual = texto.split(), [], ""
        for palavra in palavras:
            teste = f"{atual} {palavra}".strip()
            if fonte.size(teste)[0] > largura_max and atual:
                linhas.append(atual)
                atual = palavra
            else:
                atual = teste
        if atual:
            linhas.append(atual)
        return linhas
