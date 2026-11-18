"""
engine/dialogue.py — Caixa de diálogo com efeito typewriter.
"""

import pygame

from engine import superficies

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, DIALOG_BOX_HEIGHT, DIALOG_BOX_MARGIN, DIALOG_PADDING,
    DIALOG_BG, TEXT_SPEED, WHITE, GRAY, THOUGHT_COLOR, CHARACTER_COLORS,
)


class DialogueBox:
    """Revela o texto letra por letra e espera o jogador avançar."""

    def __init__(self, fonte_dialogo, fonte_nome, assets=None):
        self.fonte_dialogo = fonte_dialogo
        self.fonte_nome = fonte_nome
        self.assets = assets

        self.speaker = None
        self.estilo = "dialogue"
        self.texto_completo = ""
        self.texto_visivel = ""
        self.indice = 0
        self.timer = 0.0
        self.terminou = False          # Todo o texto já foi revelado
        self.aguardando = False        # Esperando o clique/tecla para seguir
        self.visivel = False

        self._linhas = []              # Quebra de linha do texto COMPLETO
        self._render_cache = None      # (indice, [(surface, y_rel)])
        self._moldura = None           # (fonte original, moldura já escalada)
        self._nome_render = None

    def set_line(self, speaker, texto, estilo="dialogue"):
        """Define a linha atual. Chamado pelo interpretador do roteiro."""
        self.speaker = speaker
        self.estilo = estilo
        self.texto_completo = f"({texto})" if estilo == "thought" else texto
        self.texto_visivel = ""
        self.indice = 0
        self.timer = 0.0
        self.terminou = False
        self.aguardando = False
        self.visivel = True
        # Quebra calculada uma vez, sobre o texto inteiro: durante o typewriter
        # as palavras já nascem na linha certa, em vez de pularem de linha
        # quando a palavra parcial deixa de caber.
        largura = SCREEN_WIDTH - DIALOG_BOX_MARGIN * 2 - DIALOG_PADDING * 2
        self._linhas = self._quebrar(self.texto_completo, largura)
        self._render_cache = None
        self._nome_render = None
        if speaker and estilo == "dialogue":
            cor_nome = CHARACTER_COLORS.get(speaker, WHITE)
            self._nome_render = self.fonte_nome.render(speaker, True, cor_nome)

    def limpar(self):
        """Esconde a caixa (usado em telas de menu, telefone, computador)."""
        self.visivel = False
        self.texto_completo = ""
        self.texto_visivel = ""

    def handle_event(self, evento):
        """
        Trata clique/Espaço/Enter.
        Retorna True quando o jogador pediu para AVANÇAR para o próximo nó.
        """
        if not self.visivel:
            return False
        clicou = evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1
        teclou = evento.type == pygame.KEYDOWN and evento.key in (pygame.K_SPACE, pygame.K_RETURN)
        if not (clicou or teclou):
            return False

        if not self.terminou:
            # Primeiro toque: revela o texto inteiro de uma vez.
            self.texto_visivel = self.texto_completo
            self.indice = len(self.texto_completo)
            self.terminou = True
            self.aguardando = True
            return False

        if self.aguardando:
            self.aguardando = False
            return True
        return False

    def update(self, dt):
        """Avança o typewriter. dt em segundos."""
        if self.terminou or not self.visivel:
            return
        self.timer += dt
        while self.timer >= TEXT_SPEED and self.indice < len(self.texto_completo):
            self.timer -= TEXT_SPEED
            self.indice += 1
        self.texto_visivel = self.texto_completo[:self.indice]
        if self.indice >= len(self.texto_completo):
            self.terminou = True
            self.aguardando = True

    def draw(self, tela):
        """Desenha a caixa, o nome e o texto já revelado."""
        if not self.visivel or not self.texto_completo:
            return

        largura = SCREEN_WIDTH - DIALOG_BOX_MARGIN * 2
        y_caixa = SCREEN_HEIGHT - DIALOG_BOX_HEIGHT - DIALOG_BOX_MARGIN

        tela.blit(self._caixa(largura), (DIALOG_BOX_MARGIN, y_caixa))

        x = DIALOG_BOX_MARGIN + DIALOG_PADDING
        recuo_topo = max(28, DIALOG_PADDING - max(0, len(self._linhas) - 3) * 8)
        y = y_caixa + recuo_topo

        if self._nome_render is not None:
            tela.blit(self._nome_render, (x, y))
            y += self._nome_render.get_height() + 8

        for render, dy in self._renders_visiveis():
            tela.blit(render, (x, y + dy))

        if self.aguardando:
            self._desenhar_indicador(tela)

    def _caixa(self, largura):
        """Moldura da caixa, escalada uma única vez (antes era a cada quadro)."""
        moldura = self.assets.ui("caixa_dialogo") if self.assets else None
        if self._moldura is None or self._moldura[0] is not moldura:
            if moldura is not None:
                pronta = pygame.transform.smoothscale(moldura, (largura, DIALOG_BOX_HEIGHT))
            else:
                pronta = superficies.painel(largura, DIALOG_BOX_HEIGHT, DIALOG_BG).copy()
                pygame.draw.rect(pronta, (90, 90, 90, 120), pronta.get_rect(), 2, border_radius=6)
            self._moldura = (moldura, pronta)
        return self._moldura[1]

    def _quebrar(self, texto, largura_max):
        """Divide o texto em linhas que cabem na caixa: [(inicio, fim)] em índices."""
        linhas = []
        inicio = 0
        fim_ok = 0
        pos = 0
        for palavra in texto.split(" "):
            fim = pos + len(palavra)
            if fim_ok > inicio and self.fonte_dialogo.size(texto[inicio:fim])[0] > largura_max:
                linhas.append((inicio, fim_ok))
                inicio = pos
            fim_ok = fim
            pos = fim + 1
        linhas.append((inicio, len(texto)))
        return linhas

    def _renders_visiveis(self):
        """Linhas já reveladas, renderizadas só quando o índice muda."""
        if self._render_cache is not None and self._render_cache[0] == self.indice:
            return self._render_cache[1]
        cor = {"thought": THOUGHT_COLOR, "narration": GRAY}.get(self.estilo, WHITE)
        altura = self.fonte_dialogo.get_linesize() + 4
        renders = []
        for n, (inicio, fim) in enumerate(self._linhas):
            if inicio >= self.indice:
                break
            trecho = self.texto_completo[inicio:min(fim, self.indice)]
            if trecho.strip():
                renders.append((self.fonte_dialogo.render(trecho, True, cor), n * altura))
        self._render_cache = (self.indice, renders)
        return renders

    @staticmethod
    def _desenhar_indicador(tela):
        """Triângulo piscante no canto da caixa: 'pode continuar'."""
        if (pygame.time.get_ticks() // 500) % 2:
            return
        x = SCREEN_WIDTH - DIALOG_BOX_MARGIN - 30
        y = SCREEN_HEIGHT - DIALOG_BOX_MARGIN - 25
        pygame.draw.polygon(tela, WHITE, [(x, y), (x + 12, y), (x + 6, y + 10)])
