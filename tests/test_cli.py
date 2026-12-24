"""Riga di comando (--convert): converte senza finestra e non tocca le Opzioni. Uso:

    venv/bin/python tests/test_cli.py
"""
import io
import os
import subprocess
import sys
import tempfile
import zipfile

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def lancia(casa, *argomenti):
    # impostazioni in una cartella di prova: le Opzioni vere non si toccano
    env = {**os.environ, "XDG_CONFIG_HOME": casa, "QT_QPA_PLATFORM": "offscreen"}
    return subprocess.run([sys.executable, os.path.join(RADICE, "main.py"), *argomenti],
                          capture_output=True, text=True, timeout=120, env=env, cwd=casa)


def test_converti(work):
    from PIL import Image
    serie = os.path.join(work, "serie")
    os.makedirs(serie)
    for n in (1, 2):
        with zipfile.ZipFile(os.path.join(serie, f"Glass Dragon {n}.cbz"), "w") as z:
            for i in range(2):
                b = io.BytesIO()
                Image.new("RGB", (600, 900), (n * 90, i * 80, 40)).save(b, "JPEG")
                z.writestr(f"p{i}.jpg", b.getvalue())
    r = lancia(work, "--convert", serie, "--webp", "--side", "300", "--quality", "70", "--delete-originals")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Fatti: 2" in r.stdout or "Done: 2" in r.stdout, r.stdout
    assert sorted(os.listdir(serie)) == ["Glass Dragon 1.cbz", "Glass Dragon 2.cbz"], os.listdir(serie)
    with zipfile.ZipFile(os.path.join(serie, "Glass Dragon 1.cbz")) as z:
        pagina = next(n for n in z.namelist() if n.endswith(".webp"))
        assert max(Image.open(io.BytesIO(z.read(pagina))).size) == 300
    conf = os.path.join(work, "Shuren", "ComicOptimizer.conf")
    assert not os.path.exists(conf) or "webp" not in open(conf).read(), "le Opzioni non cambiano"
    assert lancia(work, "--convert", serie, "--webp").returncode == 2, "niente da fare"
    r = lancia(work, "--help")
    assert r.returncode == 0 and "--convert" in r.stdout
    for parte in ("Safety:", "examples:", "exit codes:", "--delete-originals", "Kobo Clara", "--output-dir",
                  "--manifest", "--grayscale", "sha256"):
        assert parte in r.stdout, parte                                   # aiuto completo, in inglese
    assert lancia(work, "--convert").returncode == 2, "argomenti sbagliati"


