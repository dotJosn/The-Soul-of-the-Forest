"""
scenes/asset_gallery.py — Galeria de arte para conferência e testes de assets.
"""

import os
import pygame

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, BASE_DIR, SPRITE_POSITIONS, DIALOG_BOX_HEIGHT,
    DIALOG_BOX_MARGIN, WHITE, AMBER, GRAY, RED_FIRE,
)
from engine.scene_manager import Scene


class AssetGallery(Scene):
    """Navega por todas as imagens do manifesto e mostra o estado de cada uma."""

    CATEGORIAS = ["backgrounds", "sprites", "efeitos", "ui"]

    def __init__(self, game):
        super().__init__(game)
        self.categoria = 0
        self.indice = 0
        self.fundo_teste = 0
        self.posicao = 2                 # Índice em SPRITE_POSITIONS ("center")
        self.mostrar_caixa = True
        self._dimensoes = {}

    @property
    def categoria_atual(self):
        return self.CATEGORIAS[self.categoria]

    def _ids(self, categoria=None):
        return list(self.game.assets.manifesto.get(categoria or self.categoria_atual, {}).keys())

    @property
    def id_atual(self):
        ids = self._ids()
        return ids[self.indice % len(ids)] if ids else None

    def _dimensao_arquivo(self, categoria, asset_id):
        caminho = self.game.assets.caminho(categoria, asset_id)
        if caminho not in self._dimensoes:
            if os.path.exists(caminho):
                imagem = pygame.image.load(caminho)
                self._dimensoes[caminho] = imagem.get_size()
            else:
                self._dimensoes[caminho] = None
        return self._dimensoes[caminho]

    def handle_events(self, eventos):
        for evento in eventos:
            if evento.type != pygame.KEYDOWN:
                continue
            if evento.key == pygame.K_ESCAPE:
                from scenes.main_menu import MainMenu
                self.next_scene = MainMenu(self.game)
            elif evento.key == pygame.K_RIGHT:
                self.indice += 1
            elif evento.key == pygame.K_LEFT:
                self.indice -= 1
            elif evento.key == pygame.K_TAB:
                self.categoria = (self.categoria + 1) % len(self.CATEGORIAS)
                self.indice = 0
            elif evento.key == pygame.K_b:
                self.fundo_teste += 1
            elif evento.key == pygame.K_p:
                self.posicao = (self.posicao + 1) % len(SPRITE_POSITIONS)
            elif evento.key == pygame.K_d:
                self.mostrar_caixa = not self.mostrar_caixa
            elif evento.key == pygame.K_F5:
                self._dimensoes.clear()

    def update(self, dt):
        pass

    def draw(self, tela):
        asset_id = self.id_atual
        categoria = self.categoria_atual
        if asset_id is None:
            tela.fill((20, 20, 24))
            return

        fundos = self._ids("backgrounds")
        if categoria == "backgrounds":
            tela.blit(self.game.assets.fundo(asset_id), (0, 0))
        else:
            fundo_id = fundos[self.fundo_teste % len(fundos)] if fundos else "sala_centro"
            tela.blit(self.game.assets.fundo(fundo_id), (0, 0))

        if categoria in ("sprites", "efeitos"):
            imagem = (self.game.assets.sprite(asset_id) if categoria == "sprites"
                      else self.game.assets.efeito(asset_id))
            nome_pos = list(SPRITE_POSITIONS)[self.posicao]
            centro_x = int(SCREEN_WIDTH * SPRITE_POSITIONS[nome_pos])
            tela.blit(imagem, imagem.get_rect(midbottom=(centro_x, SCREEN_HEIGHT)))
        elif categoria == "ui":
            imagem = self.game.assets.ui(asset_id, obrigatorio=True)
            if imagem:
                tela.blit(imagem, imagem.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))

        if self.mostrar_caixa:
            self._desenhar_area_dialogo(tela)
        self._desenhar_painel(tela, categoria, asset_id)

    def _desenhar_area_dialogo(self, tela):
        rect = pygame.Rect(DIALOG_BOX_MARGIN,
                           SCREEN_HEIGHT - DIALOG_BOX_HEIGHT - DIALOG_BOX_MARGIN,
                           SCREEN_WIDTH - DIALOG_BOX_MARGIN * 2, DIALOG_BOX_HEIGHT)
        caixa = pygame.Surface(rect.size, pygame.SRCALPHA)
        caixa.fill((0, 0, 0, 140))
        tela.blit(caixa, rect.topleft)
        pygame.draw.rect(tela, (120, 120, 120), rect, 1)
        aviso = self.game.fontes["debug"].render(
            "área da caixa de diálogo (tecla D)", True, GRAY)
        tela.blit(aviso, (rect.x + 10, rect.y + 8))

    def _desenhar_painel(self, tela, categoria, asset_id):
        entrada = self.game.assets.manifesto[categoria][asset_id]
        existe = self.game.assets.existe(categoria, asset_id)
        dimensao = self._dimensao_arquivo(categoria, asset_id)
        ids = self._ids()

        linhas = [
            (f"[{categoria}] {self.indice % len(ids) + 1}/{len(ids)}  ·  Tab troca categoria", GRAY),
            (asset_id, AMBER),
            (os.path.relpath(self.game.assets.caminho(categoria, asset_id), BASE_DIR), WHITE),
            ("ARTE ENTREGUE" if existe else "PLACEHOLDER — arquivo ainda não existe",
             (120, 230, 120) if existe else RED_FIRE),
        ]
        if dimensao:
            linhas.append((f"tamanho do arquivo: {dimensao[0]}x{dimensao[1]} px", GRAY))
        if entrada.get("altura_relativa"):
            altura = int(SCREEN_HEIGHT * entrada["altura_relativa"])
            linhas.append((f"altura em cena: {altura} px ({entrada['altura_relativa']} da tela)", GRAY))
        if categoria in ("sprites", "efeitos"):
            linhas.append((f"posição: {list(SPRITE_POSITIONS)[self.posicao]} (P) · fundo de teste (B)", GRAY))
        linhas += [("", GRAY)] + [(t, GRAY) for t in self._quebrar(entrada.get("descricao", ""), 62)]

        fonte = self.game.fontes["debug"]
        largura = max(fonte.size(t)[0] for t, _ in linhas) + 24
        fundo = pygame.Surface((largura, len(linhas) * 19 + 16), pygame.SRCALPHA)
        fundo.fill((0, 0, 0, 190))
        tela.blit(fundo, (12, 12))
        for i, (texto, cor) in enumerate(linhas):
            tela.blit(fonte.render(texto, True, cor), (24, 20 + i * 19))

    @staticmethod
    def _quebrar(texto, largura):
        palavras, linhas, atual = texto.split(), [], ""
        for palavra in palavras:
            if len(atual) + len(palavra) + 1 > largura:
                linhas.append(atual)
                atual = palavra
            else:
                atual = f"{atual} {palavra}".strip()
        if atual:
            linhas.append(atual)
        return linhas
