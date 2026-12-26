"""Controllo della versione su GitHub, aggiornamento dell'AppImage su Linux e della cartella del programma su Windows."""
import hashlib
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile

from .config import IS_FROZEN, IS_MAC, IS_WIN
from .logsetup import log
from .ricerca import USER_AGENT, contesto_ssl, richiesta_json
from .lingua import tr

API_RELEASES = "https://api.github.com/repos/Shuren81/ComicOptimizer/releases"

ZIP_WINDOWS = "-windows.zip"
ESEGUIBILE = "ComicOptimizer.exe"
# nella cartella del programma, mentre si aggiorna su Windows: la versione estratta e la copia di quella di prima
NUOVA, VECCHIA = "_nuova", "_vecchia"
VARIABILE_AVANZI = "COMICOPTIMIZER_AGGIORNATO"


def ultima_release():
    """La release segnata come 'Latest' su GitHub (dict dell'API). Su Mac e Windows la più recente che ha il file
    per questo sistema: per Mac non escono tutte, e lo zip per Windows arriva qualche minuto dopo. {} se non c'è."""
    if not (IS_MAC or IS_WIN):
        return richiesta_json(f"{API_RELEASES}/latest", timeout=15)
    fine = f"-macos-{platform.machine()}.dmg" if IS_MAC else ZIP_WINDOWS
    adatte = [r for r in richiesta_json(f"{API_RELEASES}?per_page=100", timeout=15)
              if not r.get("draft") and not r.get("prerelease")
              and any(a["name"].endswith(fine) for a in r.get("assets", []))]
    return max(adatte, key=lambda r: numeri(r["tag_name"]), default={})


def numeri(versione):
    return tuple(int(n) for n in re.findall(r"\d+", versione))


def piu_nuova(tag, attuale):
    return numeri(tag) > numeri(attuale)


def appimage_in_uso():
    """Percorso dell'AppImage che sta girando, None se non è un'AppImage."""
    return os.environ.get("APPIMAGE")


def exe_in_uso():
    """Percorso dell'exe di Windows che sta girando; None altrove, o se la sua cartella non si può scrivere
    (es. Program Files): lì si aggiorna a mano."""
    if not (IS_WIN and IS_FROZEN):
        return None
    try:
        with tempfile.TemporaryFile(dir=os.path.dirname(sys.executable)):
            return sys.executable
    except OSError:
        return None


def asset_per(release, in_uso):
    """Il file della release che sostituisce il programma in uso: lo zip per un exe, se no l'AppImage."""
    fine = ZIP_WINDOWS if in_uso.endswith(".exe") else ".AppImage"
    return next((a for a in release.get("assets", []) if a["name"].endswith(fine)), None)


class Annullato(Exception):
    pass


class AncoraAperto(Exception):
    pass


def scarica(asset, in_uso, stato=None):
    """Scarica e verifica l'AppImage (o lo zip) accanto a quella in uso, come «<nome della release>.nuova»:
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
            if f.read(4) != (b"PK\x03\x04" if asset["name"].endswith(".zip") else b"\x7fELF") or os.path.getsize(nuova) != asset["size"] \
                    or (attesa and attesa != "sha256:" + impronta.hexdigest()):
                raise RuntimeError(tr("Il file scaricato è incompleto o rovinato."))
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


# ---------------------------------------------------------------- Windows
# Un exe in uso non si sovrascrive: lo zip si estrae in «_nuova» e, dopo la conferma, è l'exe nuovo (avviato da lì
# con --sostituisci) ad aspettare che il programma si chiuda, a prenderne il posto e a riavviarlo.

def estrai_zip(scaricato, in_uso):
    """Estrae lo zip in «_nuova» e lo toglie. Ritorna la cartella con l'exe nuovo; se manca qualcosa non resta niente."""
    destinazione = os.path.join(os.path.dirname(in_uso), NUOVA)
    pronta = False
    try:
        if os.path.exists(destinazione):              # rimasta da un aggiornamento interrotto
            shutil.rmtree(destinazione)
        with zipfile.ZipFile(scaricato) as z:
            z.extractall(destinazione)                # l'impronta di ogni file la controlla zipfile
        nuova = os.path.join(destinazione, "ComicOptimizer")
        if not (os.path.isfile(os.path.join(nuova, ESEGUIBILE)) and os.path.isdir(os.path.join(nuova, "_internal"))):
            raise RuntimeError(tr("Il file scaricato è incompleto o rovinato."))
        pronta = True
        return nuova
    finally:
        os.remove(scaricato)
        if not pronta:
            shutil.rmtree(destinazione, ignore_errors=True)


def scarta(nuova):
    """Aggiornamento annullato dopo il download: via il file scaricato, o la cartella estratta."""
    if os.path.isdir(nuova):
        shutil.rmtree(os.path.dirname(nuova), ignore_errors=True)
    else:
        os.remove(nuova)


