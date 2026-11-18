"""
engine/script_player.py — Interpretador do roteiro em JSON.

Lê os nós do roteiro e coordena os subsistemas visuais e de lógica: fundos,
sprites, diálogos, escolhas, HUD, efeitos, telefone, computador e salvamento.
"""

import os

from engine.save_system import SaveSystem


class ScriptPlayer:
    """Executa um roteiro JSON sobre as camadas visuais e interativas de uma cena."""

    INSTANTANEOS = {
        "background", "music", "stop_music", "sfx", "show_sprite", "hide_sprite",
        "hide_all_sprites", "set_flag", "modify_money", "enable_hud", "disable_hud",
        "screen_effect", "jump", "check_flag", "modify_var", "check_var", "save_game", "end",
    }

    def __init__(self, roteiro, fundos, personagens, efeitos, dialogo, escolhas, hud,
                 game_state, audio, telefone=None, computador=None, nome_arquivo_roteiro=""):
        self.roteiro = roteiro
        self.fundos = fundos
        self.personagens = personagens
        self.efeitos = efeitos
        self.dialogo = dialogo
        self.escolhas = escolhas
        self.hud = hud
        self.game_state = game_state
        self.audio = audio
        self.telefone = telefone
        self.computador = computador
        self.nome_arquivo_roteiro = nome_arquivo_roteiro

        self.bloco = None
        self.indice = 0
        self.esperando = None     # None | "dialogo" | "escolha" | "tempo" | "telefone" | "computador"
        self.timer = 0.0
        self.terminou = False
        self.opcoes_atuais = []

    def ir_para(self, nome_bloco):
        """Começa a executar um bloco do roteiro."""
        if nome_bloco not in self.roteiro:
            raise KeyError(f"Bloco '{nome_bloco}' não existe no roteiro.")
        self.bloco = nome_bloco
        self.indice = 0
        self.esperando = None

    def handle_event(self, evento):
        """Repassa o evento para o sistema ativo."""
        if self.esperando == "telefone" and self.telefone:
            self.telefone.handle_event(evento)
            return

        if self.esperando == "computador" and self.computador:
            self.computador.handle_event(evento)
            return

        if self.esperando == "dialogo":
            if self.dialogo.handle_event(evento):
                self.esperando = None
        elif self.esperando == "escolha":
            escolhido = self.escolhas.handle_event(evento)
            if escolhido is not None:
                self._resolver_escolha(self.opcoes_atuais[escolhido])

    def update(self, dt):
        """Avança timers e processa nós do roteiro sequencialmente."""
        if self.esperando == "tempo":
            self.timer -= dt
            if self.timer <= 0:
                self.esperando = None
        elif self.esperando == "dialogo":
            self.dialogo.update(dt)
        elif self.esperando == "telefone" and self.telefone:
            self.telefone.update(dt)
        elif self.esperando == "computador" and self.computador:
            self.computador.update(dt)

        passos = 0
        while self.esperando is None and not self.terminou and passos < 500:
            passos += 1
            no = self._proximo_no()
            if no is None:
                self.terminou = True
                break
            self._executar(no)

    def _proximo_no(self):
        if self.bloco is None:
            return None
        nos = self.roteiro[self.bloco]
        if self.indice >= len(nos):
            return None
        no = nos[self.indice]
        self.indice += 1
        return no

    def _executar(self, no):
        tipo = no.get("type")

        # ---------------- Imagem e Som
        if tipo == "background":
            self.efeitos.encerrar_corte()
            self.fundos.trocar(self._id_imagem(no.get("image")), no.get("transition", "fade"))
        elif tipo == "show_sprite":
            # Personagem entrando nunca fica atrás do close da janela
            self.efeitos.encerrar_corte()
            self.personagens.mostrar(no["character"], no.get("expression", "serio"),
                                     no.get("position", "center"),
                                     profundidade=no.get("depth"))
        elif tipo == "hide_sprite":
            self.personagens.esconder(no["character"])
        elif tipo == "hide_all_sprites":
            self.personagens.limpar(instantaneo=False)
        elif tipo == "screen_effect":
            self.efeitos.aplicar(no["effect"], no.get("enabled", True))
        elif tipo == "music":
            self.audio.play_music(no["file"], volume=no.get("volume", 0.5))
        elif tipo == "stop_music":
            self.audio.stop_music(no.get("fadeout", 1000))
        elif tipo == "sfx":
            self.audio.play_sfx(no["file"])

        # ---------------- Texto
        elif tipo == "dialogue":
            self._falar(no.get("speaker"), no["text"], "dialogue")
        elif tipo == "narration":
            self._falar(None, no["text"], "narration")
        elif tipo == "thought":
            self._falar(None, no["text"], "thought")

        # ---------------- Decisões
        elif tipo == "choice":
            self.opcoes_atuais = no["options"]
            self.escolhas.definir(no["options"], escurecer=True, game_state=self.game_state)
            self.dialogo.limpar()
            self.esperando = "escolha"
        elif tipo == "navigation":
            self.opcoes_atuais = [
                {"text": opcao["label"], "jump": opcao["destination"]}
                for opcao in no["options"]
            ]
            self.escolhas.definir(self.opcoes_atuais, escurecer=False, game_state=self.game_state)
            self.dialogo.limpar()
            self.esperando = "escolha"

        # ---------------- Fluxo e Estado
        elif tipo == "jump":
            self.ir_para(no["target"])
        elif tipo == "set_flag":
            self.game_state[no["flag"]] = no.get("value", True)
        elif tipo == "check_flag":
            alvo = no["if_true"] if self.game_state.get(no["flag"]) else no["if_false"]
            self.ir_para(alvo)
        elif tipo == "modify_var":
            # Contador numérico do estado (ex.: "alma", a pontuação do julgamento)
            self.game_state[no["var"]] = self.game_state.get(no["var"], 0) + no["amount"]
        elif tipo == "check_var":
            alvo = no["if_true"] if self.game_state.get(no["var"], 0) >= no["min"] else no["if_false"]
            self.ir_para(alvo)
        elif tipo == "modify_money":
            self.game_state["dinheiro"] = self.game_state.get("dinheiro", 0) + no["amount"]
        elif tipo == "enable_hud":
            self.hud.visivel = True
        elif tipo == "disable_hud":
            self.hud.visivel = False
        elif tipo == "wait":
            self.timer = float(no.get("seconds", 1.0))
            self.esperando = "tempo"
        elif tipo == "save_game":
            SaveSystem.salvar(self.game_state, self.nome_arquivo_roteiro, self.bloco,
                              self.indice, fundo=self.fundos.asset_id,
                              hud_visivel=self.hud.visivel)
        elif tipo == "end":
            if "noite3" in self.nome_arquivo_roteiro:
                SaveSystem.apagar()
            self.terminou = True

        # ---------------- Aparelhos Integrados
        elif tipo == "phone_incoming":
            self._tratar_chamada_recebida(no)
        elif tipo == "phone_contacts":
            self._tratar_agenda_contatos(no)
        elif tipo == "computer":
            self._tratar_computador(no)
        elif tipo == "task":
            # Exibe a notificação de tarefa
            msg = f"[TAREFA ATRIBUÍDA: {no.get('description', no.get('id', ''))}]"
            self._falar(None, msg, "narration")
        else:
            raise ValueError(f"Tipo de nó desconhecido no roteiro: {tipo!r}")

    def _falar(self, speaker, texto, estilo):
        self.dialogo.set_line(speaker, texto, estilo)
        self.esperando = "dialogo"

    def _resolver_escolha(self, opcao):
        if "set_flag" in opcao:
            self.game_state[opcao["set_flag"]] = opcao.get("value", True)
        if "modify_money" in opcao:
            self.game_state["dinheiro"] = self.game_state.get("dinheiro", 0) + opcao["modify_money"]
        if "modify_var" in opcao:
            # Contador do estado (galões no bolso, nível do tanque...)
            var = opcao["modify_var"]
            self.game_state[var] = self.game_state.get(var, 0) + opcao.get("amount", 1)
        self.esperando = None
        destino = opcao.get("jump") or opcao.get("destination")
        if destino:
            self.ir_para(destino)

    def _tratar_chamada_recebida(self, no):
        if not self.telefone:
            self._falar(None, f"[telefone tocando — chamada de {no.get('caller', '?')}]", "narration")
            return

        caller = no.get("caller", "Desconhecido")
        desc = no.get("description", "Chamada de voz via rádio-telefone")
        alvo_atender = no.get("on_atender")
        alvo_ignorar = no.get("on_ignorar")

        def ao_atender():
            self.esperando = None
            if alvo_atender:
                self.ir_para(alvo_atender)

        def ao_ignorar():
            self.esperando = None
            if alvo_ignorar:
                self.ir_para(alvo_ignorar)

        self.esperando = "telefone"
        self.dialogo.limpar()
        self.telefone.tocar_chamada(caller, ao_atender, ao_ignorar, desc)

    def _tratar_agenda_contatos(self, no):
        if not self.telefone:
            self._falar(None, "[lista de contatos do telefone]", "narration")
            return

        contatos = no.get("contacts", [])
        def ao_selecionar(c):
            self.esperando = None
            destino = c.get("jump")
            if destino:
                self.ir_para(destino)

        # Sem "on_close" a ligação é obrigatória: a agenda não fecha com Esc
        # (antes, fechar sem ligar fazia o bloco acabar e a noite terminava ali).
        ao_fechar = None
        if no.get("on_close"):
            def ao_fechar():
                self.esperando = None
                self.ir_para(no["on_close"])

        self.esperando = "telefone"
        self.dialogo.limpar()
        self.telefone.abrir_agenda(contatos, ao_selecionar, ao_fechar)

    def _tratar_computador(self, no):
        if not self.computador:
            self._falar(None, "[tela do computador]", "narration")
            return

        aba = no.get("tab", "planilha")
        def ao_fechar():
            self.esperando = None
            destino = no.get("on_close")
            if destino:
                self.ir_para(destino)

        self.esperando = "computador"
        self.dialogo.limpar()
        self.computador.abrir(aba, ao_fechar, noite=self.game_state.get("noite_atual", 1),
                              game_state=self.game_state)

    def fundo_em_vigor(self, bloco, indice):
        """Cenário que já deveria estar na tela ao retomar em (bloco, índice).

        Saves antigos não guardavam o fundo. Sem isto, retomar no meio de um
        bloco — depois do nó que pintou o cenário — devolvia uma tela preta.
        Procura o último "background" do bloco; se não houver, usa o primeiro
        do roteiro, que é a tomada de abertura da noite.
        """
        nos = self.roteiro.get(bloco) or []
        for no in reversed(nos[:max(0, indice)] or nos):
            if isinstance(no, dict) and no.get("type") == "background":
                return self._id_imagem(no.get("image"))
        for outros in self.roteiro.values():
            if not isinstance(outros, list):
                continue
            for no in outros:
                if isinstance(no, dict) and no.get("type") == "background":
                    return self._id_imagem(no.get("image"))
        return None

    @staticmethod
    def _id_imagem(valor):
        return os.path.splitext(valor)[0] if valor else valor