def test_cartella_e_rapporto(work):
    """--output-dir: CBZ nuovi altrove, con le sottocartelle, originali intatti. Un archivio rovinato
    perde pagine: codice 3, originale al suo posto. --manifest: il JSON con lo SHA-256 giusto."""
    import hashlib
    import json
    from PIL import Image
    ingresso, uscita = os.path.join(work, "in"), os.path.join(work, "out")
    os.makedirs(os.path.join(ingresso, "sub"))
    rotto = os.path.join(ingresso, "sub", "Rotto.cbr")
    with zipfile.ZipFile(rotto, "w", zipfile.ZIP_DEFLATED) as z:
        for i in range(3):
            b = io.BytesIO()
            Image.effect_noise((200, 300), 80).convert("RGB").save(b, "PNG")
            z.writestr(f"{i + 1:03d}.png", b.getvalue())
    dati = open(rotto, "rb").read()
    open(rotto, "wb").write(dati[:len(dati) * 3 // 4])          # download troncato
    cartella = os.path.join(work, "Buono")                       # cartella di immagini: un fumetto
    os.makedirs(cartella)
    buono = os.path.join(cartella, "1.jpg")
    Image.new("RGB", (60, 90), (9, 9, 9)).save(buono)
    prima = {p: open(p, "rb").read() for p in (rotto, buono)}
    rapporto = os.path.join(work, "r.json")
    r = lancia(work, "--convert", ingresso, cartella, "--output-dir", uscita, "--manifest", rapporto)
    assert r.returncode == 3, r.stdout + r.stderr
    assert "Rotto.cbr" in r.stdout, r.stdout
    assert {p: open(p, "rb").read() for p in (rotto, buono)} == prima, "originali intatti"
    nuovi = [os.path.join(uscita, "sub", "Rotto.cbz"), os.path.join(uscita, "Buono.cbz")]
    assert all(os.path.exists(p) for p in nuovi), os.listdir(uscita)
    j = json.load(open(rapporto))
    assert j["codice_uscita"] == 3 and j["totali"]["ok"] == 1 and j["totali"]["recuperati"] == 1, j["totali"]
    riga = next(f for f in j["fumetti"] if f["esito"] == "recuperato")
    assert riga["originale"] == rotto and riga["nuovo"] == nuovi[0]
    assert riga["sha256"] == hashlib.sha256(open(nuovi[0], "rb").read()).hexdigest()
    assert not os.path.exists(rapporto + ".part")
    # di nuovo (cron): già fatto, niente copie; con l'originale cambiato il nome preso riceve _1, nulla si sovrascrive
    copia = os.path.join(uscita, "Buono_1.cbz")
    r = lancia(work, "--convert", ingresso, cartella, "--output-dir", uscita)
    assert r.returncode == 0 and os.listdir(os.path.join(uscita, "sub")) == ["Rotto.cbz"], r.stdout + r.stderr
    assert not os.path.exists(copia)
    Image.new("RGB", (70, 95), (200, 9, 9)).save(os.path.join(cartella, "2.jpg"))
    for _ in range(2):
        r = lancia(work, "--convert", cartella, "--output-dir", uscita)
        assert r.returncode == 0 and os.path.exists(copia), r.stdout + r.stderr
        assert not os.path.exists(os.path.join(uscita, "Buono_2.cbz"))
    assert lancia(work, "--convert", cartella, "--output-dir", uscita, "--delete-originals").returncode == 2


def test_cron(work):
    """Opzioni della finestra che cancellano gli originali, percorsi relativi, uscita dentro la partenza, file rotti."""
    import json
    from PIL import Image
    os.makedirs(os.path.join(work, "Shuren"))
    with open(os.path.join(work, "Shuren", "ComicOptimizer.conf"), "w") as f:
        f.write("[lavoro]\ncancella_originali=true\n")
    b = io.BytesIO()
    Image.new("RGB", (60, 90), (9, 90, 9)).save(b, "PNG")
    fumetti = [os.path.join(work, "in", s, "A.cbz") for s in ("uno", "due")]
    for p in fumetti:
        os.makedirs(os.path.dirname(p))
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("1.png", b.getvalue())
    for _ in range(2):                                # il secondo lancio non fa copie e non converte i convertiti
        r = lancia(work, "--convert", "in", "--webp", "--output-dir", os.path.join("in", "pronti"))
        assert r.returncode == 0, r.stdout + r.stderr
        trovati = sorted(os.path.relpath(os.path.join(d, f), work) for d, _s, fs in os.walk(os.path.join(work, "in")) for f in fs)
        assert trovati == sorted(os.path.join("in", *x, "A.cbz") for x in (("uno",), ("due",), ("pronti", "uno"), ("pronti", "due"))), trovati
    # illeggibile o inesistente: nell'uscita, nel rapporto, e codice 1
    open(os.path.join(work, "in", "rotto.cbz"), "wb").write(b"PK\x03\x04 niente")
    r = lancia(work, "--convert", "in", "manca.cbz", "--webp", "--output-dir", "fuori", "--manifest", "r.json")
    assert r.returncode == 1 and "rotto.cbz" in r.stdout and "manca.cbz" in r.stdout, r.stdout + r.stderr
    j = json.load(open(os.path.join(work, "r.json")))
    assert j["codice_uscita"] == 1 and j["totali"]["errori"] == 2, j["totali"]


def test_jpg(work):
    """--jpg: anche un fumetto già in WebP; il secondo lancio non trova niente da fare; non insieme a --webp."""
    from PIL import Image
    p = os.path.join(work, "A.cbz")
    b = io.BytesIO()
    Image.new("RGB", (60, 90), (9, 90, 9)).save(b, "WEBP")
    with zipfile.ZipFile(p, "w") as z:
        z.writestr("1.webp", b.getvalue())
    r = lancia(work, "--convert", p, "--jpg", "--delete-originals")
    assert r.returncode == 0 and zipfile.ZipFile(p).namelist() == ["0001.jpg"], r.stdout + r.stderr
    assert lancia(work, "--convert", p, "--jpg").returncode == 2, "già in JPG"
    assert lancia(work, "--convert", p, "--jpg", "--webp").returncode == 2
    assert zipfile.ZipFile(p).namelist() == ["0001.jpg"]


def test_originali_dalle_opzioni():
    """La cancellazione definitiva scelta nella finestra non vale da riga di comando senza --delete-originals."""
    sys.path.insert(0, RADICE)
    from PyQt6 import QtCore
    from comicoptimizer import cli, config
    vera, QtCore.QCoreApplication = QtCore.QCoreApplication, lambda *_: None
    try:
        for argomenti, atteso in (([], False), (["--delete-originals"], True)):
            config.SOSTITUZIONI.clear()
            cli.main(["--convert", "/non/esiste.cbz", *argomenti])
            assert config.opzione("lavoro/cancella_originali", not atteso) is atteso
    finally:
        QtCore.QCoreApplication = vera
        config.SOSTITUZIONI.clear()


if __name__ == "__main__":
    test_originali_dalle_opzioni()
    with tempfile.TemporaryDirectory() as work:
        test_jpg(work)
    with tempfile.TemporaryDirectory() as work:
        test_cron(work)
    with tempfile.TemporaryDirectory() as work:
        test_converti(work)
    with tempfile.TemporaryDirectory() as work:
        test_cartella_e_rapporto(work)
    print("TUTTO OK")
