"""Schermate per il README, su una libreria inventata (mai quella vera). Uso:

    venv/bin/python tools/schermate.py it   (oppure en, pt_BR, es, fr, de)

Scrive docs/schermate/<lingua>/libreria.png, lavoro.png, info.png.
"""
import os
import shutil
import sys
import tempfile
import time
import zipfile

QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, QUI)
SCHERMO = os.path.join(tempfile.gettempdir(), f"comicopt_schermo_{os.getpid()}.json")
with open(SCHERMO, "w") as f:   # schermo finto grande: la finestra si adatta allo schermo
    f.write('{"screens": [{"name": "s", "x": 0, "y": 0, "width": 1600, "height": 1000, "logicalDpi": 96}]}')
os.environ["QT_QPA_PLATFORM"] = "offscreen:configfile=" + SCHERMO

# serie inventate: editore, serie, colori della copertina
SERIE = [
    ("Nebula Press", "Star Courier", [(20, 40, 120), (230, 120, 30)]),
    ("Nebula Press", "Midnight Orchard", [(60, 10, 70), (200, 60, 140)]),
    ("Iron Gull Comics", "The Lantern Keeper", [(10, 70, 60), (240, 200, 60)]),
    ("Iron Gull Comics", "Copper Wolves", [(90, 40, 10), (230, 160, 90)]),
]
NUOVI = [("Rocket Fox", "1", (30, 90, 160), (250, 90, 60)), ("Rocket Fox", "2", (30, 90, 160), (120, 220, 90)),
         ("Glass Dragon", "7", (70, 20, 20), (90, 200, 230))]


def copertina(titolo, numero, alto, basso):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (600, 900))
    d = ImageDraw.Draw(img)
    for y in range(900):
        t = y / 899
        d.line([(0, y), (600, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(alto, basso)))
    d.ellipse([150, 330, 450, 630], outline=(255, 255, 255), width=10)
    grande, piccolo = ImageFont.load_default(72), ImageFont.load_default(56)
    for riga, y in ((titolo.upper(), 60), ):
        d.text((300, y), riga, font=grande if len(riga) < 13 else piccolo, fill="white", anchor="ma",
               stroke_width=4, stroke_fill="black")
    d.text((300, 760), f"#{numero}", font=grande, fill="white", anchor="ma", stroke_width=4, stroke_fill="black")
    return img


def cbz(path, editore, serie, numero, alto, basso, info=True):
    import io
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, "w") as z:
        for i in range(3):
            b = io.BytesIO()
            img = copertina(serie, numero, alto, basso) if i == 0 else copertina("", "", basso, alto)
            img.save(b, "JPEG", quality=80)
            z.writestr(f"{i + 1:03d}.jpg", b.getvalue())
        if info:
            z.writestr("ComicInfo.xml", f"<?xml version='1.0' encoding='utf-8'?>\n<ComicInfo><Series>{serie}</Series>"
                       f"<Number>{numero}</Number><Year>2025</Year><Publisher>{editore}</Publisher>"
                       f"<Writer>Ada Quill</Writer><LanguageISO>en</LanguageISO></ComicInfo>")
    return path


def attendi(app, secondi):
    fine = time.time() + secondi
    while time.time() < fine:
        app.processEvents()
        time.sleep(0.02)


def main():
    lingua_scelta = sys.argv[1] if len(sys.argv) > 1 else "it"
    work = tempfile.mkdtemp(prefix="comicopt_schermate_")
    try:
        os.environ["XDG_CACHE_HOME"] = os.path.join(work, "cache")
        from PyQt6.QtCore import QSettings
        from PyQt6.QtWidgets import QApplication
        app = QApplication([])
        app.setApplicationName("ComicOptimizer")
        QSettings.setPath(QSettings.Format.NativeFormat, QSettings.Scope.UserScope, os.path.join(work, "cfg"))
        from comicoptimizer import history, lingua
        history.HISTORY_PATH = os.path.join(work, "rinomine.jsonl")
        lingua.imposta(lingua_scelta)
        from comicoptimizer.app import tema
        from comicoptimizer.main_window import MainWindow
        from comicoptimizer.metadata_dialog import MetadataDialog
        from comicoptimizer.config import SETTINGS
        QSettings(*SETTINGS).setValue("aspetto/tema", "classico")   # le stesse schermate in ogni stagione
        tema(app)
        uscita = os.path.join(QUI, "docs", "schermate", lingua_scelta)
        os.makedirs(uscita, exist_ok=True)

        lib = os.path.join(work, "Fumetti")
        for editore, serie, (alto, basso) in SERIE:
            for n in range(1, 4):
                cbz(os.path.join(lib, editore, serie, f"{serie} {n:02d} (2025).cbz"), editore, serie, n, alto, basso,
                    info=serie != "Star Courier")   # una serie senza bollino ✓
        nuovi = [cbz(os.path.join(work, "Scaricati", f"{s.lower().replace(' ', '_')}_{n}.cbz"), "", s, n, a, b, info=False)
                 for s, n, a, b in NUOVI]

        win = MainWindow()
        win.resize(1300, 820)
        win.show()
        v = win.library
        v.set_root(lib)
        v.chk_sub.setChecked(True)
        attendi(app, 3)
        QSettings(*SETTINGS).setValue("librerie", [lib])
        v.report = lambda: None   # niente riepilogo: bloccherebbe lo script
        v.scan()                  # il bollino ✓ arriva dal controllo
        attendi(app, 2)
        v.tree.expandAll()   # dopo: le cartelle si caricano in sottofondo
        attendi(app, 1)
        win.grab().save(os.path.join(uscita, "libreria.png"))

        win.import_files([(p, 3) for p in nuovi])
        attendi(app, 3)
        win.grab().save(os.path.join(uscita, "lavoro.png"))

        dlg = MetadataDialog(v.paths[:3], win)
        dlg.resize(1300, 820)
        dlg.show()
        attendi(app, 3)
        dlg.grab().save(os.path.join(uscita, "info.png"))
        dlg.close()
        win._closing = True
        win.close()
        print("Schermate in", uscita)
    finally:
        shutil.rmtree(work, ignore_errors=True)
        os.remove(SCHERMO)


if __name__ == "__main__":
    main()
