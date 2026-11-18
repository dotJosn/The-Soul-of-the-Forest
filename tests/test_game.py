"""
tests/test_game.py — Suite de testes automatizados do jogo The Soul of the Forest.
"""

import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import unittest
from engine.game import Game
from engine.assets import AssetManager
from engine.save_system import SaveSystem
from engine.choices import ChoiceMenu
from engine.script_player import ScriptPlayer
from engine.background import BackgroundLayer
from engine.sprites import SpriteLayer
from engine.effects import EffectsLayer
from engine.dialogue import DialogueBox
from engine.hud import HUD
from engine.audio import AudioManager
import json
from config import DATA_DIR


class TestTheSoulOfTheForest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.game = Game()
        # Os testes de save gravam e apagam de verdade: sem desviar o caminho,
        # rodar a suíte destruiria a partida salva de quem está jogando.
        import config
        cls._save_real = config.SAVE_FILE
        cls._temp = tempfile.mkdtemp(prefix="tsotf_save_")
        config.SAVE_FILE = os.path.join(cls._temp, "savegame.json")

    @classmethod
    def tearDownClass(cls):
        import config
        config.SAVE_FILE = cls._save_real
        shutil.rmtree(cls._temp, ignore_errors=True)

    def test_01_assets_e_sprites_obrigatorios(self):
        """Verifica se todos os 7 fundos e 13 sprites obrigatórios existem."""
        assets = self.game.assets
        fundos = ["sala_centro", "sala_direita", "sala_esquerda", "sala_centro_escura",
                  "tela_computador", "tela_telefone", "menu_titulo"]
        for f in fundos:
            self.assertTrue(assets.existe("backgrounds", f), f"Fundo {f} não encontrado")
            surf = assets.fundo(f)
            self.assertEqual(surf.get_size(), (1280, 720))

        sprites = [
            "jefferson_sorrindo", "jefferson_serio", "jefferson_preocupado",
            "sebastiao_carrancudo", "sebastiao_surpreso", "sebastiao_irritado",
            "carolina_assustada", "carolina_timida", "carolina_aliviada",
            "curupira_serio", "eduardo_debochado", "eduardo_nervoso", "tiago_assustado"
        ]
        for s in sprites:
            self.assertTrue(assets.existe("sprites", s), f"Sprite {s} não encontrado")
            surf = assets.sprite(s)
            self.assertIsNotNone(surf)

    def test_02_save_system(self):
        """Testa salvar, verificar existência e carregar jogo."""
        state = {"dinheiro": 350, "noite_atual": 2, "salvou_antonio": True}
        ok = SaveSystem.salvar(state, "script_noite2.json", "cena3_carolina", 0)
        self.assertTrue(ok)
        self.assertTrue(SaveSystem.existe())

        carregado = SaveSystem.carregar()
        self.assertIsNotNone(carregado)
        self.assertEqual(carregado["game_state"]["dinheiro"], 350)
        self.assertEqual(carregado["arquivo_roteiro"], "script_noite2.json")
        self.assertEqual(carregado["bloco"], "cena3_carolina")

        SaveSystem.apagar()
        self.assertFalse(SaveSystem.existe())

    def test_03_verificacao_de_saldo(self):
        """Verifica bloqueio de opções quando o saldo é insuficiente."""
        menu = ChoiceMenu(self.game.fontes["dialogo"])
        state = {"dinheiro": 40}

        opcoes = [
            {"text": "Opção cara", "modify_money": -100, "jump": "bloco_a"},
            {"text": "Opção viável", "modify_money": -30, "jump": "bloco_b"},
            {"text": "Opção gratuita", "jump": "bloco_c"}
        ]
        menu.definir(opcoes, escurecer=True, game_state=state)

        self.assertFalse(menu._pode_escolher(opcoes[0]))
        self.assertTrue(menu._pode_escolher(opcoes[1]))
        self.assertTrue(menu._pode_escolher(opcoes[2]))

    def test_04_execucao_roteiros_completos(self):
        """Simula a execução dos nós em todos os arquivos de roteiro para garantir integridade."""
        roteiros = ["script_demo.json", "script_noite1.json", "script_noite2.json", "script_noite3.json"]

        for arq in roteiros:
            caminho = os.path.join(DATA_DIR, arq)
            with open(caminho, "r", encoding="utf-8") as f:
                dados = json.load(f)

            fundos = BackgroundLayer(self.game.assets)
            personagens = SpriteLayer(self.game.assets)
            efeitos = EffectsLayer(self.game.assets)
            dialogo = DialogueBox(self.game.fontes["dialogo"], self.game.fontes["nome"], self.game.assets)
            escolhas = ChoiceMenu(self.game.fontes["dialogo"])
            hud = HUD(self.game.fontes["hud"], self.game.game_state)
            audio = AudioManager()

            player = ScriptPlayer(
                roteiro=dados,
                fundos=fundos,
                personagens=personagens,
                efeitos=efeitos,
                dialogo=dialogo,
                escolhas=escolhas,
                hud=hud,
                game_state=self.game.game_state,
                audio=audio,
                nome_arquivo_roteiro=arq
            )

            # Inicia na cena1
            self.assertIn("cena1", dados, f"Roteiro {arq} não possui nó inicial 'cena1'")
            player.ir_para("cena1")
            player.update(0.1)
            self.assertFalse(player.terminou)

    def test_05_busto_cabe_acima_da_caixa_de_dialogo(self):
        """O busto não pode cobrir a tela inteira nem passar por baixo da caixa."""
        from config import SCREEN_HEIGHT, DIALOG_BOX_HEIGHT, DIALOG_BOX_MARGIN, SPRITE_GROUND_Y
        from engine.sprites import PersonagemEmCena

        topo_da_caixa = SCREEN_HEIGHT - DIALOG_BOX_HEIGHT - DIALOG_BOX_MARGIN
        for asset_id in ("jefferson_serio", "curupira_serio", "tiago_assustado"):
            surf = self.game.assets.sprite(asset_id)
            self.assertLess(surf.get_height(), SCREEN_HEIGHT,
                            f"{asset_id} ocupa a tela inteira — o cenário some atrás dele")
            rect = PersonagemEmCena(surf, "center", 255).rect()
            # O canvas tem folga transparente no topo: o que não pode sair da
            # tela é o desenho em si, não a moldura vazia em volta dele.
            desenho = surf.get_bounding_rect()
            self.assertGreaterEqual(rect.top + desenho.top, 0,
                                    f"{asset_id} fica cortado no topo")
            # A base encosta logo abaixo do topo da caixa, não no pé da tela.
            self.assertLess(rect.bottom, SCREEN_HEIGHT, f"{asset_id} atravessa a caixa de diálogo")
            self.assertGreater(rect.bottom, topo_da_caixa - 1)
        self.assertLess(SPRITE_GROUND_Y, 1.0)

    def test_06_sons_dos_roteiros_existem(self):
        """Todo som citado nos roteiros precisa ter arquivo tocável (.ogg ou .wav)."""
        from config import MUSIC_DIR, SFX_DIR

        audio = AudioManager()
        for arq in ("script_demo.json", "script_noite1.json",
                    "script_noite2.json", "script_noite3.json"):
            with open(os.path.join(DATA_DIR, arq), encoding="utf-8") as f:
                roteiro = json.load(f)
            for bloco, nos in roteiro.items():
                if not isinstance(nos, list):
                    continue
                for no in nos:
                    if not isinstance(no, dict) or no.get("type") not in ("music", "sfx"):
                        continue
                    pasta = MUSIC_DIR if no["type"] == "music" else SFX_DIR
                    self.assertIsNotNone(
                        audio._resolver(pasta, no["file"]),
                        f"{arq}:{bloco} pede {no['file']}, que não existe "
                        f"(rode tools/gerar_audio.py)")

    def test_07_save_guarda_e_devolve_a_posicao_exata(self):
        """O save precisa levar índice, cenário e HUD — senão retoma em tela preta."""
        state = {"dinheiro": 120, "noite_atual": 3}
        SaveSystem.salvar(state, "script_noite3.json", "cena2_curupira", 4,
                          fundo="sala_centro_escura", hud_visivel=True)
        dados = SaveSystem.carregar()
        self.assertEqual(dados["indice"], 4)
        self.assertEqual(dados["fundo"], "sala_centro_escura")
        self.assertTrue(dados["hud_visivel"])
        SaveSystem.apagar()

    def test_08_selecao_de_noite_alcanca_o_julgamento(self):
        """Entrar pela Noite 3 no menu precisa dar acesso aos ramos do julgamento."""
        from scenes.main_menu import MainMenu

        menu = MainMenu(self.game)
        estado_original = self.game.game_state
        try:
            menu._resetar_estado(3)
            estado = self.game.game_state
            # Com tudo em False a 'alma' nunca passa de 0 e só sobra o pior final.
            alma = (2 * estado["encontrou_tiago"] + 2 * estado["salvou_antonio"]
                    + estado["carolina_confia"] + estado["caminhao_apreendido"]
                    - estado["passou_numero_madeireira"])
            # O mínimo vem do próprio roteiro, para o teste acompanhar o ajuste de equilíbrio
            import json, config
            with open(os.path.join(config.DATA_DIR, "script_noite3.json"), encoding="utf-8") as f:
                minimo = next(n["min"] for n in json.load(f)["ramo_tiago_positivo"]
                              if n.get("type") == "check_var")
            self.assertGreaterEqual(alma, minimo, "Noite 3 pelo menu nunca chegaria ao final bom")
        finally:
            self.game.game_state = estado_original

    def test_09_busto_ao_fundo_encolhe_sem_mostrar_o_corte(self):
        """Longe o busto é menor e sobe, mas o recorte do peito continua escondido."""
        from config import SCREEN_HEIGHT, DIALOG_BOX_HEIGHT, DIALOG_BOX_MARGIN, SPRITE_DEPTHS
        from engine.sprites import SpriteLayer

        topo_da_caixa = SCREEN_HEIGHT - DIALOG_BOX_HEIGHT - DIALOG_BOX_MARGIN
        camada = SpriteLayer(self.game.assets)
        alturas = {}
        for profundidade in ("far", "mid", "near"):
            camada.mostrar("curupira", "serio", "center",
                           instantaneo=True, profundidade=profundidade)
            em_cena = camada.personagens["curupira"]
            self.assertAlmostEqual(em_cena.profundidade, SPRITE_DEPTHS[profundidade])
            rect = em_cena.rect()
            alturas[profundidade] = rect.height
            self.assertGreater(rect.bottom, topo_da_caixa,
                               f"em '{profundidade}' o corte do peito aparece acima da caixa")
            self.assertGreaterEqual(rect.top, -40, f"'{profundidade}' sai pelo topo da tela")
        self.assertLess(alturas["far"], alturas["mid"])
        self.assertLess(alturas["mid"], alturas["near"])

    def test_10_curupira_entra_direto_em_cena(self):
        """Na Noite 3 o Curupira aparece direto no enquadramento normal de conversa."""
        from config import SPRITE_DEPTH_PADRAO
        from engine.sprites import SpriteLayer

        caminho = os.path.join(DATA_DIR, "script_noite3.json")
        with open(caminho, encoding="utf-8") as f:
            bloco = json.load(f)["cena3_batida_porta"]

        entradas = [no for no in bloco
                    if no.get("type") == "show_sprite" and no["character"] == "curupira"]
        self.assertEqual(len(entradas), 1)
        self.assertIsNone(entradas[0].get("depth"))

        camada = SpriteLayer(self.game.assets)
        camada.mostrar("curupira", "serio", "center", instantaneo=True,
                       profundidade=entradas[0].get("depth"))
        self.assertAlmostEqual(camada.personagens["curupira"].profundidade,
                               SPRITE_DEPTH_PADRAO, places=2)

    def test_11_ignorar_chamada_tem_caminho_proprio(self):
        """Quem clica em Ignorar não pode cair na mesma conversa de quem atendeu."""
        for arq in ("script_demo.json", "script_noite1.json",
                    "script_noite2.json", "script_noite3.json"):
            with open(os.path.join(DATA_DIR, arq), encoding="utf-8") as f:
                dados = json.load(f)
            blocos = {b for b, nos in dados.items() if isinstance(nos, list)}
            chamadas = [no for nos in dados.values() if isinstance(nos, list)
                        for no in nos
                        if isinstance(no, dict) and no.get("type") == "phone_incoming"]
            self.assertTrue(chamadas, f"{arq} não tem nenhuma chamada recebida")
            for no in chamadas:
                quem = no.get("caller", "?")
                atender, ignorar = no.get("on_atender"), no.get("on_ignorar")
                self.assertIn(atender, blocos, f"{arq}: atender {quem} vai pro vazio")
                self.assertIn(ignorar, blocos, f"{arq}: ignorar {quem} vai pro vazio")
                self.assertNotEqual(
                    atender, ignorar,
                    f"{arq}: ignorar a chamada de {quem} leva ao mesmo bloco de atender — "
                    "o botão Ignorar não faz nada")

    def test_12_nenhum_salto_cai_no_vazio(self):
        """Todo destino citado nos roteiros precisa existir como bloco."""
        campos = ("jump", "target", "if_true", "if_false", "on_close",
                  "on_atender", "on_ignorar", "destination")
        for arq in ("script_demo.json", "script_noite1.json",
                    "script_noite2.json", "script_noite3.json"):
            with open(os.path.join(DATA_DIR, arq), encoding="utf-8") as f:
                dados = json.load(f)
            blocos = {b for b, nos in dados.items() if isinstance(nos, list)}

            def conferir(no, onde):
                for campo in campos:
                    alvo = no.get(campo)
                    if isinstance(alvo, str):
                        self.assertIn(alvo, blocos,
                                      f"{arq}/{onde}: '{campo}' aponta para '{alvo}', "
                                      "que não existe")
                for item in (no.get("options") or []) + (no.get("contacts") or []):
                    conferir(item, onde)

            for bloco, nos in dados.items():
                if not isinstance(nos, list):
                    continue
                for no in nos:
                    if isinstance(no, dict):
                        conferir(no, bloco)

    def test_13_nenhum_roteiro_tem_beco_sem_saida(self):
        """Todo bloco é alcançável, passa o controle adiante e chega ao fim da noite."""
        campos = ("jump", "target", "if_true", "if_false", "on_close",
                  "on_atender", "on_ignorar", "destination")
        # Nós que passam o controle adiante. Sem um deles no fim do bloco o
        # roteiro simplesmente acaba, e a noite encerra no meio da cena.
        transferem = {"jump", "end", "check_flag", "check_var", "choice",
                      "navigation", "phone_incoming", "phone_contacts", "computer"}

        def destinos(no):
            saida = {no[c] for c in campos if isinstance(no.get(c), str)}
            for item in (no.get("options") or []) + (no.get("contacts") or []):
                saida |= destinos(item)
            return saida

        for arq in ("script_demo.json", "script_noite1.json",
                    "script_noite2.json", "script_noite3.json"):
            with open(os.path.join(DATA_DIR, arq), encoding="utf-8") as f:
                dados = json.load(f)
            blocos = {b: nos for b, nos in dados.items() if isinstance(nos, list)}

            saidas, encerra, citados = {}, set(), set()
            for bloco, nos in blocos.items():
                fora = set()
                for no in nos:
                    if not isinstance(no, dict):
                        continue
                    fora |= destinos(no)
                    if no.get("type") == "end":
                        encerra.add(bloco)
                saidas[bloco] = fora
                citados |= fora
                ultimo = nos[-1] if nos else {}
                self.assertIn(ultimo.get("type"), transferem,
                              f"{arq}/{bloco} termina em '{ultimo.get('type')}' — "
                              "a noite acaba no meio da cena")

            orfaos = set(blocos) - citados - {"cena1"}
            self.assertEqual(orfaos, set(), f"{arq}: blocos que ninguém alcança")

            # Quem chega ao 'end', direta ou indiretamente.
            chegam, mudou = set(encerra), True
            while mudou:
                mudou = False
                for bloco, fora in saidas.items():
                    if bloco not in chegam and (fora & chegam):
                        chegam.add(bloco)
                        mudou = True
            self.assertEqual(set(blocos) - chegam, set(),
                             f"{arq}: blocos de onde não se alcança o fim da noite")

    def test_14_opcao_exige_item_e_nao_so_dinheiro(self):
        """Opção pode pedir um item no bolso, ou algo que ainda não foi feito."""
        estado = {"dinheiro": 100, "diesel_galoes": 0, "galao_retirado": False}
        menu = ChoiceMenu(self.game.fontes["dialogo"], estado)

        abastecer = {"text": "Abastecer", "requires_var": "diesel_galoes",
                     "requires_min": 1, "bloqueio": "Você não está com o galão"}
        pegar = {"text": "Pegar o galão", "requires_flag_off": "galao_retirado"}

        self.assertFalse(menu._pode_escolher(abastecer))
        self.assertEqual(menu._bloqueio(abastecer), "Você não está com o galão")
        self.assertTrue(menu._pode_escolher(pegar))

        estado["diesel_galoes"] = 1
        estado["galao_retirado"] = True
        self.assertTrue(menu._pode_escolher(abastecer))
        self.assertFalse(menu._pode_escolher(pegar), "dá para pegar o mesmo galão duas vezes")

    def _jogar_apagao(self, acoes, estado=None):
        """Roda o apagão da Noite 1 escolhendo as opções pelos números de 'acoes'."""
        from config import GERADOR_TANQUE_INICIAL

        estado = estado if estado is not None else {
            "noite_atual": 1, "dinheiro": 250, "gerador_tanque": GERADOR_TANQUE_INICIAL,
            "gerador_ligado": False, "galao_retirado": False,
            "conheceu_gerador": False, "diesel_galoes": 0,
        }
        with open(os.path.join(DATA_DIR, "script_noite1.json"), encoding="utf-8") as f:
            roteiro = json.load(f)

        escolhas = ChoiceMenu(self.game.fontes["dialogo"], estado)
        player = ScriptPlayer(
            roteiro=roteiro, fundos=BackgroundLayer(self.game.assets),
            personagens=SpriteLayer(self.game.assets), efeitos=EffectsLayer(self.game.assets),
            dialogo=DialogueBox(self.game.fontes["dialogo"], self.game.fontes["nome"],
                                self.game.assets),
            escolhas=escolhas, hud=HUD(self.game.fontes["hud"], estado),
            game_state=estado, audio=AudioManager(), nome_arquivo_roteiro="script_noite1.json")
        player.ir_para("cena3_blackout")

        espaco = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
        fila = list(acoes)
        for _ in range(400):
            player.update(0.5)
            if player.terminou or player.bloco == "cena4_eduardo":
                break
            if player.esperando == "dialogo":
                player.update(20.0)          # dispensa o typewriter
                player.handle_event(espaco)
            elif player.esperando == "escolha":
                if not fila:
                    break
                tecla = pygame.K_1 + fila.pop(0) - 1
                player.handle_event(pygame.event.Event(pygame.KEYDOWN, key=tecla))
        return estado, player

    def test_15_gerador_so_liga_depois_de_abastecer(self):
        """Sem buscar o galão no armário, o gerador não pega e a luz não volta."""
        from config import (GERADOR_TANQUE_INICIAL, GERADOR_LITROS_POR_GALAO,
                            GERADOR_MINIMO_ARRANQUE)

        # 1) Direita, olha a janela, tenta abastecer sem galão, puxa o arranque duas vezes.
        estado, player = self._jogar_apagao([1, 1, 1, 2, 2])
        self.assertFalse(estado["gerador_ligado"], "o gerador pegou com o tanque seco")
        self.assertEqual(estado["gerador_tanque"], GERADOR_TANQUE_INICIAL)
        self.assertLess(GERADOR_TANQUE_INICIAL, GERADOR_MINIMO_ARRANQUE)
        self.assertNotEqual(player.bloco, "cena4_eduardo", "a noite seguiu sem a luz voltar")

        # 2) Caminho completo: armário, galão (duas vezes — a segunda é travada),
        #    fusível, volta, gerador, abastece, arranque.
        estado, player = self._jogar_apagao([1, 2, 3, 2, 1, 1, 2, 3, 1, 1, 2])
        self.assertEqual(estado["diesel_galoes"], 0, "o galão não foi consumido no tanque")
        self.assertEqual(estado["gerador_tanque"],
                         GERADOR_TANQUE_INICIAL + GERADOR_LITROS_POR_GALAO)
        self.assertTrue(estado["gerador_ligado"], "o gerador não pegou mesmo abastecido")
        self.assertTrue(estado["pegou_fusivel"])
        self.assertEqual(player.bloco, "cena4_eduardo", "a história não seguiu depois da luz")

    def test_16_terminal_avisa_do_tanque_antes_do_apagao(self):
        """A aba do gerador mostra o tanque real e onde está o galão reserva."""
        from engine.computer import ComputerSystem
        from config import GERADOR_TANQUE_INICIAL, GERADOR_MINIMO_ARRANQUE

        pc = ComputerSystem(self.game.fontes, self.game.assets)
        pc.game_state = {"gerador_tanque": GERADOR_TANQUE_INICIAL}
        texto = "\n".join(pc.linhas_gerador())
        self.assertIn(f"{GERADOR_TANQUE_INICIAL}%", texto)
        self.assertIn(str(GERADOR_MINIMO_ARRANQUE), texto, "não avisa qual é o mínimo")
        self.assertIn("armário", texto, "não diz onde está o galão reserva")

        pc.game_state = {"gerador_tanque": 60, "gerador_ligado": True, "galao_retirado": True}
        texto = "\n".join(pc.linhas_gerador())
        self.assertIn("60%", texto)
        self.assertIn("em marcha", texto)