def avvia(exe, *argomenti, avanzi=False):
    ambiente = {**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "1"}   # se no l'exe si crede un processo di questo
    if avanzi:
        ambiente[VARIABILE_AVANZI] = "1"
    return subprocess.Popen([exe, *argomenti], env=ambiente, cwd=os.path.dirname(exe))


def _riprova(azione, *argomenti):
    """L'antivirus tiene aperti per un attimo i file appena usati: si insiste per una decina di secondi."""
    for _ in range(40):
        try:
            return azione(*argomenti)
        except PermissionError:
            time.sleep(0.25)
    return azione(*argomenti)


def _togli(percorso):
    if os.path.isdir(percorso):
        shutil.rmtree(percorso)
    elif os.path.exists(percorso):
        os.remove(percorso)


def _rimetti(cartella, nomi):
    """Torna la versione di prima: via i file nuovi, al loro posto quelli messi da parte."""
    for nome in nomi:
        _riprova(_togli, os.path.join(cartella, nome))
        if os.path.exists(os.path.join(cartella, VECCHIA, nome)):
            _riprova(os.rename, os.path.join(cartella, VECCHIA, nome), os.path.join(cartella, nome))


def sostituisci(nuova, cartella, attesa=120):
    """Mette i file di `nuova` in `cartella`; quelli di prima vanno in «_vecchia». Quello che nello zip non c'è
    (file tuoi) non si tocca. Se qualcosa va storto torna tutto com'era. Ritorna i nomi sostituiti."""
    scade = time.monotonic() + attesa
    while True:
        try:
            open(os.path.join(cartella, ESEGUIBILE), "r+b").close()   # finché gira, Windows lo rifiuta
            break
        except PermissionError:
            if time.monotonic() > scade:
                raise AncoraAperto(tr("Il programma è ancora aperto."))
            time.sleep(0.3)
    vecchia = os.path.join(cartella, VECCHIA)
    _togli(vecchia)
    os.mkdir(vecchia)
    fatti = []
    try:
        for nome in os.listdir(nuova):
            da, a = os.path.join(nuova, nome), os.path.join(cartella, nome)
            if os.path.exists(a):
                _riprova(os.rename, a, os.path.join(vecchia, nome))
            fatti.append(nome)                        # prima della copia: a metà va tolta anche lei
            (shutil.copytree if os.path.isdir(da) else shutil.copy2)(da, a)
    except BaseException:
        _rimetti(cartella, fatti)
        raise
    return fatti


def sostituisci_e_riavvia():
    """`ComicOptimizer.exe --sostituisci`, dall'exe nuovo dentro «_nuova»."""
    nuova = os.path.dirname(os.path.abspath(sys.executable))
    cartella = os.path.dirname(os.path.dirname(nuova))
    exe = os.path.join(cartella, ESEGUIBILE)
    if os.path.basename(os.path.dirname(nuova)) != NUOVA or not os.path.isfile(exe):
        return 2                                      # lanciato a mano da un altro posto: niente da sostituire
    try:
        fatti = sostituisci(nuova, cartella)
        log.info(f"Aggiornamento: sostituiti {len(fatti)} elementi in '{cartella}', riavvio")
        try:
            codice = avvia(exe, avanzi=True).wait(20)
        except subprocess.TimeoutExpired:
            codice = 0                                # è partita
        if codice and os.path.exists(os.path.join(cartella, VECCHIA, ESEGUIBILE)):
            _rimetti(cartella, fatti)
            raise RuntimeError(tr("La versione nuova non parte (codice {codice}).", codice=codice))
        return 0
    except Exception as e:
        log.error(f"Aggiornamento non riuscito: {e!r}")
        from PyQt6.QtWidgets import QApplication, QMessageBox
        from . import lingua
        app = QApplication(sys.argv[:1])
        lingua.carica()
        QMessageBox.warning(None, tr("Aggiorna app"), tr("Aggiornamento non riuscito:\n{errore}\n\n"
                            "La versione attuale non è stata toccata.", errore=e))
        if not isinstance(e, AncoraAperto):
            avvia(exe)
        del app
        return 1


def togli_avanzi():
    """Dopo un aggiornamento riuscito (in un thread): «_nuova» appena il suo exe si chiude, poi «_vecchia»."""
    cartella = os.path.dirname(sys.executable)
    for nome in (NUOVA, VECCHIA):
        for _ in range(60):
            try:
                _togli(os.path.join(cartella, nome))
                break
            except OSError:
                time.sleep(1)
        else:
            log.warning(f"Aggiornamento: '{nome}' non eliminata, si toglie al prossimo aggiornamento")
            return
    log.info("Aggiornamento: tolti i file della versione di prima")
