"""
engine/save_system.py — Sistema de salvamento e carregamento de progresso em JSON.
"""

import json
import os

import config


class SaveSystem:
    """Grava e recupera o estado narrativo e a posição no roteiro."""

    @staticmethod
    def salvar(game_state, arquivo_roteiro, bloco, indice=0, fundo=None, hud_visivel=True):
        """Salva os dados do jogo em arquivo JSON.

        Guarda também o cenário e o HUD do momento: ao retomar no meio de um
        bloco, o nó que pintou o fundo já ficou para trás — sem isso, o jogador
        voltava para uma tela preta.
        """
        dados = {
            "game_state": game_state,
            "arquivo_roteiro": arquivo_roteiro,
            "bloco": bloco,
            "indice": indice,
            "fundo": fundo,
            "hud_visivel": hud_visivel,
        }
        try:
            with open(config.SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(dados, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"[save_system] Erro ao salvar jogo: {e}")
            return False

    @staticmethod
    def carregar():
        """Carrega os dados do arquivo de save, ou devolve None se não existir."""
        if not os.path.exists(config.SAVE_FILE):
            return None
        try:
            with open(config.SAVE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[save_system] Erro ao carregar jogo: {e}")
            return None

    @staticmethod
    def existe():
        """True se houver um arquivo de save salvo no disco."""
        return os.path.exists(config.SAVE_FILE)

    @staticmethod
    def apagar():
        """Apaga o save existente."""
        if os.path.exists(config.SAVE_FILE):
            try:
                os.remove(config.SAVE_FILE)
                return True
            except OSError:
                return False
        return False
