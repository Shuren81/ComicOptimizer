"""
Genera l'immagine della finestra di benvenuto: senza frasi, va bene in tutte le lingue.
Uso, dalla cartella del progetto (serve google-chrome):

    venv/bin/python tools/make_avvio.py comicoptimizer_avvio.png
"""
import os
import pathlib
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
<img class="p" src="titolo.png" style="left:60px;top:36px;width:1080px">
<img class="p" src="emblema.png" style="left:44px;top:246px;width:690px">
<svg class="p" style="left:724px;top:322px;filter:drop-shadow(0 0 8px #1fe5ff)" width="100" height="90" fill="none" stroke="#1fe5ff"
 stroke-width="11"><path d="M8 8l34 37-34 37"/><path stroke="#ff2a93" d="M46 8l34 37-34 37"/></svg>
<div class="p" style="left:806px;top:176px;filter:drop-shadow(0 0 26px #ff2a93aa)"><img src="ICONA"
 style="display:block;width:392px;clip-path:inset(8.1% 9% 8.8% 9% round 62px)"></div>
"""


def main(out):
    with tempfile.TemporaryDirectory() as tmp:
        banner.background()                           # stessa sequenza casuale del banner: stesse strisce nel titolo
        emblema, titolo = banner.layer(), banner.layer()
        banner.emblem(emblema)
        banner.title(titolo)
        emblema.crop((0, 0, 665, 260)).save(os.path.join(tmp, "emblema.png"))
        titolo.crop((660, 20, 2000, 172)).save(os.path.join(tmp, "titolo.png"))    # senza il sottotitolo
        pagina = pathlib.Path(tmp, "avvio.html")
        pagina.write_text(PAGINA.replace("ICONA", ICONA.as_uri()), encoding="utf-8")
        subprocess.run(["google-chrome", "--headless", "--allow-file-access-from-files", "--hide-scrollbars",
                        "--window-size=1200,630", f"--user-data-dir={tmp}/chrome",
                        f"--screenshot={os.path.abspath(out)}", pagina.as_uri()], check=True, timeout=60)


if __name__ == "__main__":
    main(sys.argv[1])
