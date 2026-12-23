"""
Genera banner e disegno della lista vuota del tema Invernale, e quelli natalizi (cappellini e lucine,
dal 1° dicembre al 6 gennaio). Uso, dalla cartella del progetto:

    venv/bin/python tools/make_inverno.py

Sono i disegni di make_banner.py e make_drop_art.py con altri colori, più la neve.
"""
import math
import random

import make_banner as banner
import make_drop_art as drop
from PIL import Image, ImageDraw, ImageFilter, ImageFont

GHIACCIO, BLU, ORO = (150, 218, 255), (96, 150, 240), (255, 208, 112)
NEVE, ROSSO, VERDE = (245, 250, 255), (225, 45, 50), (60, 190, 100)
SFONDO, TITOLO = banner.background, banner.title


def fiocco(d, x, y, r, colore):
    for k in range(6):
        a = math.pi / 3 * k + .2
        d.line([(x, y), (x + r * math.cos(a), y + r * math.sin(a))], fill=colore, width=2)
        bx, by = x + r * .6 * math.cos(a), y + r * .6 * math.sin(a)
        for s in (a - .6, a + .6):
            d.line([(bx, by), (bx + r * .32 * math.cos(s), by + r * .32 * math.sin(s))], fill=colore, width=2)


def cappello(img, x, y, scala, angolo):
    q = 4                                             # disegnato grande e rimpicciolito: bordi lisci
    h = Image.new("RGBA", (120 * q, 100 * q))
    d = ImageDraw.Draw(h)
    d.polygon([(a * q, b * q) for a, b in ((18, 72), (30, 38), (55, 16), (88, 20), (108, 46), (92, 42), (96, 72))],
              fill=ROSSO + (255,))
    d.rounded_rectangle([10 * q, 64 * q, 104 * q, 86 * q], 11 * q, fill=NEVE + (255,))
    d.ellipse([96 * q, 40 * q, 118 * q, 62 * q], fill=NEVE + (255,))
    h = h.rotate(angolo, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(h.resize((int(h.width * scala / q), int(h.height * scala / q)), Image.LANCZOS), (x, y))


def lucine(img):
    l = banner.layer()
    d = ImageDraw.Draw(l)
    colori, n = (ROSSO, ORO, VERDE, GHIACCIO), 0
    for x0 in range(0, banner.W, 250):
        filo = [(x0 + 12.5 * t, 2 + 88 * (t / 20) * (1 - t / 20)) for t in range(21)]
        d.line(filo, fill=(60, 80, 90, 255), width=3)
        for t in (3, 7, 10, 13, 17):
            x, y = filo[t]
            d.ellipse([x - 6, y + 1, x + 6, y + 17], fill=colori[n % 4] + (255,))
            n += 1
    banner.glow(img, l, radii=(12, 5))


def neve_sul_titolo(img):
    """Un mucchietto di neve sulla cima di ogni lettera."""
    size = 150
    while ImageFont.truetype(banner.FONT_TITLE, size).getlength("COMICOPTIMIZER") > banner.W - 750:
        size -= 2                                     # come in make_banner.title
    m = Image.new("L", img.size)
    ImageDraw.Draw(m).text((700, 18), "COMICOPTIMIZER", font=ImageFont.truetype(banner.FONT_TITLE, size), fill=255)
    cima, px, neve = m.getbbox()[1], m.load(), Image.new("L", img.size)
    d = ImageDraw.Draw(neve)
    for x in range(690, banner.W - 30):
        for y in range(cima, cima + 18):              # solo la cima, non le aste interne
            if px[x, y] > 120:
                d.line([(x, y - 8), (x, y + 12 + 5 * math.sin(x / 9) + 3 * math.sin(x / 4.3))], fill=255)
                break
    neve = neve.filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 130 else v)
    bianca = Image.new("RGBA", img.size, NEVE)
    bianca.putalpha(neve)
    img.alpha_composite(bianca)


def fai_banner(out, natale):
    rnd = random.Random(5)
    banner.rnd = random.Random(81)
    banner.CYAN, banner.MAGENTA, banner.YELLOW = GHIACCIO, BLU, ORO
    banner.LETTERE = (120, 196, 245), (120, 196, 245)

    def sfondo():
        img = SFONDO()
        img.alpha_composite(Image.new("RGBA", img.size, (20, 60, 120, 70)))
        l = banner.layer()
        d = ImageDraw.Draw(l)
        for _ in range(200):
            x, y, r = rnd.randint(0, banner.W), rnd.randint(0, banner.H), rnd.choice((1, 2, 2, 3))
            d.ellipse([x - r, y - r, x + r, y + r], fill=NEVE + (rnd.randint(90, 220),))
        for _ in range(9):                            # fra le due scritte in basso, mai sopra
            fiocco(d, rnd.randint(990, 1460), rnd.randint(175, 235), rnd.randint(9, 16), NEVE + (150,))
        banner.glow(img, l, radii=(3,))
        if natale:
            lucine(img)
        return img

    def titolo(img):
        TITOLO(img)
        neve_sul_titolo(img)
        if natale:
            cappello(img, 585, 2, .85, -18)

    banner.background, banner.title = sfondo, titolo
    banner.main(out)


def fai_drop(out, natale):
    rnd = random.Random(5)
    drop.CYAN, drop.MAGENTA, drop.YELLOW = GHIACCIO, BLU, ORO

    def sparsi(img):
        l = drop.layer()
        d = ImageDraw.Draw(l)
        for x, h in ((370, 110), (440, 150), (1185, 140), (1250, 100)):   # abeti, ai lati della scritta
            c = (VERDE if natale else GHIACCIO) + (170,)
            for k in range(3):
                y, w = 620 - k * h * .27, h * (.34 - .08 * k)
                d.line([(x, y - h * .4), (x - w, y), (x + w, y), (x, y - h * .4)], fill=c, width=4, joint="curve")
                for dx, palla in ((-.5, ROSSO), (.3, ORO)) if natale else ():
                    d.ellipse([x + w * dx - 5, y - 14, x + w * dx + 5, y - 4], fill=palla + (220,))
            d.line([(x, 620), (x, 638)], fill=c, width=6)
            fiocco(d, x, 620 - .94 * h, 12, (ORO if natale else NEVE) + (230,))
        messi = []
        while len(messi) < 26:                        # non sulla scritta, non sulle frecce, non uno sull'altro
            x, y = rnd.randint(330, 1270), rnd.randint(20, 380)
            if (344 < x < 1256 and y > 230) or 730 < x < 870 or any(math.dist((x, y), p) < 40 for p in messi):
                continue
            messi.append((x, y))
            fiocco(d, x, y, rnd.randint(8, 20), NEVE + (rnd.randint(70, 160),))
        drop.neon(img, l)
        if natale:
            cappello(img, 175, 38, 1, -14)

    drop.sparsi = sparsi
    drop.main(out)


if __name__ == "__main__":
    for nome, natale in (("inverno", False), ("natale", True)):
        fai_banner(f"comicoptimizer_banner_{nome}.png", natale)
        fai_drop(f"comicoptimizer_drop_{nome}.png", natale)
