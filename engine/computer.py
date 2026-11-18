"""
engine/computer.py — Terminal CRT do monitor do guarda florestal.
"""

import pygame

from config import (
    SCREEN_WIDTH, CRT_GREEN,
    GERADOR_TANQUE_INICIAL, GERADOR_MINIMO_ARRANQUE,
)


# Largura das colunas da planilha. A soma cabe na área útil do painel CRT
# (84 caracteres na fonte monoespaçada).
COL_NOME, COL_CATEGORIA, COL_TELEFONE = 29, 20, 17
LARGURA_TABELA = COL_NOME + COL_CATEGORIA + COL_TELEFONE + 18


def _linha(nome, categoria, telefone, marca=""):
    """Monta uma linha da tabela já alinhada nas colunas."""
    return f"{nome:<{COL_NOME}}{categoria:<{COL_CATEGORIA}}{telefone:<{COL_TELEFONE}}{marca}"


# Ocorrências do terminal por noite: o jogador só vê o que já aconteceu na história.
DENUNCIAS_POR_NOITE = {
    1: [
        "• PROTOCOLO #1041: Árvore caída bloqueando parcialmente a trilha norte.",
        "  Status: Remoção agendada para a manhã. Sinalizar com cones.",
        "",
        "• PROTOCOLO #1042: Caminhão sem placa transitando pela estrada velha (trilha fechada).",
        "  Status: Passível de extração ilegal de madeira de lei. Anotar horários.",
        "",
        "• PROTOCOLO #1043: Visitantes relatam luzes estranhas entre os pinheiros da orla leste.",
        "  Status: Provável lanterna de pescadores. Sem providência.",
    ],
    2: [
        "• PROTOCOLO #1044: FOCO DE INCÊNDIO na mata leste, perto do lago.",
        "  Status: URGENTE. Acionar o Corpo de Bombeiros (Tomás).",
        "",
        "• PROTOCOLO #1045: Guarda Sebastião sem contato por rádio desde as 17h.",
        "  Status: Última posição — divisa com a área dos madeireiros.",
        "",
        "• PROTOCOLO #1042: Caminhão sem placa na estrada velha (reincidente).",
        "  Status: Pendente de fiscalização.",
    ],
    3: [
        "• PROTOCOLO #1046: Pertences do guarda Sebastião encontrados na trilha dos madeireiros.",
        "  Status: Vegetação fechou a picada. Buscas suspensas pelo temporal.",
        "",
        "• PROTOCOLO #1047: Alerta de tempestade severa para Campo Mourão e região.",
        "  Status: Permanecer na guarita. Não sair para rondas externas.",
    ],
}


