"""Controllo della versione su GitHub e aggiornamento dell'AppImage su Linux."""
import hashlib
import os
import re
import urllib.request

from .ricerca import USER_AGENT, contesto_ssl, richiesta_json
from .lingua import tr

API_LATEST = "https://api.github.com/repos/Shuren81/ComicOptimizer/releases/latest"


def ultima_release():
    """La release segnata come 'Latest' su GitHub (dict dell'API)."""
    return richiesta_json(API_LATEST, timeout=15)


def numeri(versione):
    return tuple(int(n) for n in re.findall(r"\d+", versione))


def piu_nuova(tag, attuale):
    return numeri(tag) > numeri(attuale)


def appimage_in_uso():
    """Percorso dell'AppImage che sta girando, None se non è un'AppImage."""
    return os.environ.get("APPIMAGE")


def asset_appimage(release):
    return next((a for a in release.get("assets", []) if a["name"].endswith(".AppImage")), None)


class Annullato(Exception):
    pass


def scarica_appimage(asset, in_uso, stato=None):
    """Scarica e verifica la nuova AppImage accanto a quella in uso, come «<nome della release>.nuova»:
    quella in uso non si tocca (lo fa installa_appimage, dopo la conferma). Ritorna il percorso del .nuova.
    `stato` (dict condiviso con l'interfaccia): qui si aggiorna "fatti" (byte scaricati); "annulla" = True
    ferma il download (Annullato) e toglie il file a metà."""
    stato = {} if stato is None else stato
    stato["fatti"] = 0
    nuova = os.path.join(os.path.dirname(in_uso), os.path.basename(asset["name"])) + ".nuova"
    richiesta = urllib.request.Request(asset["browser_download_url"], headers={"User-Agent": USER_AGENT})
    pronta = False
    try:
        impronta = hashlib.sha256()
        with urllib.request.urlopen(richiesta, timeout=60, context=contesto_ssl()) as r, open(nuova, "wb") as f:
            while blocco := r.read(1 << 18):         # pezzi piccoli: avanzamento e Annulla rispondono subito
                if stato.get("annulla"):
                    raise Annullato(tr("Download annullato."))
                impronta.update(blocco)
                f.write(blocco)
                stato["fatti"] += len(blocco)
        attesa = asset.get("digest") or ""            # "sha256:…" (le release vecchie non l'hanno)
        with open(nuova, "rb") as f:
            if f.read(4) != b"\x7fELF" or os.path.getsize(nuova) != asset["size"] \
                    or (attesa and attesa != "sha256:" + impronta.hexdigest()):
                raise RuntimeError(tr("Il file scaricato è incompleto o non è un'AppImage."))
        os.chmod(nuova, 0o755)
        pronta = True
        return nuova
    finally:
        if not pronta and os.path.exists(nuova):
            os.remove(nuova)


def installa_appimage(nuova, in_uso):
    """Il .nuova prende il nome della release e la vecchia AppImage si toglie. Il file in uso resta valido
    finché il programma non si chiude (Linux). Ritorna il nuovo percorso."""
    destinazione = nuova[:-len(".nuova")]
    os.replace(nuova, destinazione)
    if os.path.abspath(destinazione) != os.path.abspath(in_uso):
        os.remove(in_uso)
    return destinazione
