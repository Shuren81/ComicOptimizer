"""Controlli su scrittura del ComicInfo e pulizia dei testi, senza finestre: python3 -m unittest"""
import io
import os
import tempfile
import sys
import unittest
import zipfile
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from comicoptimizer import comicinfo, ricerca


class TestScrittura(unittest.TestCase):

    def setUp(self):
        cartella = tempfile.TemporaryDirectory()
        self.addCleanup(cartella.cleanup)
        self.percorso = os.path.join(cartella.name, "prova.cbz")

    def crea(self, xml=None):
        with zipfile.ZipFile(self.percorso, "w") as z:
            z.writestr("001.webp", b"immagine")
            if xml is not None:
                z.writestr("ComicInfo.xml", xml)

    def test_copertina_prima_pagina(self):
        self.crea("<ComicInfo><PageCount>1</PageCount><Pages><Page Image=\"0\"/></Pages></ComicInfo>")
        png = b"\x89PNG\r\n\x1a\n" + b"x" * 10
        comicinfo.scrivi_cbz(self.percorso, {}, copertine=[png], principale=True)
        with zipfile.ZipFile(self.percorso) as z:
            pagine = sorted(n for n in z.namelist() if n != "ComicInfo.xml")
            self.assertEqual(pagine, ["0 001_copertina.png", "001.webp"])
            self.assertEqual(z.read("0 001_copertina.png"), png)
        radice = comicinfo.leggi_radice(self.percorso)
        self.assertEqual(radice.findtext("PageCount"), "2")
        self.assertIsNone(radice.find("Pages"), "indici delle pagine spostati: via")

    def test_copertine_da_pagina_due(self):
        """Secondarie: dopo la prima pagina. Aggiunte in più volte, e poi una principale: l'ordine resta giusto."""
        for prima, seconda in (("000.jpg", "001.jpg"), ("00-01.jpg", "00-02.jpg"), ("cover.jpg", "p01.jpg"),
                               ("Serie/0000_1.jpg", "Serie/0000_2.jpg")):
            with zipfile.ZipFile(self.percorso, "w") as z:
                z.writestr(prima, b"P1")
                z.writestr(seconda, b"P2")
                z.writestr("ComicInfo.xml", "<ComicInfo><PageCount>2</PageCount></ComicInfo>")

            def pagine():
                with zipfile.ZipFile(self.percorso) as z:
                    self.assertIsNone(z.testzip())
                    nomi = [n for n in z.namelist() if n != "ComicInfo.xml"]
                    self.assertEqual(sorted(nomi), sorted(nomi, key=comicinfo.get_natural_sort_key))
                    return [z.read(n) for n in sorted(nomi)]

            comicinfo.scrivi_cbz(self.percorso, {}, copertine=[b"A", b"B"])
            self.assertEqual(pagine(), [b"P1", b"A", b"B", b"P2"], prima)
            comicinfo.scrivi_cbz(self.percorso, {}, copertine=[b"C"])
            self.assertEqual(pagine(), [b"P1", b"C", b"A", b"B", b"P2"], prima)
            comicinfo.scrivi_cbz(self.percorso, {}, copertine=[b"M", b"N"], principale=True)
            self.assertEqual(pagine(), [b"M", b"N", b"P1", b"C", b"A", b"B", b"P2"], prima)
            self.assertEqual(comicinfo.leggi_radice(self.percorso).findtext("PageCount"), "7")

    def test_copertine_interrotte_a_meta(self):
        """Programma ucciso mentre scrive le copertine: il fumetto resta quello di prima, byte per byte."""
        self.crea("<ComicInfo/>")
        with open(self.percorso, "rb") as f:
            prima = f.read()
        vero, visti = zipfile.ZipFile.writestr, []

        def scrive(z, nome, *a, **kw):
            vero(z, nome, *a, **kw)
            if "copertina" in getattr(nome, "filename", nome):
                with open(self.percorso, "rb") as f:   # quello che resterebbe sul disco spegnendo adesso
                    visti.append(f.read() == prima)
                if len(visti) == 2:
                    raise KeyboardInterrupt
        with mock.patch.object(zipfile.ZipFile, "writestr", scrive), self.assertRaises(KeyboardInterrupt):
            comicinfo.scrivi_cbz(self.percorso, {}, copertine=[b"A" * 90000, b"B" * 90000])
        self.assertEqual(visti, [True, True])
        with open(self.percorso, "rb") as f:
            self.assertEqual(f.read(), prima)
        self.assertEqual(os.listdir(os.path.dirname(self.percorso)), ["prova.cbz"], "la copia non resta in giro")

    def test_copertine_in_un_fumetto_webp(self):
        """In un fumetto WebP le copertine diventano WebP (e resta «convertito»), in uno JPG restano come sono;
        quella che non si converte resta com'è e il fumetto torna da convertire."""
        from PIL import Image
        from comicoptimizer import config
        from comicoptimizer.cbz import cbz_status, scelto_jpg
        b = io.BytesIO()
        Image.new("RGB", (400, 600), (200, 30, 40)).save(b, "JPEG")
        jpg, rotta = b.getvalue(), b"\xff\xd8\xff" + b"x" * 10
        marca = b"ComicOptimizer 4.5.0 %s q=85 lato=0 grigi=0"
        self.addCleanup(config.SOSTITUZIONI.pop, "webp/lato", None)
        config.SOSTITUZIONI["webp/lato"] = 300
        for commento, copertina, stato, formato in ((marca % b"webp", jpg, 3, "WEBP"), (b"", jpg, 3, "WEBP"),
                                                    (marca % b"jpg", jpg, 3, "JPEG"), (marca % b"webp", rotta, 1, None)):
            self.crea()
            with zipfile.ZipFile(self.percorso, "a") as z:
                z.comment = commento
            self.assertEqual(cbz_status(self.percorso), 3)
            comicinfo.scrivi_cbz(self.percorso, {}, copertine=[copertina])
            self.assertEqual(cbz_status(self.percorso), stato, (commento, formato))
            with zipfile.ZipFile(self.percorso) as z:
                nome = next(n for n in z.namelist() if n.startswith("0 002"))
                if not formato:
                    self.assertEqual(z.read(nome), rotta)
                    continue
                with Image.open(io.BytesIO(z.read(nome))) as img:
                    self.assertEqual((img.format, max(img.size)), (formato, 300 if formato == "WEBP" else 600))
                self.assertTrue(nome.endswith(".webp" if formato == "WEBP" else ".jpg"))
            self.assertEqual(scelto_jpg(self.percorso), formato == "JPEG")

    def test_comicvine_copertine_alternative(self):
        albo = {"associated_images": [{"original_url": "http://c/a.jpg"}, {"original_url": None}, {"original_url": "http://c/a.jpg"}]}
        risultato = {"grezzo": {"api_detail_url": "http://c/albo"}}
        with mock.patch.object(ricerca, "richiesta_json", return_value={"status_code": 1, "results": albo}):
            ricerca.cv_dettagli("finta", risultato)
        self.assertEqual(risultato["alternative"], ["http://c/a.jpg"])
        # dalla collana il Volume (anno d'inizio); il Count no: ComicVine non dice se la serie è finita
        albo["volume"] = {"api_detail_url": "http://c/collana"}
        collana = {"start_year": "2025", "count_of_issues": 9, "publisher": {"name": "Image"}}
        with mock.patch.object(ricerca, "richiesta_json", side_effect=[{"status_code": 1, "results": r} for r in (albo, collana)]):
            campi = ricerca.cv_dettagli("finta", risultato)
        self.assertEqual((campi["Volume"], campi.get("Count"), campi["Publisher"]), ("2025", None, "Image"))

    def test_sola_lettura_su_windows(self):
        from comicoptimizer import utils
        from PIL import Image
        uscita = io.BytesIO()
        Image.new("RGB", (30, 45)).save(uscita, "JPEG")
        for copertine in ((), [uscita.getvalue()]):
            self.crea()
            os.chmod(self.percorso, 0o444)
            with mock.patch.object(utils, "IS_WIN", True):
                comicinfo.scrivi_cbz(self.percorso, {"Series": "Saga"}, copertine=copertine)
            self.assertEqual(comicinfo.leggi_radice(self.percorso).findtext("Series"), "Saga")

    def test_conserva_immagini_e_tag_non_gestiti(self):
        self.crea("<ComicInfo><Series>Vecchia</Series><Notes>tienimi</Notes></ComicInfo>")
        comicinfo.scrivi_cbz(self.percorso, {"Series": "Nuova"})
        radice = comicinfo.leggi_radice(self.percorso)
        self.assertEqual(radice.findtext("Series"), "Nuova")
        self.assertEqual(radice.findtext("Notes"), "tienimi")
        with zipfile.ZipFile(self.percorso) as z:
            self.assertEqual(z.read("001.webp"), b"immagine")
            self.assertEqual(z.namelist().count("ComicInfo.xml"), 1)

    def test_lascia_le_immagini_dove_sono_e_resta_leggibile_se_interrotto(self):
        self.crea("<ComicInfo><Series>Vecchia</Series></ComicInfo>")
        with open(self.percorso, "rb") as f:
            prima = f.read()
        avanzato = []
        comicinfo.scrivi_cbz(self.percorso, {"Series": "Nuova"}, avanzato.append)
        with open(self.percorso, "rb") as f:
            dopo = f.read()
        self.assertTrue(dopo.startswith(prima))
        self.assertEqual(comicinfo.leggi_radice(self.percorso).findtext("Series"), "Nuova")
        with zipfile.ZipFile(self.percorso) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(sorted(z.namelist()), ["001.webp", "ComicInfo.xml"])
        self.assertEqual(len(avanzato), 1)
        # Interrotto prima dell'ultimo record dello zip: si legge ancora il dato vecchio
        with zipfile.ZipFile(io.BytesIO(dopo[:len(dopo) - 22])) as z:
            self.assertIn(b"Vecchia", z.read("ComicInfo.xml"))

    def test_errore_di_scrittura_ripristina_il_file(self):
        self.crea("<ComicInfo><Series>Vecchia</Series></ComicInfo>")
        with open(self.percorso, "rb") as f:
            prima = f.read()
        with mock.patch.object(zipfile.ZipFile, "writestr", side_effect=OSError("disco pieno")):
            with self.assertRaises(OSError):
                comicinfo.scrivi_cbz(self.percorso, {"Series": "Nuova"})
        with open(self.percorso, "rb") as f:
            self.assertEqual(f.read(), prima)
        self.assertEqual(comicinfo.leggi_radice(self.percorso).findtext("Series"), "Vecchia")

    def test_valore_vuoto_toglie_il_tag(self):
        self.crea("<ComicInfo><Series>Via</Series></ComicInfo>")
        comicinfo.scrivi_cbz(self.percorso, {"Series": ""})
        self.assertIsNone(comicinfo.leggi_radice(self.percorso).find("Series"))

    def test_crea_il_comicinfo_se_manca(self):
        self.crea()
        comicinfo.scrivi_cbz(self.percorso, {"Title": "Nuovo"})
        self.assertEqual(comicinfo.leggi_radice(self.percorso).findtext("Title"), "Nuovo")

    def test_caratteri_di_controllo_non_rompono_il_file(self):
        self.crea("<ComicInfo/>")
        comicinfo.scrivi_cbz(self.percorso, {"Summary": "riga\x0cuno\nriga\x00due"})
        self.assertEqual(comicinfo.leggi_radice(self.percorso).findtext("Summary"), "rigauno\nrigadue")

    def test_errore_lascia_intatto_il_file(self):
        with open(self.percorso, "wb") as f:
            f.write(b"non sono uno zip")
        with self.assertRaises(zipfile.BadZipFile):
            comicinfo.scrivi_cbz(self.percorso, {"Title": "x"})
        with open(self.percorso, "rb") as f:
            self.assertEqual(f.read(), b"non sono uno zip")


