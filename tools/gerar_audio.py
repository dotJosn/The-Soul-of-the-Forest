"""
tools/gerar_audio.py — Gera os sons do jogo por síntese, sem dependência externa.

Os quatro arquivos citados nos roteiros não existiam no projeto, e o jogo rodava
mudo. Este gerador escreve WAVs sintetizados direto com a biblioteca padrão:

    .venv/bin/python tools/gerar_audio.py

Para trocar por áudio gravado depois, basta substituir o arquivo na pasta:
o AudioManager procura pelo nome, não pela origem.
"""

import array
import math
import os
import random
import struct
import sys
import wave

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import MUSIC_DIR, SFX_DIR

TAXA = 22050
AMPLITUDE = 0.75


def escrever_wav(caminho, amostras):
    """Grava uma lista de floats (-1..1) como WAV mono de 16 bits."""
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    quadros = array.array("h", (int(max(-1.0, min(1.0, v)) * 32767) for v in amostras))
    with wave.open(caminho, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(TAXA)
        f.writeframes(quadros.tobytes())
    print(f"  {os.path.relpath(caminho)}  ({len(amostras) / TAXA:.1f}s)")


def envelope(i, total, ataque=0.02, queda=0.3):
    """Ganho de ataque/decaimento, em fração da duração total."""
    t = i / total
    if t < ataque:
        return t / ataque
    if t > 1 - queda:
        return max(0.0, (1 - t) / queda)
    return 1.0


def ambiente_chuva(segundos=20.0):
    """Ruído rosa filtrado + rajadas lentas: chuva em loop contínuo."""
    total = int(TAXA * segundos)
    saida = []
    b0 = b1 = b2 = 0.0
    for i in range(total):
        branco = random.uniform(-1, 1)
        # Filtro passa-baixa em três polos: aproxima o ruído rosa da chuva.
        b0 = 0.99765 * b0 + branco * 0.0990460
        b1 = 0.96300 * b1 + branco * 0.2965164
        b2 = 0.57000 * b2 + branco * 1.0526913
        v = (b0 + b1 + b2 + branco * 0.1848) * 0.08
        # Rajadas de vento: duas ondas lentas e incomensuráveis entre si.
        v *= 0.75 + 0.25 * math.sin(i / TAXA * 0.23) * math.sin(i / TAXA * 0.07)
        # Casa o fim com o começo para o loop não estalar.
        borda = min(1.0, i / (TAXA * 0.5), (total - i) / (TAXA * 0.5))
        saida.append(v * borda * AMPLITUDE)
    return saida


def telefone_tocando(segundos=4.0):
    """Toque duplo de telefone fixo: 25Hz modulando 440+480Hz, 2s ligado, 2s parado."""
    total = int(TAXA * segundos)
    saida = []
    for i in range(total):
        t = i / TAXA
        tocando = (t % 4.0) < 2.0
        if not tocando:
            saida.append(0.0)
            continue
        v = 0.5 * math.sin(2 * math.pi * 440 * t) + 0.5 * math.sin(2 * math.pi * 480 * t)
        v *= 0.5 + 0.5 * math.sin(2 * math.pi * 20 * t)   # Campainha vibrando
        saida.append(v * 0.45 * AMPLITUDE)
    return saida


def queda_energia(segundos=2.2):
    """Zumbido de 60Hz que escorrega para baixo e morre: o gerador caindo."""
    total = int(TAXA * segundos)
    saida = []
    fase = 0.0
    for i in range(total):
        t = i / TAXA
        freq = 60.0 * max(0.08, 1.0 - t / segundos) ** 1.6
        fase += 2 * math.pi * freq / TAXA
        v = math.sin(fase) + 0.4 * math.sin(2 * fase) + 0.15 * math.sin(3 * fase)
        v += random.uniform(-1, 1) * 0.05       # Chiado do transformador
        saida.append(v * 0.3 * envelope(i, total, 0.01, 0.5) * AMPLITUDE)
    return saida


def porta_abrindo(segundos=1.4):
    """Rangido de dobradiça: ruído em banda estreita com a altura subindo."""
    total = int(TAXA * segundos)
    saida = []
    anterior = 0.0
    fase = 0.0
    for i in range(total):
        t = i / TAXA
        freq = 180 + 320 * (t / segundos) ** 0.7
        fase += 2 * math.pi * freq / TAXA
        # Serra dente áspera + ruído, filtrada: soa a madeira raspando.
        aspera = 2 * ((fase / (2 * math.pi)) % 1.0) - 1
        v = aspera * 0.5 + random.uniform(-1, 1) * 0.5
        anterior = anterior * 0.7 + v * 0.3
        tremor = 0.6 + 0.4 * math.sin(2 * math.pi * 7 * t)
        saida.append(anterior * tremor * 0.35 * envelope(i, total, 0.05, 0.35) * AMPLITUDE)
    # Baque seco da porta batendo no batente
    for i in range(int(TAXA * 0.25)):
        t = i / TAXA
        v = math.sin(2 * math.pi * 70 * t) * math.exp(-t * 22)
        v += random.uniform(-1, 1) * 0.3 * math.exp(-t * 40)
        saida.append(v * 0.5 * AMPLITUDE)
    return saida


SONS = [
    (os.path.join(MUSIC_DIR, "ambiente_chuva.wav"), ambiente_chuva),
    (os.path.join(SFX_DIR, "telefone_tocando.wav"), telefone_tocando),
    (os.path.join(SFX_DIR, "queda_energia.wav"), queda_energia),
    (os.path.join(SFX_DIR, "porta_abrindo.wav"), porta_abrindo),
]


def main():
    random.seed(7)   # Mesma semente = mesmos arquivos a cada geração
    print("Gerando áudio sintetizado:")
    for caminho, gerador in SONS:
        escrever_wav(caminho, gerador())
    print(f"\n{len(SONS)} arquivos gravados.")


if __name__ == "__main__":
    main()
