"""
tools/harmonizar_arte.py — Uma paleta e uma grade para a arte do jogo inteiro.

- Monta a PALETA MESTRA (k-means) a partir de cenários, personagens, UI e
  efeitos, mais as cores do guia de identidade, que entram fixas.
- Cenários e molduras grandes voltam para a grade lógica de 4 px: cada bloco
  4x4 vira a cor mediana dele, mapeada na paleta, e é ampliado sem suavização.
- Sprites pequenos (personagens, botões, efeitos) só têm as cores trocadas
  pela mais próxima da paleta.

Uso: python tools/harmonizar_arte.py paleta <saida.png> [n_cores]
     python tools/harmonizar_arte.py aplicar <paleta.png> <entrada.png> <saida.png> [grade] [--alpha-suave]
"""
import os, sys
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import numpy as np
import pygame

GUIA = ["#0b0d1a", "#141c2b", "#3c546c", "#3c240c", "#ffbf00", "#e4540c", "#fc3c0c", "#2fbf3f"]


def carregar(f):
    s = pygame.image.load(f).convert_alpha()
    return pygame.surfarray.array3d(s).astype(np.float32), pygame.surfarray.array_alpha(s)


def amostra(arquivos, por_arquivo=20000):
    rng = np.random.default_rng(7)
    blocos = []
    for f in arquivos:
        rgb, a = carregar(f)
        px = rgb[a > 40]
        if len(px) > por_arquivo:
            px = px[rng.choice(len(px), por_arquivo, replace=False)]
        blocos.append(px)
    return np.concatenate(blocos)


def kmeans(px, k, fixos, iter=25):
    fixos = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in fixos], np.float32)
    rng = np.random.default_rng(1)
    livres = px[rng.choice(len(px), k - len(fixos), replace=False)]
    w = np.array([2.0, 4.0, 3.0], np.float32)          # olho pesa mais o verde
    for _ in range(iter):
        cent = np.vstack([fixos, livres])
        d = (((px[:, None, :] - cent[None]) ** 2) * w).sum(-1)
        rot = d.argmin(1)
        for i in range(len(livres)):
            m = rot == i + len(fixos)
            if m.any():
                livres[i] = px[m].mean(0)
    return np.vstack([fixos, livres]).round().clip(0, 255)


def mapear(rgb, pal):
    w = np.array([2.0, 4.0, 3.0], np.float32)
    flat = rgb.reshape(-1, 3)
    idx = np.empty(len(flat), np.int64)
    for i in range(0, len(flat), 65536):
        d = (((flat[i:i + 65536, None, :] - pal[None]) ** 2) * w).sum(-1)
        idx[i:i + 65536] = d.argmin(1)
    return pal[idx].reshape(rgb.shape)


def aplicar(pal, entrada, saida, grade=1, alpha_suave=False):
    """alpha_suave=True mantém a transparência parcial (painéis translúcidos da UI)."""
    rgb, a = carregar(entrada)
    w, h = a.shape
    if grade > 1:
        lw, lh = w // grade, h // grade
        blocos = rgb[:lw * grade, :lh * grade].reshape(lw, grade, lh, grade, 3)
        rgb = np.median(blocos, axis=(1, 3))
        a = a[:lw * grade, :lh * grade].reshape(lw, grade, lh, grade).mean(axis=(1, 3))
    if not alpha_suave:
        a = (a > 127) * 255
    rgb = mapear(rgb, pal)
    s = pygame.Surface(rgb.shape[:2], pygame.SRCALPHA)
    pygame.surfarray.blit_array(s, rgb.astype(np.uint8))
    pygame.surfarray.pixels_alpha(s)[:] = a.astype(np.uint8)
    # Pixel invisível fica preto: o Boitatá é desenhado com mistura aditiva,
    # e qualquer cor escondida ali apareceria como uma caixa em volta dele.
    pygame.surfarray.pixels3d(s)[a == 0] = 0
    if grade > 1:
        s = pygame.transform.scale(s, (s.get_width() * grade, s.get_height() * grade))
    pygame.image.save(s, saida)


def main():
    pygame.init()
    pygame.display.set_mode((1, 1))
    if sys.argv[1] == "paleta":
        import glob
        arquivos = (glob.glob("assets/backgrounds/*.png") + glob.glob("assets/sprites/*.png")
                    + glob.glob("assets/ui/*.png"))
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 64
        pal = kmeans(amostra(arquivos), n, GUIA)
        pal = pal[np.argsort(pal @ np.array([0.3, 0.59, 0.11]))]
        s = pygame.Surface((len(pal), 1))
        for i, c in enumerate(pal):
            s.set_at((i, 0), tuple(int(v) for v in c))
        pygame.image.save(s, sys.argv[2])
        print(f"paleta com {len(pal)} cores salva em {sys.argv[2]}")
    else:
        ps = pygame.image.load(sys.argv[2])
        pal = np.array([tuple(ps.get_at((i, 0)))[:3] for i in range(ps.get_width())], np.float32)
        aplicar(pal, sys.argv[3], sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 1,
                alpha_suave="--alpha-suave" in sys.argv)


if __name__ == "__main__":
    main()
