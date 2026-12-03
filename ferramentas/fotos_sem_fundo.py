"""Põe as fotos dos jogadores em base/fotos/<Clube>/<Nome>.webp (reduzidas a 400 px).

Uso:  python ferramentas/fotos_sem_fundo.py "<pasta com as fotos>" "<Nome do clube no jogo>"

- O nome de cada ficheiro tem de ser o nome do jogador no jogo (ex.: «Conti Acevedo.png»).
- O fundo é apagado a partir das bordas da foto (só o que tem a cor do fundo e toca na borda), com o contorno
  suavizado; o resultado tem fundo transparente e 400×400 no máximo.
- Fotos que já têm fundo transparente (o normal: o utilizador tira o fundo) são só reduzidas.
- Fotos com fundo liso: o fundo é apagado automaticamente, mas o resultado deixa restos claros no cabelo
  (o utilizador prefere tirar o fundo ele próprio)."""
import pathlib, sys
import numpy as np
from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parents[1]
TAM = 400


def _dilata(m, n):
    for _ in range(n):
        x = m.copy()
        x[1:] |= m[:-1]; x[:-1] |= m[1:]; x[:, 1:] |= m[:, :-1]; x[:, :-1] |= m[:, 1:]
        m = x
    return m


def sem_fundo(im):
    im = im.convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    rgb, alpha0 = a[..., :3], a[..., 3]
    if alpha0.min() < 250:                       # já sem fundo
        im.thumbnail((TAM, TAM), Image.LANCZOS)
        return im
    h, w = alpha0.shape
    esc = max(1, round(w / TAM))                 # trabalha no tamanho original; os raios contam em px da foto final
    borda = np.concatenate([rgb[0], rgb[:, 0], rgb[:, -1]])
    bg = np.median(borda, axis=0)
    d = np.sqrt(((rgb - bg) ** 2).sum(-1))
    cand = d < 34
    reg = np.zeros_like(cand)
    reg[0], reg[:, 0], reg[:, -1] = cand[0], cand[:, 0], cand[:, -1]
    reg[-1] = cand[-1] & (np.abs(rgb[-1] - bg).max(-1) < 18)
    reg &= cand
    while True:                                  # enche a partir das bordas
        n = _dilata(reg, 4) & cand
        if (n == reg).all():
            break
        reg = n
    # fundo preso entre os cabelos (perto do fundo e com a cor dele)
    reg |= _dilata(reg, 6 * esc) & (d < 42)
    orla = _dilata(reg, 3 * esc) & ~reg
    al = np.ones((h, w), np.float32)
    al[reg] = 0
    al[orla] = np.clip((d[orla] - 22) / 55, 0, 1) ** 1.3
    # tira o cinzento do fundo do contorno, sem nunca ficar mais claro do que era
    k = (al > 0.02) & (al < 1)
    out = rgb.copy()
    out[k] = np.minimum(np.clip((rgb[k] - (1 - al[k, None]) * bg) / al[k, None], 0, 255), rgb[k])
    res = np.dstack([out, al * 255]).astype(np.uint8)
    im = Image.fromarray(res, "RGBA")
    box = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    if box:
        im = im.crop(box)
    im.thumbnail((TAM, TAM), Image.LANCZOS)
    return im


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    src, clube = pathlib.Path(sys.argv[1]), sys.argv[2]
    dst = RAIZ / "base" / "fotos" / clube
    dst.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in sorted(src.iterdir()):
        if f.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
            continue
        out = dst / (f.stem + ".webp")
        sem_fundo(Image.open(f)).save(out, "WEBP", quality=90, method=6)
        n += 1
        print("ok", out.name)
    print(f"{n} fotos em {dst}")


if __name__ == "__main__":
    main()
