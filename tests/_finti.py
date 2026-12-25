"""Aiuti per i test: programmi finti e file illeggibili, anche su Windows."""
import contextlib
import os
import subprocess
import sys


def programma_finto(cartella, nome, sh, py):
    """Un finto 7z/unrar: uno script `sh`; su Windows, che gli script non li avvia, è Python stesso: il codice
    `py` sta in un sitecustomize, che Python esegue all'avvio, e vale solo con i comandi di 7z e unrar."""
    if sys.platform != "win32":
        percorso = os.path.join(cartella, nome)
        with open(percorso, "w") as f:
            f.write("#!/bin/sh\n" + sh)
        os.chmod(percorso, 0o755)
        return percorso
    cartella = os.path.join(cartella, nome + "_py")
    os.makedirs(cartella, exist_ok=True)
    with open(os.path.join(cartella, "sitecustomize.py"), "w", encoding="utf-8") as f:
        f.write("import os, sys, time\n"
                "if len(sys.orig_argv) > 1 and sys.orig_argv[1] in ('t', 'x', 'e', 'l', 'lb', 'lt', 'lta', 'vt', 'p'):\n"
                f"    {py}\n    sys.stdout.flush()\n    os._exit(0)\n")
    os.environ["PYTHONPATH"] = cartella
    return sys.executable


@contextlib.contextmanager
def illeggibile(p):
    """`p` non si può leggere (permessi)."""
    win = sys.platform == "win32"
    if win:
        subprocess.run(["icacls", p, "/deny", "*S-1-1-0:(RD)"], check=True, capture_output=True)
    else:
        os.chmod(p, 0)
    try:
        yield
    finally:
        if win:
            subprocess.run(["icacls", p, "/remove:d", "*S-1-1-0"], check=True, capture_output=True)
        else:
            os.chmod(p, 0o644)