class TestTesti(unittest.TestCase):

    def test_maiuscole_e_numeri_romani(self):
        casi = {
                "DYLAN DOG": "Dylan Dog", "ROCKY II": "Rocky II", "CAPITOLO (IV)": "Capitolo (IV)",
                "X-MEN": "X-Men", "Già Corretto": "Già Corretto", "MIX VIVI": "Mix Vivi",
                "DC K.O.": "DC K.O.", "JSA": "JSA", "AGENTS OF S.H.I.E.L.D.": "Agents Of S.H.I.E.L.D.",
        }
        for da, a in casi.items():
            self.assertEqual(comicinfo.togli_maiuscole("Series", da), a)

    def test_maiuscole_summary_e_codici(self):
        self.assertEqual(comicinfo.togli_maiuscole("Summary", "UNA STORIA"), "Una storia")
        self.assertEqual(comicinfo.togli_maiuscole("LanguageISO", "IT"), "IT")

    def test_lingua(self):
        casi = {"Italiano": "it", "ita": "it", "fi": "fi", "it-it": "it-IT", "tha": "tha", "italiano!": None, "x": None, "": None}
        for da, a in casi.items():
            self.assertEqual(comicinfo.normalizza_lingua(da), a)

    def test_togli_tag_schema(self):
        schema = "<Series> - #<Number> - <Title>"
        casi = {
                (schema, "Series"): "#<Number> - <Title>",
                (schema, "Number"): "<Series> - <Title>",
                (schema, "Title"): "<Series> - #<Number>",
                ("<Series> (<Year>) - <Title>", "Year"): "<Series> - <Title>",
                ("<Series> [<Year>]", "Year"): "<Series>",
                ("<Series>_<Title>_<Series>", "Series"): "<Title>",
                ("<Series>", "Series"): "",
        }
        for (da, campo), a in casi.items():
            self.assertEqual(comicinfo.togli_tag_schema(da, campo), a)

    def test_info_conversione(self):
        # le info dei file convertiti seguono le regole dei CBZ: XML sempre leggibile, numero e lingua puliti
        import xml.etree.ElementTree as ET
        from comicoptimizer.cbz import build_comicinfo
        radice = ET.fromstring(build_comicinfo(None, 3, info={"trama": "a\x0bb", "num": "007", "lingua": "it-it"}))
        self.assertEqual((radice.findtext("Summary"), radice.findtext("Number"), radice.findtext("LanguageISO")),
                         ("ab", "7", "it-IT"))

    def test_nome_campi_vuoti(self):
        v = {"Series": "Batwoman", "Year": "2026", "Number": "3", "Title": "Open Season"}
        casi = {
                ("<Series> (<Year>) - <Title>", "Title"): "Batwoman (2026)",
                ("<Series> - #<Number> - <Title>", "Number"): "Batwoman - Open Season",
                ("<Series> - <Number> - <Title>", "Series"): "03 - Open Season",
                ("<Series> (<Year>) - <Title>", "Year"): "Batwoman - Open Season",
                ("<Series> - <Title>", None): "Batwoman - Open Season",
        }
        for (schema, vuoto), atteso in casi.items():
            self.assertEqual(comicinfo.nome_da_schema(schema, {**v, vuoto: ""}, 2), atteso)
        self.assertEqual(comicinfo.nome_da_schema("<Title>", {}, 2), "")


if __name__ == "__main__":
    unittest.main()
