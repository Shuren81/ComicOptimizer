"""Test dell'invio del log allo sviluppatore (bot Telegram). Uso:

    QT_QPA_PLATFORM=offscreen venv/bin/python tests/test_segnalazione.py
"""
import os
import re
import sys
import tempfile
import time
import types
import urllib.error

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RADICE)
sys.path.insert(0, os.path.join(RADICE, "tools"))

import embed_bot
from comicoptimizer import segnalazione

TOKEN, CHAT = "123456:" + "A" * 35, "-100123"


def finto_bot(token=TOKEN, chat=CHAT):
    """Il modulo che scriverebbe la build, senza toccare comicoptimizer/_bot_data.py."""
    m = types.ModuleType("comicoptimizer._bot_data")
    exec(embed_bot.testo_modulo(token, chat), m.__dict__)
    sys.modules["comicoptimizer._bot_data"] = m


def test_embed(work):
    uscita, locale = os.path.join(work, "_bot_data.py"), os.path.join(work, "segnalazioni.env")
    open(locale, "w").write(f'# commento\nREPORT_BOT_TOKEN="{TOKEN}"\nREPORT_CHAT_ID={CHAT}\n')
    assert embed_bot.valori({}, locale) == (TOKEN, CHAT)
    assert embed_bot.valori({"REPORT_CHAT_ID": "42"}, locale) == (TOKEN, "42"), "l'ambiente vince sul file"
    embed_bot.main({}, locale, uscita)
    testo = open(uscita).read()
    assert TOKEN not in testo and TOKEN.split(":")[1] not in testo, "il token non si legge in chiaro"
    embed_bot.main({}, os.path.join(work, "manca.env"), uscita)
    assert not os.path.exists(uscita), "senza token il file generato prima si toglie"
    embed_bot.main({"REPORT_BOT_TOKEN": "corto", "REPORT_CHAT_ID": CHAT}, locale + ".no", uscita)
    assert not os.path.exists(uscita)


def test_bot_e_testo(work):
    sys.modules.pop("comicoptimizer._bot_data", None)
    if not os.path.exists(os.path.join(RADICE, "comicoptimizer", "_bot_data.py")):
        assert not segnalazione.puo_inviare(), "da sorgente, senza build, non si propone niente"
    finto_bot()
    assert segnalazione._bot() == (TOKEN, CHAT) and segnalazione.puo_inviare()
    log = os.path.join(work, "comicoptimizer.log")
    casa = os.path.expanduser("~")
    open(log, "w").write(f"[ERROR] non apro '{casa}/Fumetti/Batman 01.cbr'\n")
    segnalazione.LOG_PATH = log
    testo = segnalazione.testo_da_inviare("stavo convertendo")
    assert casa not in testo and "~/Fumetti/Batman 01.cbr" in testo, testo
    nome = os.path.basename(casa)
    assert segnalazione._senza_home(f"/media/{nome}/HDD/x /run/media/{nome}/y /media/{nome}2/z") \
        == f"/media/~/HDD/x /run/media/~/y /media/{nome}2/z"
    assert "stavo convertendo" in testo and "ComicOptimizer" in testo.splitlines()[0]
    open(log + ".1", "w").write("[ERROR] prima della rotazione\n")
    testo = segnalazione.testo_da_inviare()
    assert testo.index("prima della rotazione") < testo.index("Batman 01.cbr"), "log appena ruotato: anche la copia"


def test_invia():
    finto_bot()
    inviate = []

    class Risposta:
        def __init__(self, corpo): self.corpo = corpo
        def __enter__(self): return self
        def __exit__(self, *a): pass
        def read(self): return self.corpo

    vero = segnalazione.urllib.request.urlopen
    try:
        segnalazione.urllib.request.urlopen = lambda r, **k: (inviate.append(r), Risposta(b'{"ok": true}'))[1]
        segnalazione.invia("riga del log è qui")
        r = inviate[0]
        assert r.full_url == f"https://api.telegram.org/bot{TOKEN}/sendDocument"
        nome = re.search(rb'filename="ComicOptimizer_(\d{4}-\d\d-\d\d_\d\d-\d\d-\d\d)_v([\d.]+)\.log"', r.data)
        assert nome and nome[2].decode() == segnalazione.APP_VERSION, "data, ora e versione nel nome del file"
        assert abs(time.mktime(time.strptime(nome[1].decode(), "%Y-%m-%d_%H-%M-%S")) - time.time()) < 60
        assert CHAT.encode() in r.data and "riga del log è qui".encode() in r.data

        def rifiuta(r, **k):
            raise urllib.error.HTTPError(r.full_url, 401, "Unauthorized", {}, None)
        segnalazione.urllib.request.urlopen = rifiuta
        try:
            segnalazione.invia("x")
            raise AssertionError("doveva fallire")
        except RuntimeError as e:
            assert str(e) == "HTTP 401" and TOKEN not in str(e)
        segnalazione.urllib.request.urlopen = lambda r, **k: Risposta(b'{"ok": false}')
        try:
            segnalazione.invia("x")
            raise AssertionError("doveva fallire")
        except RuntimeError:
            pass
    finally:
        segnalazione.urllib.request.urlopen = vero


def test_proposta(app):
    """Il primo errore nel log apre la proposta, una volta sola; «Non propormelo più» la spegne."""
    from PyQt6.QtCore import QSettings
    from comicoptimizer.config import SETTINGS
    from comicoptimizer.logsetup import log
    from comicoptimizer.main_window import MainWindow
    finto_bot()
    aperte = lambda: [w for w in app.topLevelWidgets() if isinstance(w, segnalazione.InviaLog) and w.isVisible()]
    w = MainWindow()
    log.info("tutto bene")
    log.warning("solo un avviso")
    app.processEvents()
    assert aperte() == []
    log.error("archivio rovinato: <urlopen error>")
    app.processEvents()
    assert len(aperte()) == 1 and "archivio rovinato: &lt;urlopen error&gt;" in aperte()[0].findChildren(
        segnalazione.QLabel)[0].text()
    d = aperte()[0]
    d.non_chiedere.setChecked(True)
    d.reject()
    app.processEvents()
    assert QSettings(*SETTINGS).value("log/proponi_invio", type=bool) is False
    log.error("un altro errore")
    app.processEvents()
    assert aperte() == [], "una volta per sessione"
    w2 = MainWindow()
    log.error("errore nella sessione dopo")
    app.processEvents()
    assert aperte() == [], "spento dalle Opzioni"
    for x in (w, w2):
        x._closing = True
        x.close()
    app.processEvents()


if __name__ == "__main__":
    from PyQt6.QtCore import QSettings
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    with tempfile.TemporaryDirectory() as work:     # mai le impostazioni vere
        QSettings.setPath(QSettings.Format.NativeFormat, QSettings.Scope.UserScope, work)
        test_embed(work)
        test_bot_e_testo(work)
        test_invia()
        test_proposta(app)
    print("OK")
