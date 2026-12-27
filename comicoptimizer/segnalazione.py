"""Invio del log allo sviluppatore, solo se l'utente preme Invia.

Parte verso un bot Telegram dello sviluppatore (l'utente non ha bisogno di Telegram). Token e chat del bot
li incorpora la build (tools/embed_bot.py, dai secret REPORT_BOT_TOKEN e REPORT_CHAT_ID) in _bot_data.py,
mascherati; quel file non è nel repository. Senza, l'invio non si propone. Nel log la cartella personale
diventa ~ (dentro c'è il nome utente).
"""

import base64
import json
import os
import platform
import re
import time
import urllib.error
import urllib.request
import uuid
from html import escape

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QCheckBox, QDialog, QHBoxLayout, QLabel, QMessageBox, QPlainTextEdit, QPushButton,
                             QVBoxLayout)

from .config import APP_VERSION, SETTINGS
from .lingua import tr
from .logsetup import LOG_PATH, log
from .ricerca import contesto_ssl
from .style import set_variant

TELEGRAM_URL = "https://api.telegram.org/bot{token}/sendDocument"
MAX_LOG = 1_500_000                                   # le ultime righe bastano; Telegram accetta fino a 50 MB


def _bot():
    """(token, chat id) incorporati nella build, o ("", "")."""
    try:
        from . import _bot_data as d                  # generato dalla build, mai nel repository
        maschera, blob = base64.b64decode(d.E), base64.b64decode(d.F)
        return bytes(b ^ m for b, m in zip(blob, maschera)).decode("ascii"), str(d.G)
    except Exception:
        return "", ""


def puo_inviare():
    return all(_bot())


def _senza_home(testo):
    casa = os.path.expanduser("~")
    if len(casa) <= 1:
        return testo
    testo = testo.replace(casa, "~").replace(casa.replace("\\", "/"), "~")
    # Linux: i dischi esterni stanno in /media/<utente>/… o /run/media/<utente>/…
    return re.sub(rf"/media/{re.escape(os.path.basename(casa))}(?![\w.-])", "/media/~", testo)


def testo_da_inviare(nota=""):
    """Quello che parte, esattamente: versione, sistema, la nota dell'utente e il log."""
    try:
        with open(LOG_PATH, "rb") as f:
            dati = f.read()
        if len(dati) < MAX_LOG and os.path.exists(LOG_PATH + ".1"):   # appena ruotato: il resto è nella copia
            with open(LOG_PATH + ".1", "rb") as f:
                dati = f.read() + dati
        righe = dati[-MAX_LOG:].decode("utf-8", "replace")
    except OSError as e:
        righe = f"(log non leggibile: {e})"
    testa = [f"ComicOptimizer {APP_VERSION} - {platform.platform()} - Python {platform.python_version()}"]
    if nota.strip():
        testa += ["", "Nota dell'utente:", nota.strip()]
    return _senza_home("\n".join(testa) + "\n\n" + righe)


def invia(testo):
    """Manda il testo come file. Solleva RuntimeError se non arriva (mai con il token nel messaggio)."""
    token, chat = _bot()
    confine = uuid.uuid4().hex
    # data e ora di chi invia, le stesse delle righe del log: in ordine di nome sono in ordine di tempo
    nome_file = f"ComicOptimizer_{time.strftime('%Y-%m-%d_%H-%M-%S')}_v{APP_VERSION}.log"
    parti = []
    for nome, valore in (("chat_id", chat), ("caption", f"ComicOptimizer {APP_VERSION}: log")):
        parti.append(f'--{confine}\r\nContent-Disposition: form-data; name="{nome}"\r\n\r\n{valore}\r\n'.encode())
    parti.append(f'--{confine}\r\nContent-Disposition: form-data; name="document"; filename="{nome_file}"\r\n'
                 f'Content-Type: text/plain; charset=utf-8\r\n\r\n'.encode() + testo.encode("utf-8") + b"\r\n")
    parti.append(f"--{confine}--\r\n".encode())
    richiesta = urllib.request.Request(TELEGRAM_URL.format(token=token), data=b"".join(parti),
                                       headers={"Content-Type": f"multipart/form-data; boundary={confine}"})
    # il token sta nell'indirizzo, che urllib ripete nelle sue eccezioni: si riporta solo il tipo d'errore
    try:
        with urllib.request.urlopen(richiesta, timeout=30, context=contesto_ssl()) as r:
            ok = json.loads(r.read()).get("ok")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}") from None
    except (OSError, ValueError) as e:
        raise RuntimeError(type(e).__name__) from None
    if not ok:
        raise RuntimeError("Telegram: ok = false")