class ComputerSystem:
    """Terminal do monitor CRT: consulta de denúncias, planilha e status."""

    def __init__(self, fontes, assets):
        self.fontes = fontes
        self.assets = assets
        self.ativo = False
        self.aba_atual = "planilha"  # "denuncias" | "planilha" | "gerador"
        self.on_fechar = None
        self.noite = 1
        self.game_state = None     # Planilha e denúncias refletem o que o jogador decidiu

        self.btn_denuncias = pygame.Rect(180, 140, 260, 40)
        self.btn_planilha = pygame.Rect(460, 140, 340, 40)
        self.btn_gerador = pygame.Rect(820, 140, 240, 40)
        self.btn_fechar = pygame.Rect(SCREEN_WIDTH // 2 - 100, 620, 200, 44)

    def abrir(self, aba_inicial="planilha", on_fechar=None, noite=1, game_state=None):
        """Abre a interface do computador."""
        self.noite = noite
        self.game_state = game_state
        self.aba_atual = aba_inicial
        self.on_fechar = on_fechar
        self.ativo = True

    def fechar(self):
        """Fecha o terminal."""
        self.ativo = False
        if self.on_fechar:
            cb = self.on_fechar
            self.on_fechar = None
            cb()

    def handle_event(self, evento):
        """Interações com abas e encerramento."""
        if not self.ativo:
            return False

        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.btn_denuncias.collidepoint(evento.pos):
                self.aba_atual = "denuncias"
                return True
            elif self.btn_planilha.collidepoint(evento.pos):
                self.aba_atual = "planilha"
                return True
            elif self.btn_gerador.collidepoint(evento.pos):
                self.aba_atual = "gerador"
                return True
            elif self.btn_fechar.collidepoint(evento.pos):
                self.fechar()
                return True

        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                self.fechar()
                return True
            elif evento.key == pygame.K_1:
                self.aba_atual = "denuncias"
                return True
            elif evento.key == pygame.K_2:
                self.aba_atual = "planilha"
                return True
            elif evento.key == pygame.K_3:
                self.aba_atual = "gerador"
                return True

        return True

    def update(self, dt):
        pass

    def draw(self, tela):
        if not self.ativo:
            return

        # Fundo da tela do monitor CRT
        fundo = self.assets.fundo("tela_computador")
        tela.blit(fundo, (0, 0))

        # Painel central verde-fósforo estilo terminal
        tela_crt = pygame.Rect(140, 60, 1000, 580)
        fundo_crt = pygame.Surface(tela_crt.size, pygame.SRCALPHA)
        fundo_crt.fill((4, 18, 6, 240))
        tela.blit(fundo_crt, tela_crt.topleft)
        pygame.draw.rect(tela, CRT_GREEN, tela_crt, 2, border_radius=6)

        # Cabeçalho do sistema
        tit = self.fontes["nome"].render("PARQUE LAGO AZUL — TERMINAL OPERACIONAL", True, CRT_GREEN)
        tela.blit(tit, (160, 80))
        sub = self.fontes["hud"].render("SISTEMA DE MONITORAMENTO E REGISTROS V1.4", True, CRT_GREEN)
        tela.blit(sub, (160, 112))

        # Abas de navegação
        self._desenhar_aba_botao(tela, self.btn_denuncias, "[1] Denúncias", self.aba_atual == "denuncias")
        self._desenhar_aba_botao(tela, self.btn_planilha, "[2] Planilha Operacional", self.aba_atual == "planilha")
        self._desenhar_aba_botao(tela, self.btn_gerador, "[3] Status Gerador", self.aba_atual == "gerador")

        # Linha divisória
        pygame.draw.line(tela, CRT_GREEN, (160, 195), (1120, 195), 1)

        # Conteúdo da aba
        if self.aba_atual == "denuncias":
            self._draw_denuncias(tela)
        elif self.aba_atual == "planilha":
            self._draw_planilha(tela)
        elif self.aba_atual == "gerador":
            self._draw_gerador(tela)

        # Botão Fechar / Voltar
        hover_fechar = self.btn_fechar.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(tela, (20, 60, 30) if hover_fechar else (10, 30, 15), self.btn_fechar, border_radius=6)
        pygame.draw.rect(tela, CRT_GREEN, self.btn_fechar, 1, border_radius=6)
        txt_fechar = self.fontes["hud"].render("Fechar Terminal [Esc]", True, CRT_GREEN)
        tela.blit(txt_fechar, txt_fechar.get_rect(center=self.btn_fechar.center))

    def _fonte_corpo(self):
        """Monoespaçada: é ela que alinha as colunas e os traços das tabelas."""
        return self.fontes.get("mono") or self.fontes["hud"]

    def _desenhar_aba_botao(self, tela, rect, texto, ativa):
        cor_fundo = (18, 50, 24) if ativa else (6, 20, 10)
        pygame.draw.rect(tela, cor_fundo, rect, border_radius=4)
        pygame.draw.rect(tela, CRT_GREEN if ativa else (30, 100, 45), rect, 2 if ativa else 1, border_radius=4)
        render = self.fontes["hud"].render(texto, True, CRT_GREEN if ativa else (80, 160, 95))
        tela.blit(render, render.get_rect(center=rect.center))

    def _draw_denuncias(self, tela):
        ocorrencias = list(DENUNCIAS_POR_NOITE.get(self.noite, DENUNCIAS_POR_NOITE[1]))
        # O protocolo #1042 fica aberto ou encerrado conforme a viatura chamada
        # na Noite 1 ter ou não flagrado o caminhão da madeireira.
        if self.noite == 2 and (self.game_state or {}).get("caminhao_apreendido"):
            ocorrencias = [
                "  Status: ENCERRADO. Carga de peroba-rosa apreendida pela viatura."
                if linha == "  Status: Pendente de fiscalização." else linha
                for linha in ocorrencias
            ]
        linhas = ["REGISTRO DE OCORRÊNCIAS RECENTES — PARQUE LAGO AZUL:", ""] + ocorrencias
        y = 220
        for linha in linhas:
            cor = (255, 220, 100) if "URGENTE" in linha or "INCÊNDIO" in linha else CRT_GREEN
            render = self._fonte_corpo().render(linha, True, cor)
            tela.blit(render, (170, y))
            y += 28

    def linhas_planilha(self):
        """Monta a planilha do turno.

        Ela acompanha a história: a situação de cada contato muda conforme a
        noite e conforme o que o jogador já decidiu. Nada aparece aqui antes de
        ter acontecido — na Noite 1 o terminal é aberto no tutorial, antes de
        Sebastião ligar, então ainda não há anotação nenhuma sobre a madeireira.
        """
        estado = self.game_state or {}
        noite = self.noite
        traco = "-" * LARGURA_TABELA

        # --- Situação de cada contato, conforme o que já se sabe na história.
        if noite >= 3:
            sit_madeireira = "[CONTRATO SUSPENSO]"
        elif noite == 2 and estado.get("caminhao_apreendido"):
            sit_madeireira = "[CARGA APREENDIDA]"
        elif noite == 2:
            sit_madeireira = "[EM FISCALIZAÇÃO]"
        else:
            sit_madeireira = ""

        if noite >= 3:
            sit_sebastiao = "[DESAPARECIDO]"
        elif noite == 2:
            sit_sebastiao = "[SEM CONTATO 17h]"
        else:
            sit_sebastiao = ""

        if estado.get("pagou_ricardo"):
            sit_ricardo = "[TAXA EM DIA]"
        elif noite >= 2:
            sit_ricardo = "[TAXA EM ABERTO]"
        else:
            sit_ricardo = ""

        linhas = [
            f"PLANILHA OPERACIONAL DA GUARITA — TURNO {noite} DE 3",
            "",
            _linha("EMPRESA / RESPONSÁVEL", "CATEGORIA", "TELEFONE", "SITUAÇÃO"),
            traco,
            _linha("Madeireira Vale Verde S/A", "Corte / Manejo", "(44) 99812-4011", sit_madeireira),
            _linha("Corpo de Bombeiros (Tomás)", "Resgate & Incêndio", "(44) 99723-1930"),
            _linha("Técnico de Rede (Ricardo)", "Manutenção & Peças", "(44) 99104-5520", sit_ricardo),
            _linha("Guarda Jefferson", "Turno da noite", "(44) 99841-2033"),
            _linha("Guarda Sebastião", "Ronda setor norte", "(44) 99120-7749", sit_sebastiao),
            traco,
            f"ORÇAMENTO OPERACIONAL DISPONÍVEL: R$ {estado.get('dinheiro', 0)}",
        ]

        # --- Anotações do turno: só o que o jogador de fato já viveu.
        anotacoes = []
        if estado.get("passou_numero_madeireira"):
            anotacoes.append("* Repassado a Sebastião o telefone da Vale Verde: (44) 99812-4011.")
        if noite >= 2 and estado.get("chamou_autoridades_eduardo"):
            anotacoes.append("* Viatura acionada no turno 1 (R$ 50) — autuação registrada.")
        if noite >= 2 and estado.get("caminhao_apreendido"):
            anotacoes.append("* Caminhão da Vale Verde apreendido com carga de peroba-rosa.")
        if noite >= 2 and estado.get("salvou_antonio"):
            anotacoes.append("* Guincho 4x4 liberado para o visitante Antônio (R$ 150).")
        if noite >= 2 and estado.get("encontrou_tiago"):
            anotacoes.append("* Brigada de buscas custeada — menor Tiago localizado com vida.")
        if noite >= 3:
            anotacoes.append("* Pertences de Sebastião recolhidos na trilha dos madeireiros.")

        if anotacoes:
            linhas += ["ANOTAÇÕES DO TURNO:"] + anotacoes
        return linhas

    # Faixa vertical útil da aba: do fim das abas até o botão "Fechar Terminal".
    TOPO_CONTEUDO, BASE_CONTEUDO = 212, 606

    def _draw_planilha(self, tela):
        linhas = self.linhas_planilha()
        # A planilha cresce com o que o jogador fez: o espaçamento se aperta
        # para que a última anotação nunca passe por baixo do botão de fechar.
        espaco = min(26, (self.BASE_CONTEUDO - self.TOPO_CONTEUDO) // max(1, len(linhas)))
        y = self.TOPO_CONTEUDO
        for linha in linhas:
            destaque = linha.startswith("*") or "[" in linha or linha.startswith("ANOTAÇÕES")
            cor = (255, 220, 100) if destaque else CRT_GREEN
            render = self._fonte_corpo().render(linha, True, cor)
            tela.blit(render, (170, y))
            y += espaco

    def _draw_gerador(self, tela):
        """Painel do gerador: lê o tanque de verdade, não um número fixo.

        É aqui que o jogador descobre, antes do primeiro apagão, que o tanque
        está abaixo do mínimo de arranque e que o galão reserva fica no armário
        da sala esquerda.
        """
        y = 220
        for linha in self.linhas_gerador():
            render = self._fonte_corpo().render(linha, True, CRT_GREEN)
            tela.blit(render, (170, y))
            y += 28

    def linhas_gerador(self):
        """Texto da aba 'Status Gerador', montado a partir do estado do jogo."""
        estado = self.game_state or {}
        tanque = estado.get("gerador_tanque", GERADOR_TANQUE_INICIAL)
        ligado = estado.get("gerador_ligado", False)
        galoes = estado.get("diesel_galoes", 0)

        if tanque < GERADOR_MINIMO_ARRANQUE:
            diagnostico = f"ALERTA: abaixo do mínimo de arranque, {GERADOR_MINIMO_ARRANQUE}%"
        else:
            diagnostico = f"reserva para aprox. {max(1, round(tanque / 9))} horas"

        if estado.get("galao_retirado"):
            reserva = f"retirado do armário — {galoes} em mãos" if galoes else "retirado do armário"
        else:
            reserva = "1 galão lacrado no armário da sala esquerda"

        return [
            "MONITORAMENTO DO GERADOR DIESEL — SALA DIREITA:",
            "",
            "• Tensão da Rede Interna: 110V oscilando (Alerta: flutuação severa).",
            f"• Nível do Tanque Principal: {tanque}% ({diagnostico}).",
            f"• Motor: {'em marcha' if ligado else 'parado — partida manual'}.",
            f"• Galão Reserva: {reserva}.",
            "• Último Blecaute Registrado: Falha nos cabos externos da portaria.",
            "",
            "Aviso do Fabricante: mantenha sempre 1 galão reserva no armário.",
            "Se as luzes apagarem, dirija-se à Sala Direita para rearme manual.",
        ]
