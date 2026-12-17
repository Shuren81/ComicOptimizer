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
    for parte in ("Safety:", "examples:", "exit codes:", "--delete-originals", "Kobo Clara"):
        assert parte in r.stdout, parte                                   # aiuto completo, in inglese
    assert lancia(work, "--convert").returncode == 2, "argomenti sbagliati"


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        test_converti(work)
    print("TUTTO OK")