class TestPlanilhaDoTerminal(unittest.TestCase):
    """A planilha do terminal precisa bater com a história de cada noite."""

    @classmethod
    def setUpClass(cls):
        from engine.computer import ComputerSystem
        cls.game = Game()
        cls.pc = ComputerSystem(cls.game.fontes, cls.game.assets)
        with open(os.path.join(DATA_DIR, "contacts.json"), encoding="utf-8") as f:
            cls.contatos = json.load(f)["contatos"]

    def _planilha(self, noite, **estado):
        estado.setdefault("dinheiro", 250)
        self.pc.abrir("planilha", None, noite=noite, game_state=estado)
        return self.pc.linhas_planilha()

    def test_telefones_batem_com_a_agenda(self):
        """Todo número da planilha tem de existir em contacts.json."""
        import re
        texto = "\n".join(self._planilha(1))
        numeros = set(re.findall(r"\(\d{2}\) \d{4,5}-\d{4}", texto))
        conhecidos = {c["number"] for c in self.contatos}
        self.assertTrue(numeros, "a planilha não lista nenhum telefone")
        self.assertEqual(numeros - conhecidos, set(),
                         "a planilha inventa números que não estão na agenda")

    def test_noite1_nao_antecipa_a_historia(self):
        """O terminal abre no tutorial, antes de Sebastião ligar e de Ricardo cobrar."""
        texto = "\n".join(self._planilha(1))
        for vazamento in ("SEBASTIÃO PEDIU", "DESAPARECIDO", "SEM CONTATO",
                          "APREENDIDA", "SUSPENSO", "TAXA", "ANOTAÇÕES"):
            self.assertNotIn(vazamento, texto,
                             f"a planilha da Noite 1 entrega '{vazamento}' antes da hora")
        # O número da Vale Verde precisa estar lá: é o que Sebastião vai pedir.
        self.assertIn("(44) 99812-4011", texto)

    def test_situacao_acompanha_a_noite_e_as_escolhas(self):
        """Sebastião some, a madeireira cai e a taxa do Ricardo reflete a decisão."""
        n2 = "\n".join(self._planilha(2, caminhao_apreendido=True, pagou_ricardo=True))
        self.assertIn("SEM CONTATO", n2)
        self.assertIn("CARGA APREENDIDA", n2)
        self.assertIn("TAXA EM DIA", n2)

        n2b = "\n".join(self._planilha(2, caminhao_apreendido=False, pagou_ricardo=False))
        self.assertIn("EM FISCALIZAÇÃO", n2b)
        self.assertIn("TAXA EM ABERTO", n2b)

        n3 = "\n".join(self._planilha(3))
        self.assertIn("DESAPARECIDO", n3)
        self.assertIn("CONTRATO SUSPENSO", n3)

    def test_anotacoes_so_registram_o_que_aconteceu(self):
        """Cada anotação depende da flag correspondente."""
        limpa = "\n".join(self._planilha(3))
        self.assertNotIn("Guincho", limpa)
        self.assertNotIn("Tiago", limpa)

        cheia = "\n".join(self._planilha(3, salvou_antonio=True, encontrou_tiago=True,
                                          passou_numero_madeireira=True))
        self.assertIn("Guincho", cheia)
        self.assertIn("Tiago", cheia)
        self.assertIn("Repassado a Sebastião", cheia)

    def test_planilha_cabe_no_painel(self):
        """Nem a partida mais cheia pode transbordar a área do terminal."""
        fonte = self.pc._fonte_corpo()
        pior = self._planilha(3, salvou_antonio=True, encontrou_tiago=True,
                              passou_numero_madeireira=True, caminhao_apreendido=True,
                              chamou_autoridades_eduardo=True)
        espaco = min(26, (self.pc.BASE_CONTEUDO - self.pc.TOPO_CONTEUDO) // max(1, len(pior)))
        self.assertGreaterEqual(espaco, fonte.get_height() - 2, "as linhas se sobrepõem")
        fim = self.pc.TOPO_CONTEUDO + (len(pior) - 1) * espaco + fonte.get_height()
        self.assertLessEqual(fim, 620, "a planilha passa por baixo do botão Fechar")
        for linha in pior:
            self.assertLessEqual(fonte.size(linha)[0], 970,
                                 f"linha estoura a largura do painel: {linha!r}")


if __name__ == "__main__":
    unittest.main()
