"""Remove pixels isolados (ruído) dos bustos sem apagar olhos, brilhos e contornos."""
import collections, glob, os, sys
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame
pygame.init(); pygame.display.set_mode((1, 1))

def lum(c): return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]

def limpar(s, limiar=55, passadas=2, minimo=5):
    w, h = s.get_size()
    trocas = 0
    for _ in range(passadas):
        px = [[tuple(s.get_at((x, y))) for y in range(h)] for x in range(w)]
        for x in range(1, w - 1):
            for y in range(1, h - 1):
                c = px[x][y]
                if c[3] == 0:
                    continue
                viz = [px[x + dx][y + dy] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
                if any(v[3] == 0 for v in viz):
                    continue                      # borda do recorte: deixa o contorno em paz
                if c in viz[1:3] + viz[3:5] and sum(v == c for v in viz) >= 2:
                    continue                      # já faz parte de um bloco
                cor, n = collections.Counter(viz).most_common(1)[0]
                if n >= minimo and abs(lum(cor) - lum(c)) < limiar:
                    s.set_at((x, y), cor); trocas += 1
    return trocas

for f in sorted(glob.glob(sys.argv[1] + "/*.png")):
    nome = os.path.basename(f)
    if nome in ("boitata_feixe.png", "silhueta_janela.png"):
        continue
    s = pygame.image.load(f).convert_alpha()
    antes = len({tuple(s.get_at((x, y))) for x in range(s.get_width()) for y in range(s.get_height())})
    t = limpar(s)
    depois = len({tuple(s.get_at((x, y))) for x in range(s.get_width()) for y in range(s.get_height())})
    pygame.image.save(s, os.path.join(sys.argv[2], nome))
    print(f"{nome:28s} {t:5d} pixels trocados  cores {antes}->{depois}")
