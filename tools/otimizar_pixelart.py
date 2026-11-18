"""
tools/otimizar_pixelart.py — Ajuste fino da pixel art dos bustos.

1. Funde tons quase iguais até sobrar no máximo N cores (padrão 24): menos
   faixas de cor vizinhas que só viram ruído na tela ampliada 4x.
2. Fecha o contorno: todo pixel na borda do recorte que não é escuro vira o
   tom mais escuro do próprio personagem. A base (corte do peito, escondida
   atrás da caixa de diálogo) fica como está.

Uso: python tools/otimizar_pixelart.py <pasta_entrada> <pasta_saida> [cores]
"""
import collections, glob, os, sys
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame

IGNORAR = {"boitata_feixe.png", "silhueta_janela.png"}
# Silhueta feita de luz (cabelo de fogo): contorno escuro apagaria o brilho
SEM_CONTORNO = {"curupira_serio.png"}


def lum(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def distancia(a, b):
    # Distância ponderada pela sensibilidade do olho (verde pesa mais)
    return 2 * (a[0] - b[0]) ** 2 + 4 * (a[1] - b[1]) ** 2 + 3 * (a[2] - b[2]) ** 2


def reduzir_paleta(s, maximo):
    w, h = s.get_size()
    contagem = collections.Counter(tuple(s.get_at((x, y)))[:3]
                                   for x in range(w) for y in range(h) if s.get_at((x, y)).a)
    mapa = {c: c for c in contagem}
    cores = dict(contagem)
    while len(cores) > maximo:
        lista = list(cores)
        # Par mais parecido; a cor menos usada é absorvida pela mais usada
        a, b = min(((p, q) for i, p in enumerate(lista) for q in lista[i + 1:]),
                   key=lambda par: distancia(*par))
        fica, sai = (a, b) if cores[a] >= cores[b] else (b, a)
        cores[fica] += cores.pop(sai)
        for k, v in mapa.items():
            if v == sai:
                mapa[k] = fica
    for x in range(w):
        for y in range(h):
            c = s.get_at((x, y))
            if c.a:
                s.set_at((x, y), (*mapa[(c.r, c.g, c.b)], 255))
    return len(contagem), len(cores)


def fechar_contorno(s, limiar=45):
    w, h = s.get_size()
    opacos = [(x, y) for x in range(w) for y in range(h) if s.get_at((x, y)).a]
    base = max(y for _, y in opacos)
    escura = min((tuple(s.get_at(p))[:3] for p in opacos), key=lum)
    trocas = []
    for x, y in opacos:
        if y >= base - 1:
            continue          # corte do peito: fica atrás da caixa de diálogo
        borda = any(not (0 <= x + dx < w and 0 <= y + dy < h) or s.get_at((x + dx, y + dy)).a == 0
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if borda and lum(s.get_at((x, y))) >= limiar:
            trocas.append((x, y))
    for p in trocas:
        s.set_at(p, (*escura, 255))
    return len(trocas)


def main():
    entrada, saida = sys.argv[1], sys.argv[2]
    maximo = int(sys.argv[3]) if len(sys.argv) > 3 else 24
    pygame.init()
    pygame.display.set_mode((1, 1))
    os.makedirs(saida, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(entrada, "*.png"))):
        nome = os.path.basename(f)
        if nome in IGNORAR:
            continue
        s = pygame.image.load(f).convert_alpha()
        antes, depois = reduzir_paleta(s, maximo)
        borda = 0 if nome in SEM_CONTORNO else fechar_contorno(s)
        pygame.image.save(s, os.path.join(saida, nome))
        print(f"{nome:28s} cores {antes:2d}->{depois:2d}  contorno +{borda} px")


if __name__ == "__main__":
    main()
