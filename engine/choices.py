"""
engine/choices.py — Menu de escolhas e menu de navegação com verificação de orçamento.
"""

import pygame

from engine import superficies

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, DIALOG_BOX_MARGIN, CHOICE_NORMAL, CHOICE_HOVER,
    CHOICE_DISABLED, WHITE, AMBER, GRAY,
)


class ChoiceMenu:
    """Lista de botões clicáveis com verificação de saldo financeiro."""

    LARGURA_MIN = 520
    LARGURA_MAX = SCREEN_WIDTH - DIALOG_BOX_MARGIN * 2 - 100
    ALTURA = 64
    ESPACO = 6

    def __init__(self, fonte, game_state=None, y_topo=None, assets=None):
        self.fonte = fonte
        self.assets = assets      # Com assets, os botões usam a arte de assets/ui
        self.y_topo = y_topo      # Fixa o topo da pilha (menu); None = encosta embaixo
        self.game_state = game_state
        self.opcoes = []          # [{"text": str, ...}]
        self.rects = []
        self.hover = -1
        self.ativo = False
        self.escurecer = True
        self.mensagens_bloqueio = {}

    def definir(self, opcoes, escurecer=True, game_state=None):
        """opcoes: lista de dicts com a chave 'text' (opcional 'modify_money', 'set_flag', etc.)."""
        self.opcoes = opcoes
        self.escurecer = escurecer
        if game_state is not None:
            self.game_state = game_state
        self.ativo = True
        self.hover = -1
        self._calcular_rects()

    def _bloqueio(self, opcao):
        """Motivo pelo qual a opção está trancada, ou None se dá para escolher.

        Três requisitos, todos opcionais no nó do roteiro: verba (o próprio
        'modify_money' negativo), um item no bolso ('requires_flag' /
        'requires_var' + 'requires_min') e algo que ainda NÃO foi feito
        ('requires_flag_off' — é o que impede pegar o mesmo galão duas vezes).
        """
        if not self.game_state:
            return None

        custo = opcao.get("modify_money", 0)
        if custo < 0 and self.game_state.get("dinheiro", 0) + custo < 0:
            return opcao.get("bloqueio", "Sem verba suficiente")

        exige = opcao.get("requires_flag")
        if exige and not self.game_state.get(exige):
            return opcao.get("bloqueio", "Você não tem o que precisa")

        proibe = opcao.get("requires_flag_off")
        if proibe and self.game_state.get(proibe):
            return opcao.get("bloqueio", "Já foi feito")

        var = opcao.get("requires_var")
        if var and self.game_state.get(var, 0) < opcao.get("requires_min", 1):
            return opcao.get("bloqueio", "Você não tem o que precisa")

        return None

    def _pode_escolher(self, opcao):
        """Verifica se a opção está liberada (verba e itens exigidos)."""
        return self._bloqueio(opcao) is None

    def _calcular_rects(self):
        """Empilha os botões no centro da tela."""
        # A largura acompanha o texto mais longo: botões de 1180px com uma
        # frase curta no meio pareciam faixas vazias atravessando a tela.
        maior = max((self.fonte.size(self._rotulo(o))[0] for o in self.opcoes), default=0)
        largura = max(self.LARGURA_MIN, min(self.LARGURA_MAX, maior + 140))
        altura, espaco = self.ALTURA, self.ESPACO
        total = len(self.opcoes) * altura + (len(self.opcoes) - 1) * espaco
        # Empilha a partir de baixo: assim os botões ocupam a faixa da caixa de
        # diálogo (que fica oculta na escolha) e nunca cobrem o rosto do busto.
        y0 = SCREEN_HEIGHT - total - (70 if self.escurecer else 90)
        if self.y_topo is not None:
            y0 = self.y_topo
        x0 = (SCREEN_WIDTH - largura) // 2
        self.rects = [
            pygame.Rect(x0, y0 + i * (altura + espaco), largura, altura)
            for i in range(len(self.opcoes))
        ]

    def handle_event(self, evento):
        """Devolve o índice da opção clicada (se habilitada), ou None."""
        if not self.ativo:
            return None

        if evento.type == pygame.MOUSEMOTION:
            self.hover = next((i for i, r in enumerate(self.rects) if r.collidepoint(evento.pos)), -1)
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            for i, rect in enumerate(self.rects):
                if rect.collidepoint(evento.pos):
                    if self._pode_escolher(self.opcoes[i]):
                        self.ativo = False
                        return i
        elif evento.type == pygame.KEYDOWN:
            # Teclas 1..9 selecionam direto
            if pygame.K_1 <= evento.key < pygame.K_1 + len(self.opcoes):
                idx = evento.key - pygame.K_1
                if self._pode_escolher(self.opcoes[idx]):
                    self.ativo = False
                    return idx
            if evento.key == pygame.K_DOWN:
                self.hover = (self.hover + 1) % len(self.opcoes)
            elif evento.key == pygame.K_UP:
                self.hover = (self.hover - 1) % len(self.opcoes)
            elif evento.key in (pygame.K_RETURN, pygame.K_SPACE) and self.hover >= 0:
                if self._pode_escolher(self.opcoes[self.hover]):
                    self.ativo = False
                    return self.hover
        return None

    def draw(self, tela):
        """Desenha o overlay e os botões de escolha."""
        if not self.ativo:
            return

        if self.escurecer:
            tela.blit(superficies.veu((0, 0, 0, 150)), (0, 0))

        for i, opcao in enumerate(self.opcoes):
            rect = self.rects[i]
            habilitada = self._pode_escolher(opcao)
            selecionado = (i == self.hover) and habilitada

            if not habilitada:
                cor_fundo, cor_borda, cor_texto = CHOICE_DISABLED, (70, 70, 80), GRAY
            elif selecionado:
                cor_fundo, cor_borda, cor_texto = CHOICE_HOVER, AMBER, WHITE
            else:
                cor_fundo, cor_borda, cor_texto = CHOICE_NORMAL, (120, 110, 90), (225, 225, 225)

            arte = self._arte_botao(habilitada, selecionado)
            if arte is not None:
                tela.blit(superficies.nove_fatias(arte, rect.width, rect.height), rect.topleft)
            else:
                tela.blit(superficies.painel(rect.width, rect.height, (*cor_fundo, 225)), rect.topleft)
                pygame.draw.rect(tela, cor_borda, rect, 2 if selecionado else 1, border_radius=6)
            if selecionado and arte is None:
                # Barra âmbar à esquerda: mostra o foco sem depender só da cor da borda
                pygame.draw.rect(tela, AMBER, (rect.x + 6, rect.y + 10, 4, rect.height - 20),
                                 border_radius=2)

            # Número da tecla de atalho (1-9), que já funcionava mas não aparecia
            if i < 9:
                tecla = self.fonte.render(str(i + 1), True, AMBER if habilitada else (90, 90, 90))
                # Afastado da borda: os cantos da moldura têm folhas
                tela.blit(tecla, tecla.get_rect(midleft=(rect.x + 34, rect.centery)))

            texto = self.fonte.render(self._rotulo(opcao), True, cor_texto)
            tela.blit(texto, texto.get_rect(center=rect.center))

    def _arte_botao(self, habilitada, selecionado):
        """Moldura do botão no estado certo, ou None para cair no desenho vetorial."""
        if self.assets is None:
            return None
        if not habilitada:
            return self.assets.ui("botao_desabilitado") or self.assets.ui("botao_normal")
        if selecionado:
            return self.assets.ui("botao_hover") or self.assets.ui("botao_normal")
        return self.assets.ui("botao_normal")

    def _rotulo(self, opcao):
        """Texto do botão; opções trancadas ganham o motivo ao lado."""
        texto = opcao["text"]
        motivo = self._bloqueio(opcao)
        if motivo:
            com_motivo = f"{texto}  — {motivo}"
            if self.fonte.size(com_motivo)[0] <= self.LARGURA_MAX - 90:
                texto = com_motivo
        return texto