class InviaLog(QDialog):
    """Chiede se mandare il log, mostra cosa parte, lascia scrivere una nota. Non modale.
    `errore`: la riga che l'ha fatta comparire (vuota se aperta a mano dalla finestra del log)."""

    def __init__(self, parent=None, errore=""):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setWindowTitle(tr("Invia il log allo sviluppatore"))
        self.resize(620, 420)
        l = QVBoxLayout(self)
        testo = QLabel((tr("Si è verificato un errore:") + f"<br><i>{escape(errore[:300])}</i><br><br>" if errore else "")
                       + tr("Vuoi mandare il log allo sviluppatore, per aiutarlo a correggerlo? Contiene i nomi "
                            "dei fumetti e delle cartelle usati, non i fumetti; la tua cartella personale diventa "
                            "~. Parte solo se premi Invia."))
        testo.setTextFormat(Qt.TextFormat.RichText)
        testo.setWordWrap(True)
        l.addWidget(testo)
        self.nota = QPlainTextEdit()
        self.nota.setPlaceholderText(tr("Cosa stavi facendo? (facoltativo)"))
        self.nota.setMaximumHeight(90)
        l.addWidget(self.nota)
        self.anteprima = QPlainTextEdit()
        self.anteprima.setReadOnly(True)
        self.anteprima.hide()
        l.addWidget(self.anteprima, 1)
        self.non_chiedere = QCheckBox(tr("Non propormelo più (si riattiva nelle Opzioni)"))
        self.non_chiedere.setVisible(bool(errore))
        l.addWidget(self.non_chiedere)
        riga = QHBoxLayout()
        mostra = QPushButton(tr("Mostra cosa invio"))
        mostra.setAutoDefault(False)
        mostra.clicked.connect(self._mostra)
        riga.addWidget(mostra)
        riga.addStretch()
        self.b_invia = QPushButton(tr("Invia"))
        set_variant(self.b_invia, "success")
        self.b_invia.clicked.connect(self._invia)
        no = QPushButton(tr("Non ora"))
        no.setAutoDefault(False)
        no.clicked.connect(self.reject)
        riga.addWidget(self.b_invia)
        riga.addWidget(no)
        l.addLayout(riga)

    def _mostra(self):
        self.anteprima.setPlainText(testo_da_inviare(self.nota.toPlainText()))
        self.anteprima.show()

    def done(self, esito):
        if self.non_chiedere.isChecked():
            from PyQt6.QtCore import QSettings
            QSettings(*SETTINGS).setValue("log/proponi_invio", False)
        super().done(esito)

    def _invia(self):
        from .metadata_dialog import in_background   # qui: metadata_dialog importa i dialoghi
        testo = testo_da_inviare(self.nota.toPlainText())
        self.b_invia.setEnabled(False)
        self.b_invia.setText(tr("Invio…"))
        finestra = self.parentWidget()

        def fine(_esito, errore):
            if errore:
                log.warning(f"Log non inviato: {errore}")
                QMessageBox.warning(finestra, tr("Invia il log allo sviluppatore"),
                                    tr("Il log non è partito ({errore}). Controlla la connessione e riprova "
                                       "dalla finestra del log.", errore=errore))
            else:
                log.info("Log inviato allo sviluppatore")
                QMessageBox.information(finestra, tr("Invia il log allo sviluppatore"), tr("Inviato, grazie!"))
        self.hide()
        in_background(finestra, lambda: invia(testo), fine)
        self.accept()
