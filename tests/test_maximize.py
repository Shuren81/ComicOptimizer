"""Finestra massimizzata: griglia e banner usano tutta la larghezza (schermo finto 2000×1100). Uso:

    venv/bin/python tests/test_maximize.py
"""
import ctypes
import json
import os
import sys
import tempfile
import zipfile
from ctypes import wintypes

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

work = tempfile.mkdtemp()
os.environ["XDG_CONFIG_HOME"] = os.path.join(work, "cfg")   # chiudendo, la finestra ricorda se era massimizzata
cfg = os.path.join(work, "screen.json")
json.dump({"screens": [{"name": "s", "x": 0, "y": 0, "width": 2000, "height": 1100,
                        "logicalDpi": 96, "logicalBaseDpi": 96, "dpr": 1}]}, open(cfg, "w"))
os.chdir(work)                         # percorso relativo: Qt divide le opzioni ai «:», e su Windows c'è «C:»
os.environ["QT_QPA_PLATFORM"] = "offscreen:configfile=screen.json"

from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication

app = QApplication([])
import comicoptimizer.main_window as mw

paths = []
for i in range(21):
    p = os.path.join(work, f"F {i}.cbz")
    with zipfile.ZipFile(p, "w") as z:
        z.writestr("1.png", b"x")
    paths.append((p, 1))
w = mw.MainWindow()
w.show()
w.import_files(paths)
QTest.qWait(100)
normal_w = w.width()
assert w._grid_cols == 8 and w.minimumWidth() == w.maximumWidth() == normal_w

# Windows: al comando «Massimizza» i limiti spariscono prima che la finestra si ingrandisca
msg = wintypes.MSG()
msg.message, msg.wParam = 0x0112, 0xF032          # doppio clic sulla barra del titolo
assert w.nativeEvent(b"windows_generic_MSG", ctypes.addressof(msg)) == (False, 0)
assert w.minimumWidth() == 0 and w.maximumWidth() == w.maximumHeight() == 16777215
w.refresh_grid()
QTest.qWait(100)

# massimizzata: più colonne, banner più largo, niente larghezza fissa
w.showMaximized()
QTest.qWait(300)
m = w.centralWidget().layout().contentsMargins()
assert w.isMaximized() and w.width() > normal_w
assert w._grid_cols == w._cols_fit(w.width(), 50) and w._grid_cols > 8, (w._grid_cols, w.width())
assert w.grid_l.itemAtPosition(0, w._grid_cols - 1) is not None       # la prima fila è piena
assert w.title_lbl.pixmap().width() == min(w.width() - m.left() - m.right(), 2000)
assert w.grid_w.width() <= w.scroll.viewport().width()                # tutte le card visibili
first, last = w.grid_l.itemAtPosition(0, 0).widget(), w.grid_l.itemAtPosition(0, w._grid_cols - 1).widget()
left, right = first.geometry().left(), w.grid_w.width() - last.geometry().right()
assert abs(left - right) <= 20, (left, right)                         # griglia centrata

# di nuovo normale: torna la larghezza calcolata
w.showNormal()
QTest.qWait(300)
assert not w.isMaximized() and w._grid_cols == 8 and w.width() == normal_w
assert w.minimumWidth() == w.maximumWidth()

# chiusa massimizzata: la prossima volta si riapre così (app.py), e dalla notifica non si rimpicciolisce
from comicoptimizer.config import opzione
for grande in (True, False):
    w.showMaximized() if grande else w.showNormal()
    QTest.qWait(100)
    w._riapri()
    assert w.isMaximized() == grande
    w.chk_keep_log.setChecked(True)               # il log non è di questa prova
    w.close()
    assert opzione("finestra/massimizzata", not grande) == grande
    w = mw.MainWindow()
w.showMaximized()                                 # già alla prima apertura: niente larghezza fissa
QTest.qWait(300)
assert w.isMaximized() and w.width() > normal_w and w.minimumWidth() == 0, (w.isMaximized(), w.width(), w.minimumWidth())
w.showNormal()
QTest.qWait(300)
assert w.width() == normal_w, (w.width(), normal_w)
w._closing = True
print("TUTTO OK")
