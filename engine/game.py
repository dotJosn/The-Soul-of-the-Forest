"""
engine/game.py — Classe principal: janela, loop, recursos compartilhados e estados.
"""

import datetime
import os
import pygame

# Tela cheia (SCALED) amplia por vizinho mais próximo: filtro linear borraria o pixel art.
os.environ.setdefault("SDL_HINT_RENDER_SCALE_QUALITY", "0")
os.environ.setdefault("SDL_RENDER_SCALE_QUALITY", "0")

import config
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE, FONT_PATH, SAVE_DIR, STARTING_MONEY,
    FONT_SIZE_DIALOG, FONT_SIZE_NAME, FONT_SIZE_HUD, FONT_SIZE_TITLE, FONT_SIZE_SUBTITLE,
    WHITE, AMBER,
)
from engine.assets import AssetManager
from engine.audio import AudioManager


class Game:
    """Dono da janela, do relógio e dos recursos globais."""

    def __init__(self):
        pygame.init()
        try:
            pygame.mixer.init()
        except pygame.error:
            print("[audio] mixer indisponível — o jogo roda sem som.")

        # A janela já nasce SCALED: trocar de uma janela comum para
        # FULLSCREEN|SCALED no meio do jogo exige outro renderer e, no Windows,
        # o SDL recusa ("failed to create renderer"). Com SCALED desde o
        # início, o F11 só alterna tela cheia, mantendo o pixel art 1280x720.
        try:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SCALED)
        except pygame.error:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.tela_cheia = False

        self.assets = AssetManager()
        self.audio = AudioManager()
        self.fontes = self._carregar_fontes()
        self._aplicar_cursor()

        self.game_state = {
            "dinheiro": STARTING_MONEY,
            "noite_atual": 1,
            "pagou_ricardo": False,
            "chamou_autoridades_eduardo": False,
            "salvou_antonio": False,
            "encontrou_tiago": False,
            "viu_silhueta_noite1": False,
            "carolina_confia": False,
            "passou_numero_madeireira": False,
            "pegou_fusivel": False,
            "caminhao_apreendido": False,
            "alma": 0,
        }

    def _carregar_fontes(self):
        """Usa a fonte do projeto se ela existir; senão, a fonte padrão do Pygame."""
        def fonte(tamanho):
            if os.path.exists(FONT_PATH):
                return pygame.font.Font(FONT_PATH, tamanho)
            return pygame.font.Font(None, int(tamanho * 1.15))

        return {
            "dialogo": fonte(FONT_SIZE_DIALOG),
            "nome": fonte(FONT_SIZE_NAME),
            "hud": fonte(FONT_SIZE_HUD),
            "titulo": fonte(FONT_SIZE_TITLE),
            "subtitulo": fonte(FONT_SIZE_SUBTITLE),
            "mono": pygame.font.SysFont("monospace", 18),   # Terminal CRT: colunas alinhadas
            "debug": pygame.font.SysFont("monospace", 15),
        }

    def _aplicar_cursor(self):
        """Troca a seta do sistema pelo ponteiro de madeira em brasa, se existir."""
        imagem = self.assets.ui("cursor")
        if imagem is None:
            return
        try:
            # Hotspot na ponta da seta (canto superior esquerdo do desenho)
            pygame.mouse.set_cursor(pygame.cursors.Cursor((3, 0), imagem))
        except pygame.error:
            pass   # Drivers sem cursor colorido (ex.: dummy) seguem com a seta padrão

    def run(self, cena_inicial):
        """Loop principal: eventos → update → draw, a 30 FPS."""
        cena = cena_inicial
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            eventos = pygame.event.get()

            for evento in eventos:
                if evento.type == pygame.QUIT:
                    self.running = False
                elif evento.type == pygame.KEYDOWN:
                    self._teclas_globais(evento)

            cena.handle_events(eventos)
            cena.update(dt)
            cena.draw(self.screen)

            if config.DEBUG_ASSETS:
                self._painel_debug(cena)

            pygame.display.flip()

            if cena.next_scene is not None:
                proxima, cena.next_scene = cena.next_scene, None
                cena = proxima

        pygame.quit()

    def _teclas_globais(self, evento):
        """Atalhos globais de desenvolvimento e navegação."""
        if evento.key == pygame.K_F3:
            config.DEBUG_ASSETS = not config.DEBUG_ASSETS
        elif evento.key == pygame.K_F5:
            self.assets.recarregar()
            print("[assets] imagens recarregadas do disco.")
        elif evento.key == pygame.K_F11:
            self.alternar_tela_cheia()
        elif evento.key == pygame.K_F12:
            self.capturar_tela()

    def alternar_tela_cheia(self):
        """F11. Se o vídeo não aceitar a troca, o jogo segue no modo atual."""
        try:
            pygame.display.toggle_fullscreen()
        except pygame.error:
            modo = pygame.SCALED | (0 if self.tela_cheia else pygame.FULLSCREEN)
            try:
                self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), modo)
            except pygame.error as erro:
                print(f"[video] não foi possível alternar a tela cheia: {erro}")
                return
        self.tela_cheia = not self.tela_cheia
        self.screen = pygame.display.get_surface()

    def capturar_tela(self):
        """Salva uma captura de tela em capturas/."""
        pasta = os.path.join(SAVE_DIR, "capturas")
        os.makedirs(pasta, exist_ok=True)
        nome = datetime.datetime.now().strftime("captura_%Y%m%d_%H%M%S.png")
        pygame.image.save(self.screen, os.path.join(pasta, nome))
        print(f"[captura] salva em {os.path.join('capturas', nome)}")

    def _painel_debug(self, cena):
        linhas = [f"cena: {type(cena).__name__}", f"fps: {self.clock.get_fps():.0f}"]
        fundos = getattr(cena, "fundos", None)
        if fundos is not None:
            linhas.append(f"fundo: {fundos.asset_id}")
        personagens = getattr(cena, "personagens", None)
        if personagens is not None and personagens.personagens:
            linhas.append("sprites: " + ", ".join(personagens.personagens))
        if self.assets.ausentes:
            linhas.append(f"placeholders: {len(self.assets.ausentes)}")
        linhas.append(f"dinheiro: R$ {self.game_state.get('dinheiro', 0)}")
        linhas.append(f"noite: {self.game_state.get('noite_atual', 1)}")

        fundo = pygame.Surface((330, 18 * len(linhas) + 12), pygame.SRCALPHA)
        fundo.fill((0, 0, 0, 180))
        self.screen.blit(fundo, (8, 8))
        for i, linha in enumerate(linhas):
            cor = AMBER if "placeholder" in linha else WHITE
            self.screen.blit(self.fontes["debug"].render(linha, True, cor), (16, 14 + i * 18))
