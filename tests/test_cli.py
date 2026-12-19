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
    # di nuovo: i nomi presi ricevono _1, nulla viene sovrascritto
    r = lancia(work, "--convert", cartella, "--output-dir", uscita)
    assert r.returncode == 0 and os.path.exists(os.path.join(uscita, "Buono_1.cbz")), r.stdout + r.stderr
    assert lancia(work, "--convert", cartella, "--output-dir", uscita, "--delete-originals").returncode == 2


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        test_converti(work)
    with tempfile.TemporaryDirectory() as work:
        test_cartella_e_rapporto(work)
    print("TUTTO OK")
