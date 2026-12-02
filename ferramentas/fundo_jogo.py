"""ANTIGO (substituído na V5.02): o fundo do jogo é agora o desenho do utilizador em base/fundo/fundo.webp.
Este script só cria uma alternativa em base/fundo/fundo_fotos.webp (não mexe no fundo do jogo).

Cria um fundo a partir das fotos do utilizador em base/fundo/.

- foto_benfica.webp: o jogador de vermelho e o guarda-redes, à esquerda.
- foto_selecao.webp: só a parte de baixo (sticks, patins e pernas), à direita — sem as caras das jogadoras.
- Tudo desfocado e escurecido, para os emblemas, logótipos e letras não se lerem; o meio fica escuro para o texto.
- O jogo depois põe o fundo a preto e branco e pinta-o com a cor do clube (como o fundo antigo).

Correr: python ferramentas/fundo_jogo.py
"""
import pathlib
from PIL import Image, ImageFilter, ImageEnhance, ImageOps, ImageDraw

BASE = pathlib.Path(__file__).resolve().parents[1] / "base" / "fundo"
W, H = 1920, 1080


def prep(im, blur):
    im = ImageOps.grayscale(im).convert("RGB")
    im = im.filter(ImageFilter.GaussianBlur(blur))
    im = ImageEnhance.Contrast(im).enhance(1.25)
    return im


def fade_mask(w, h, left_to_right=True, solid=0.55, top_fade=0.12, bottom_fade=0.0):
    """máscara: opaca de um lado, a desaparecer para o meio do ecrã e nas pontas de cima/baixo"""
    m = Image.new("L", (w, h), 0)
    px = m.load()
    for x in range(w):
        t = x / (w - 1)
        if not left_to_right:
            t = 1 - t
        a = 1.0 if t < solid else max(0.0, 1 - (t - solid) / (1 - solid))
        for y in range(h):
            v = a
            ty = y / (h - 1)
            if top_fade and ty < top_fade:
                v *= ty / top_fade
            if bottom_fade and ty > 1 - bottom_fade:
                v *= (1 - ty) / bottom_fade
            px[x, y] = int(255 * v * v)
    return m


def main():
    canvas = Image.new("RGB", (W, H), (14, 14, 16))
    # luz suave do pavilhão em cima
    glow = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(glow)
    for i, cx in enumerate([W * .22, W * .5, W * .78]):
        d.ellipse([cx - 260, -220, cx + 260, 200], fill=60)
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    canvas = Image.composite(Image.new("RGB", (W, H), (120, 120, 120)), canvas, glow)

    # esquerda: jogador e guarda-redes (foto_benfica), desfocados para não se lerem emblemas/logótipos
    b = Image.open(BASE / "foto_benfica.webp").convert("RGB")
    # apagar emblemas e letras: emblema nos calções, publicidade nas tabelas, letras nos sticks e na camisola do GR
    soft = b.filter(ImageFilter.GaussianBlur(14))
    m = Image.new("L", b.size, 0)
    dm = ImageDraw.Draw(m)
    for box in [(85, 230, 195, 340), (380, 380, 560, 480), (200, 450, 440, 560), (540, 230, 800, 470)]:
        dm.ellipse(box, fill=255)
    dm.rectangle((0, 0, 860, 70), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(18))
    b = Image.composite(soft, b, m)
    bh = H
    bw = round(b.width * bh / b.height)
    b = prep(b.resize((bw, bh), Image.LANCZOS), 4.5)
    b = ImageEnhance.Brightness(b).enhance(.95)
    mask = fade_mask(bw, bh, True, solid=.42, top_fade=.10)
    canvas.paste(b, (-90, 0), mask)

    # direita: só sticks, patins e pernas (foto_selecao, sem a parte de cima onde estão as caras)
    s = Image.open(BASE / "foto_selecao.webp").convert("RGB")
    crop = s.crop((120, 285, s.width, s.height))  # abaixo da linha dos ombros: sem caras
    crop = ImageOps.mirror(crop)
    cw = 1250
    ch = round(crop.height * cw / crop.width)
    crop = prep(crop.resize((cw, ch), Image.LANCZOS), 7)
    crop = ImageEnhance.Brightness(crop).enhance(1.1)
    mask2 = fade_mask(cw, ch, False, solid=.5, top_fade=.25)
    canvas.paste(crop, (W - cw + 60, H - ch), mask2)

    # meio escuro e cantos escuros (o texto lê-se bem por cima)
    vign = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(vign)
    d.ellipse([W * .22, H * .05, W * .78, H * 1.05], fill=170)
    vign = vign.filter(ImageFilter.GaussianBlur(220))
    canvas = Image.composite(Image.new("RGB", (W, H), (10, 10, 12)), canvas, vign)

    # grão de filme (textura)
    import random
    random.seed(3)
    noise = Image.effect_noise((W, H), 22).convert('RGB')
    canvas = Image.blend(canvas, noise, .06)
    canvas.save(BASE / "fundo_fotos.webp", "WEBP", quality=72, method=6)
    print("ok", (BASE / "fundo_fotos.webp").stat().st_size)


if __name__ == "__main__":
    main()
