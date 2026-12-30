"""
Genera l'immagine della finestra di benvenuto: senza frasi, va bene in tutte le lingue.
Uso, dalla cartella del progetto (serve google-chrome):

    venv/bin/python tools/make_avvio.py comicoptimizer_avvio.png
    venv/bin/python tools/make_avvio.py comicoptimizer_avvio_capodanno.png capodanno
"""
import math
import os
import pathlib
import random
import subprocess
import sys
import tempfile

import make_banner as banner

ICONA = pathlib.Path(__file__).resolve().parent.parent / "comicoptimizer.png"
PAGINA = """<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}
body{width:1200px;height:630px;overflow:hidden;position:relative;background:radial-gradient(circle at 78% 58%,#3a1050 0,#130b20 48%);
 border-top:6px solid #1fe5ff;border-bottom:6px solid #ff2a93}
.p{position:absolute}
.griglia{left:-400px;right:-400px;bottom:-60px;height:240px;transform:perspective(220px) rotateX(55deg);opacity:.5;
 background:repeating-linear-gradient(90deg,#ff2a93 0 1px,transparent 1px 60px),repeating-linear-gradient(0deg,#ff2a93 0 1px,transparent 1px 30px);
 -webkit-mask-image:linear-gradient(transparent,#000)}
</style>
<div class="p griglia"></div>
FESTA
<img class="p" src="titolo.png" style="left:60px;top:36px;width:1080px">
CENTRO
<div class="p" style="left:806px;top:176px;filter:drop-shadow(0 0 26px #ff2a93aa)"><img src="ICONA"
 style="display:block;width:392px;clip-path:inset(8.1% 9% 8.8% 9% round 62px)"></div>
DAVANTI
"""
CONVERSIONE = """<img class="p" src="emblema.png" style="left:44px;top:246px;width:690px">
<svg class="p" style="left:724px;top:322px;filter:drop-shadow(0 0 8px #1fe5ff)" width="100" height="90" fill="none" stroke="#1fe5ff"
 stroke-width="11"><path d="M8 8l34 37-34 37"/><path stroke="#ff2a93" d="M46 8l34 37-34 37"/></svg>"""
COLORI = ("#1fe5ff", "#ff2a93", "#ffd400", "#ffffff", "#9d6bff")
CALICE = """<g transform="translate(X 262) rotate(GRADI 0 210) scale(VERSO 1)"><path d="M-30 0Q-34 92 0 112Q34 92 30 0Z" fill="#ffffff18"/>
<path d="M-31 34Q-28 92 0 110Q28 92 31 34Z" fill="url(#vino)"/><path d="M-30 0Q-34 92 0 112Q34 92 30 0ZM0 112V196M-28 200Q0 188 28 200Z"
 fill="none" stroke="#eafcff" stroke-width="5" stroke-linejoin="round"/><path d="M-19 14Q-20 60 -10 84" fill="none" stroke="#fff" stroke-width="4"
 stroke-linecap="round" opacity=".7"/>BOLLE</g>"""


def svg(dentro, stile=""):
    return f'<svg class="p" style="left:0;top:0;{stile}" width="1200" height="618">{dentro}</svg>'


def fuoco(x, y, r, colore):
    """Un fuoco d'artificio: raggi che sfumano verso il centro, con una scintilla in punta."""
    pezzi = []
    for giro, quanti in ((1, 22), (.62, 14)):
        for i in range(quanti):
            a = math.tau * i / quanti + giro
            lungo = r * giro * random.uniform(.86, 1.06)
            dx, dy = math.cos(a), math.sin(a)
            x2, y2 = x + dx * lungo, y + dy * lungo + lungo * lungo / r * .10
            pezzi.append(f'<path d="M{x + dx * lungo * .3:.0f} {y + dy * lungo * .3:.0f}Q{x + dx * lungo * .75:.0f} '
                         f'{y + dy * lungo * .75:.0f} {x2:.0f} {y2:.0f}" stroke="{colore}" stroke-width="3" opacity=".8" '
                         f'stroke-linecap="round" fill="none"/><circle cx="{x2:.0f}" cy="{y2:.0f}" r="3.6" fill="#fff"/>')
    return f'<g style="filter:drop-shadow(0 0 7px {colore})">{"".join(pezzi)}</g>'


