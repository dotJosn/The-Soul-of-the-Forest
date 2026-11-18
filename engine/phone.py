"""
engine/phone.py — Sistema do aparelho telefônico da guarita.
"""

import math
import pygame

from engine import superficies

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, AMBER, GRAY,
)


class PhoneSystem:
    """Interface do telefone: chamadas recebidas e agenda de contatos."""

    def __init__(self, fontes, assets):
        self.fontes = fontes
        self.assets = assets
        self.ativo = False
        self.modo = None  # "incoming" ou "contacts"

        # Chamada recebida
        self.caller_name = ""
        self.caller_desc = ""
        self.on_atender = None
        self.on_ignorar = None
        self.ring_timer = 0.0

        # Agenda de contatos
        self.contatos = []
        self.on_selecionar_contato = None
        self.on_fechar_agenda = None
        self.hover_contato = -1
        self.rects_contatos = []

        # Botões da chamada recebida
        self.btn_atender_rect = pygame.Rect(SCREEN_WIDTH // 2 - 210, SCREEN_HEIGHT // 2 + 100, 190, 50)
        self.btn_ignorar_rect = pygame.Rect(SCREEN_WIDTH // 2 + 20, SCREEN_HEIGHT // 2 + 100, 190, 50)

        self._icone = None   # Cache do ícone de chamada já reduzido

    def tocar_chamada(self, caller_name, on_atender=None, on_ignorar=None, descricao=""):
        """Exibe tela de chamada recebida."""
        self.caller_name = caller_name
        self.caller_desc = descricao
        self.on_atender = on_atender
        self.on_ignorar = on_ignorar
        self.modo = "incoming"
        self.ativo = True
        self.ring_timer = 0.0

    def abrir_agenda(self, contatos, on_selecionar=None, on_fechar=None):
        """Exibe lista de contatos para discagem."""
        self.contatos = contatos
        self.on_selecionar_contato = on_selecionar
        self.on_fechar_agenda = on_fechar
        self.modo = "contacts"
        self.ativo = True
        self.hover_contato = -1
        self._calcular_rects_agenda()

    def fechar(self):
        """Fecha a tela do telefone."""
        self.ativo = False
        self.modo = None

    def _painel_agenda(self):
        """Retângulo do painel da agenda: ele acompanha a quantidade de contatos.
        Com dois contatos, uma caixa fixa deixaria dois terços de vazio na tela."""
        altura = 120 + max(1, len(self.contatos)) * 56 + 60
        return pygame.Rect(SCREEN_WIDTH // 2 - 300, (SCREEN_HEIGHT - altura) // 2, 600, altura)

    def _calcular_rects_agenda(self):
        """Calcula os retângulos de clique para os contatos."""
        y_ini = self._painel_agenda().y + 90
        self.rects_contatos = [
            pygame.Rect(SCREEN_WIDTH // 2 - 260, y_ini + i * 56, 520, 46)
            for i in range(len(self.contatos))
        ]

    def handle_event(self, evento):
        """Processa interações com mouse e teclado."""
        if not self.ativo:
            return False

        if self.modo == "incoming":
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if self.btn_atender_rect.collidepoint(evento.pos):
                    self.fechar()
                    if self.on_atender:
                        self.on_atender()
                    return True
                elif self.btn_ignorar_rect.collidepoint(evento.pos):
                    self.fechar()
                    if self.on_ignorar:
                        self.on_ignorar()
                    return True
            elif evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_a):
                    self.fechar()
                    if self.on_atender:
                        self.on_atender()
                    return True
                elif evento.key in (pygame.K_ESCAPE, pygame.K_i):
                    self.fechar()
                    if self.on_ignorar:
                        self.on_ignorar()
                    return True

        elif self.modo == "contacts":
            if evento.type == pygame.MOUSEMOTION:
                self.hover_contato = next(
                    (i for i, r in enumerate(self.rects_contatos) if r.collidepoint(evento.pos)), -1
                )
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                for i, r in enumerate(self.rects_contatos):
                    if r.collidepoint(evento.pos):
                        contato = self.contatos[i]
                        self.fechar()
                        if self.on_selecionar_contato:
                            self.on_selecionar_contato(contato)
                        return True
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE and self.on_fechar_agenda:
                    self.fechar()
                    self.on_fechar_agenda()
                    return True
                if pygame.K_1 <= evento.key < pygame.K_1 + len(self.contatos):
                    idx = evento.key - pygame.K_1
                    contato = self.contatos[idx]
                    self.fechar()
                    if self.on_selecionar_contato:
                        self.on_selecionar_contato(contato)
                    return True

        return True

    def update(self, dt):
        if not self.ativo:
            return
        self.ring_timer += dt

    def draw(self, tela):
        if not self.ativo:
            return

        # Fundo específico do telefone
        fundo = self.assets.fundo("tela_telefone")
        tela.blit(fundo, (0, 0))

        # Overlay para contraste
        tela.blit(superficies.veu((10, 15, 25, 180)), (0, 0))

        if self.modo == "incoming":
            self._draw_incoming(tela)
        elif self.modo == "contacts":
            self._draw_contacts(tela)

    def _draw_incoming(self, tela):
        """Renderiza a interface de chamada recebida."""
        painel = pygame.Rect(SCREEN_WIDTH // 2 - 280, SCREEN_HEIGHT // 2 - 160, 560, 360)
        tela.blit(superficies.painel(painel.width, painel.height, (20, 26, 38, 230)), painel.topleft)

        # Borda piscante de toque
        pulso = abs(math.sin(self.ring_timer * 4))
        cor_borda = (int(AMBER[0] * pulso + 60 * (1 - pulso)),
                     int(AMBER[1] * pulso + 60 * (1 - pulso)),
                     30)
        pygame.draw.rect(tela, cor_borda, painel, 3, border_radius=10)

        # Textos
        fonte_tit = self.fontes["nome"]
        fonte_corpo = self.fontes["dialogo"]

        sub = self.fontes["hud"].render("CHAMADA RECEBIDA...", True, AMBER)
        tela.blit(sub, sub.get_rect(center=(painel.centerx, painel.y + 40)))

        nome = fonte_tit.render(self.caller_name, True, WHITE)
        tela.blit(nome, nome.get_rect(center=(painel.centerx, painel.y + 85)))

        if self.caller_desc:
            desc = self.fontes["hud"].render(self.caller_desc, True, GRAY)
            tela.blit(desc, desc.get_rect(center=(painel.centerx, painel.y + 125)))

        self._desenhar_icone(tela, painel)

        # Botão Atender
        pygame.draw.rect(tela, (40, 120, 60), self.btn_atender_rect, border_radius=8)
        pygame.draw.rect(tela, WHITE, self.btn_atender_rect, 2, border_radius=8)
        txt_atender = fonte_corpo.render("Atender [Enter]", True, WHITE)
        tela.blit(txt_atender, txt_atender.get_rect(center=self.btn_atender_rect.center))

        # Botão Ignorar
        pygame.draw.rect(tela, (120, 40, 40), self.btn_ignorar_rect, border_radius=8)
        pygame.draw.rect(tela, WHITE, self.btn_ignorar_rect, 2, border_radius=8)
        txt_ignorar = fonte_corpo.render("Ignorar [Esc]", True, WHITE)
        tela.blit(txt_ignorar, txt_ignorar.get_rect(center=self.btn_ignorar_rect.center))

    def _desenhar_icone(self, tela, painel):
        """Ícone do telefone entre o nome e os botões, tremendo enquanto toca."""
        if self._icone is None:
            imagem = self.assets.ui("icone_telefone") if self.assets else None
            if imagem is None:
                return
            self._icone = imagem   # 128px nativos: reduzir com smoothscale borrava o pixel art
        # Treme meio segundo, para meio segundo — o ritmo de um toque
        tremor = int(math.sin(self.ring_timer * 40) * 3) if self.ring_timer % 1.0 < 0.5 else 0
        tela.blit(self._icone, self._icone.get_rect(center=(painel.centerx + tremor, painel.y + 200)))

    def _draw_contacts(self, tela):
        """Renderiza a agenda telefônica."""
        painel = self._painel_agenda()
        tela.blit(superficies.painel(painel.width, painel.height, (16, 22, 32, 235)), painel.topleft)
        pygame.draw.rect(tela, AMBER, painel, 2, border_radius=8)

        tit = self.fontes["nome"].render("AGENDA DE CONTATOS — GUARITA", True, AMBER)
        tela.blit(tit, tit.get_rect(center=(painel.centerx, painel.y + 45)))

        for i, contato in enumerate(self.contatos):
            if i >= len(self.rects_contatos):
                break
            rect = self.rects_contatos[i]
            hover = (i == self.hover_contato)

            cor_bg = (40, 50, 70) if hover else (25, 32, 46)
            pygame.draw.rect(tela, cor_bg, rect, border_radius=6)
            pygame.draw.rect(tela, AMBER if hover else GRAY, rect, 1, border_radius=6)

            txt = f"{i + 1}. {contato['name']} — {contato.get('number', 'Sem número')} ({contato.get('descricao', '')})"
            render_txt = self.fontes["hud"].render(txt, True, WHITE if hover else GRAY)
            tela.blit(render_txt, (rect.x + 14, rect.y + 12))

        dica = "Pressione o número ou clique para ligar"
        if self.on_fechar_agenda:
            dica += " · [Esc] Fechar"
        aviso = self.fontes["hud"].render(dica, True, GRAY)
        tela.blit(aviso, aviso.get_rect(center=(painel.centerx, painel.bottom - 30)))