def capodanno():
    """(dietro, al centro, davanti): fuochi e città, l'orologio a mezzanotte con il brindisi, cappellino e coriandoli.
    L'anno è scritto qui e le date in style.capodanno: si cambiano insieme."""
    random.seed(31)
    fuochi = "".join(fuoco(*f) for f in ((120, 236, 92, COLORI[1]), (706, 236, 84, COLORI[0]), (300, 178, 50, COLORI[2]),
                                         (596, 196, 46, COLORI[4]), (1130, 196, 70, COLORI[2]), (836, 184, 52, COLORI[1])))
    citta, x = [], 0
    while x < 1200:
        largo, alto = random.randint(44, 84), random.randint(105, 185)
        citta.append(f'<path d="M{x} 630v-{alto}h{largo}v{alto}z" fill="#0a0614" stroke="#3a1c60"/>')
        citta += [f'<path d="M{fx} {fy}h7v9h-7z" fill="{random.choice(("#ffd400", "#ffb52e", "#1fe5ff"))}" opacity=".75"/>'
                  for fx in range(x + 9, x + largo - 10, 15) for fy in range(640 - alto, 545, 18) if random.random() < .5]
        x += largo
    tacche = "".join(f'<path d="M0 -{104 if i % 3 else 98}V-116" transform="rotate({i * 30})" stroke="{"#1fe5ff" if i % 3 else "#fff"}" '
                     f'stroke-width="{5 if i % 3 else 9}" stroke-linecap="round"/>' for i in range(12))
    orologio = (f'<g transform="translate(408 384)"><circle r="140" fill="#0b0618" stroke="#ff2a93" stroke-width="8" '
                f'style="filter:drop-shadow(0 0 14px #ff2a93)"/><circle r="126" fill="#1b0f33" stroke="#1fe5ff" stroke-width="3"/>{tacche}'
                '<path d="M0 14V-62" stroke="#fff" stroke-width="13" stroke-linecap="round" transform="rotate(-1)"/>'
                '<path d="M0 18V-92" stroke="#ffd400" stroke-width="7" stroke-linecap="round" transform="rotate(-6)" '
                'style="filter:drop-shadow(0 0 6px #ffd400)"/><circle r="11" fill="#ff2a93" stroke="#fff" stroke-width="4"/></g>')
    calici = '<defs><linearGradient id="vino" x2="0" y2="1"><stop stop-color="#ffe98a"/><stop offset="1" stop-color="#f0a400"/></linearGradient></defs>'
    for cx, gradi, verso in ((188, 13, 1), (628, -13, -1)):
        bolle = "".join(f'<circle cx="{random.randint(-17, 17)}" cy="{random.randint(42, 88)}" r="{random.choice((2, 3, 4))}" fill="#fffbe0"/>'
                        for _ in range(11))
        calici += (CALICE.replace("X", str(cx)).replace("GRADI", str(gradi)).replace("VERSO", str(verso)).replace("BOLLE", bolle))
    cappello = ('<g transform="translate(872 238) rotate(-34) scale(.68)"><path d="M-52 0L0 -124L52 0Q0 20 -52 0Z" fill="#ff2a93" stroke="#fff" '
                'stroke-width="4" stroke-linejoin="round"/><path d="M-37 -36Q0 -20 37 -36L27 -60Q0 -48 -27 -60Z" fill="#ffd400"/>'
                '<path d="M-17 -84Q0 -76 17 -84L9 -103Q0 -99 -9 -103Z" fill="#1fe5ff"/><circle cy="-126" r="17" fill="#ffd400" '
                'stroke="#fff" stroke-width="4"/></g>')
    coriandoli = "".join(
        f'<path d="M0 0h{random.randint(6, 13)}v{random.randint(4, 7)}H0z" fill="{random.choice(COLORI)}" opacity=".9" '
        f'transform="translate({random.randint(10, 1185)} {random.randint(168, 530)}) rotate({random.randint(0, 180)})"/>' for _ in range(85))
    auguri = ('<text x="600" y="600" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="46" letter-spacing="3" '
              'fill="#fff6d0" style="filter:drop-shadow(0 0 5px #ffd400) drop-shadow(0 0 14px #ff2a93)">Happy 2027 to everyone!</text>')
    return svg(fuochi + "".join(citta)), svg(coriandoli + orologio + calici), svg(cappello + auguri)


def main(out, festa=False):
    with tempfile.TemporaryDirectory() as tmp:
        banner.background()                           # stessa sequenza casuale del banner: stesse strisce nel titolo
        emblema, titolo = banner.layer(), banner.layer()
        banner.emblem(emblema)
        banner.title(titolo)
        emblema.crop((0, 0, 665, 260)).save(os.path.join(tmp, "emblema.png"))
        titolo.crop((660, 20, 2000, 172)).save(os.path.join(tmp, "titolo.png"))    # senza il sottotitolo
        pagina = pathlib.Path(tmp, "avvio.html")
        pezzi = capodanno() if festa else ("", CONVERSIONE, "")
        testo = PAGINA.replace("ICONA", ICONA.as_uri())
        for segno, pezzo in zip(("FESTA", "CENTRO", "DAVANTI"), pezzi):
            testo = testo.replace(segno, pezzo)
        pagina.write_text(testo, encoding="utf-8")
        subprocess.run(["google-chrome", "--headless", "--allow-file-access-from-files", "--hide-scrollbars",
                        "--window-size=1200,630", f"--user-data-dir={tmp}/chrome",
                        f"--screenshot={os.path.abspath(out)}", pagina.as_uri()], check=True, timeout=60)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] == ["capodanno"])
