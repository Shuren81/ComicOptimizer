"""Lettura e scrittura del ComicInfo.xml e pulizia dei testi. Nessuna dipendenza dall'interfaccia."""
import io
import os
import re
import shutil
import tempfile
import xml.etree.ElementTree as ET
import zipfile

from .logsetup import log
from .utils import get_natural_sort_key, is_page_file, riprova, scrivibile

LINGUE = {
        "italiano": "it", "italian": "it", "ita": "it",
        "inglese": "en", "english": "en", "eng": "en",
        "francese": "fr", "french": "fr", "fra": "fr", "fre": "fr", "français": "fr", "francais": "fr",
        "spagnolo": "es", "spanish": "es", "spa": "es", "español": "es", "espanol": "es",
        "tedesco": "de", "german": "de", "deu": "de", "ger": "de", "deutsch": "de",
        "portoghese": "pt", "portuguese": "pt", "por": "pt", "português": "pt", "portugues": "pt",
        "giapponese": "ja", "japanese": "ja", "jpn": "ja",
        "cinese": "zh", "chinese": "zh",
        "coreano": "ko", "korean": "ko",
        "russo": "ru", "russian": "ru",
        "olandese": "nl", "dutch": "nl",
        "polacco": "pl", "polish": "pl",
        "svedese": "sv", "swedish": "sv",
        "turco": "tr", "turkish": "tr",
        "arabo": "ar", "arabic": "ar",
        "greco": "el", "greek": "el",
        "ceco": "cs", "czech": "cs",
        "ungherese": "hu", "hungarian": "hu",
}

ROMANI_MINUSCOLI = re.compile(r"^(?=[ivx]{2,}$)x{0,3}(?:ix|iv|v?i{0,3})$")
CAMPI_NON_TESTO = {"Year", "LanguageISO", "Number", "Count", "GTIN", "Manga"}
# I campi della finestra Info e rinomina
CAMPI = ("Title", "Series", "Volume", "Writer", "Penciller", "Publisher", "Format", "StoryArc",
         "Characters", "Teams", "Year", "LanguageISO", "Number", "Count", "GTIN", "Summary", "Manga")
# ordine dello schema ComicInfo (alcuni programmi lo vogliono); gli elementi sconosciuti vanno in fondo
CI_ORDER = ("Title", "Series", "Number", "Count", "Volume", "AlternateSeries", "AlternateNumber",
            "AlternateCount", "Summary", "Notes", "Year", "Month", "Day", "Writer", "Penciller",
            "Inker", "Colorist", "Letterer", "CoverArtist", "Editor", "Translator", "Publisher",
            "Imprint", "Genre", "Tags", "Web", "PageCount", "LanguageISO", "Format",
            "BlackAndWhite", "Manga", "Characters", "Teams", "Locations", "ScanInformation",
            "StoryArc", "SeriesGroup", "AgeRating", "Pages", "CommunityRating", "MainCharacterOrTeam",
            "Review", "GTIN")
# Non ammessi in XML: scritti nel file lo renderebbero illeggibile
CARATTERI_VIETATI_XML = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]")


def normalizza_lingua(testo):
    t = testo.strip().lower()
    if t in LINGUE:
        return LINGUE[t]
    m = re.fullmatch(r"([a-z]{2,3})(?:-([a-z]{2}))?", t)
    if m:
        return m.group(1) + ("-" + m.group(2).upper() if m.group(2) else "")
    return None


def formatta_parola(parola):
    if not parola.islower():
        return parola
    return "-".join(formatta_parte(parte) for parte in parola.split("-"))


def formatta_parte(parte):
    if ROMANI_MINUSCOLI.match(parte.strip("()[].,:;!?'\"")):
        return parte.upper()
    return re.sub(r"[^\W\d_]", lambda m: m.group().upper(), parte, count=1)


def formatta_testo_intelligente(testo, normalizza_maiuscole=False):
    # tutto maiuscolo: si normalizza un titolo "urlato" (una parola di 4+ lettere: BATMAN AND ROBIN, X-MEN);
    # le sigle restano come sono: "DC K.O.", "JSA", e quelle coi punti (S.H.I.E.L.D.) anche in un titolo lungo
    if normalizza_maiuscole and testo.isupper() and any(
            len(re.sub(r"\W", "", p)) > 3 for p in testo.split() if "." not in p.strip(".")):
        testo = " ".join(p if "." in p.strip(".") else p.lower() for p in testo.split())
    return " ".join(formatta_parola(p) for p in testo.split())


def ordina_campi(radice):
    ordine = {t: i for i, t in enumerate(CI_ORDER)}
    radice[:] = sorted(radice, key=lambda e: ordine.get(e.tag, len(ordine)))


def cerca(testo, schema):
    """Cerca con i jolly ? e *; il resto del testo vale alla lettera."""
    modello = "".join("." if c == "?" else ".*?" if c == "*" else re.escape(c) for c in schema)
    return re.search(modello, testo)


def estrai_dal_nome(nome, dopo, fino):
    """Il pezzo di nome tra "dopo" e "fino", None se non si trova. "_" vale come spazio."""
    nome = nome.replace("_", " ")
    dopo, fino = dopo.replace("_", " "), fino.replace("_", " ")
    if dopo:
        trovato = cerca(nome, dopo)
        if trovato is None:
            return None
        nome = nome[trovato.end():]
    if fino:
        trovato = cerca(nome, fino)
        if trovato is None:
            return None
        nome = nome[:trovato.start()]
    return formatta_testo_intelligente(nome.strip(), normalizza_maiuscole=True)


def nome_da_schema(schema, valori, cifre):
    """Il nome di file (senza estensione) che esce dallo schema con questi valori."""
    def valore(campo, predefinito=""):
        return formatta_testo_intelligente(valori.get(campo) or predefinito)

    numero = valori.get("Number", "") or ""
    if numero.isdigit():
        numero = numero.zfill(cifre)
    sostituzioni = {campo: valore(campo) for campo in CAMPI if campo not in ("Summary", "Manga")}
    sostituzioni.update(Number=numero, LanguageISO=valori.get("LanguageISO", "") or "")
    nome = schema
    for campo, testo in sostituzioni.items():
        if not testo and f"<{campo}>" in nome:      # campo vuoto: via anche il suo " - "
            nome = togli_tag_schema(nome, campo)
    for campo, testo in sostituzioni.items():
        nome = nome.replace(f"<{campo}>", testo)
    # Le barre separano due parole: toglierle e basta le attaccherebbe
    nome = re.sub(r"[\\/]", "-", nome)
    nome = nome.replace(":", " - ")
    nome = re.sub(r'[*?"<>|]', "", nome)
    return re.sub(r"\s+", " ", nome).strip().rstrip(". ")     # Windows non accetta il punto finale


def togli_maiuscole(campo, testo):
    if campo in CAMPI_NON_TESTO or not testo.isupper():
        return testo
    if campo == "Summary":
        return testo.capitalize()
    return formatta_testo_intelligente(testo, normalizza_maiuscole=True)


def togli_tag_schema(schema, campo):
    # Va via anche il separatore del tag, altrimenti "<A> - <B> - <C>" diventerebbe "<A> -  - <C>"
    schema = re.sub(rf"#?<{campo}>\s*[-–_.,]*\s*", "", schema)
    schema = re.sub(r"\(\s*\)|\[\s*\]", "", schema)
    return re.sub(r" {2,}", " ", schema).strip(" -–_.,")


def pulisci_numero(testo):
    if not testo:
        return ""
    t = str(testo).strip()
    if t.isdigit():
        return str(int(t))
    return t


def trova_nome_xml(z):
    return next(
            (n for n in z.namelist() if os.path.basename(n).lower() == "comicinfo.xml"),
            None,
    )


def leggi_radice(percorso):
    with zipfile.ZipFile(percorso) as z:
        nome_xml = trova_nome_xml(z)
        if nome_xml is None:
            return None
        return ET.fromstring(z.read(nome_xml))


def estensione_immagine(dati):
    if dati[:8] == b"\x89PNG\r\n\x1a\n":
        return ".png"
    if dati[:4] == b"RIFF" and dati[8:12] == b"WEBP":
        return ".webp"
    if dati[:4] == b"GIF8":
        return ".gif"
    return ".jpg"


# "0 " viene prima dei nomi delle pagine (000.jpg, 0000_…, lettere) in ogni ordine usato dai lettori
_NOSTRE_COPERTINE = re.compile(r"0 \d{3}_copertina\.\w+")


def _copertina_webp(dati):
    """La copertina in WebP, con la qualità e il lato massimo delle Opzioni; com'è se lo è già o non si converte."""
    from PIL import Image
    from .config import opzione
    from .images import _to_saveable_rgb, dritta, webp_quality
    if estensione_immagine(dati) == ".webp":
        return dati
    try:
        with Image.open(io.BytesIO(dati)) as img:
            rgb = _to_saveable_rgb(dritta(img))       # può essere la stessa `img`: si usa prima di chiuderla
            lato, uscita = opzione("webp/lato", 0), io.BytesIO()
            if lato:
                rgb.thumbnail((lato, lato), Image.Resampling.LANCZOS)
            rgb.save(uscita, "WEBP", quality=webp_quality(), method=4)
        return uscita.getvalue()
    except Exception as e:                            # il fumetto risulterà da riconvertire
        log.warning(f"Copertina non convertita in WebP: {e}")
        return dati


def scrivi_cbz(percorso, valori, avanzamento=None, copertine=(), principale=False):
    """Scrive le info nel ComicInfo.xml del CBZ. `copertine` (byte di immagini) si aggiungono dopo la prima
    pagina, o davanti a tutte con `principale`: la vecchia copertina resta, subito dopo."""
    with scrivibile(percorso):                        # Windows: un CBZ di sola lettura si rinomina, ma non si scrive
        if copertine:
            # diversi MB in coda: interrotti a metà il CBZ non si aprirebbe più. Si lavora su una copia, verificata
            percorso = os.path.realpath(percorso)
            from .cbz import cbz_status, scelto_jpg       # qui: cbz importa questo modulo
            if cbz_status(percorso) == 3 and not scelto_jpg(percorso):    # fumetto in WebP: anche le copertine
                copertine = [_copertina_webp(c) for c in copertine]
            maniglia, copia = tempfile.mkstemp(".tmp", "copertine_", os.path.dirname(percorso))
            os.close(maniglia)
            try:
                shutil.copy2(percorso, copia)
                _scrivi_in_coda(copia, valori, avanzamento, copertine, principale)
                with zipfile.ZipFile(copia) as z:
                    if z.testzip():
                        raise zipfile.BadZipFile(f"copia rovinata: {z.testzip()}")
                riprova(os.replace, copia, percorso)
            except BaseException:
                os.remove(copia)
                raise
        else:
            riprova(_scrivi_in_coda, percorso, valori, avanzamento)


def _scrivi_in_coda(percorso, valori, avanzamento=None, copertine=(), principale=False):
    radice = leggi_radice(percorso)
    if radice is None:
        radice = ET.Element("ComicInfo")
    if copertine:
        conta = radice.find("PageCount")
        if conta is not None and (conta.text or "").isdigit():
            conta.text = str(int(conta.text) + len(copertine))
        pagine = radice.find("Pages")
        if pagine is not None:                        # gli indici delle pagine ora sono spostati
            radice.remove(pagine)
    for campo, testo in valori.items():
        if campo == "Number" and testo:
            testo = pulisci_numero(testo)
        testo = CARATTERI_VIETATI_XML.sub("", testo)
        elemento = radice.find(campo)
        if testo:
            if elemento is None:
                elemento = ET.SubElement(radice, campo)
            elemento.text = testo
        elif elemento is not None:
            radice.remove(elemento)

    ordina_campi(radice)
    xml_bytes = ET.tostring(radice, encoding="utf-8", xml_declaration=True)
    dimensione_iniziale = os.path.getsize(percorso)
    try:
        with zipfile.ZipFile(percorso, "a") as z:
            nome_xml = trova_nome_xml(z)
            dimensione_dati = sum(v.file_size for v in z.infolist())
            if nome_xml is not None:
                z.filelist = [v for v in z.filelist if v.filename != nome_xml]
                del z.NameToInfo[nome_xml]
            # Riscrivere le immagini è il grosso del tempo: l'XML e il nuovo indice vanno in coda.
            # Partire dalla fine, non dal vecchio indice, lascia il file leggibile se si interrompe.
            # shortcut: lo spazio del vecchio XML e indice non si recupera (circa 8 KB a salvataggio), ricomprimere se mai pesasse
            z.start_dir = dimensione_iniziale
            z.writestr(nome_xml or "ComicInfo.xml", xml_bytes, compress_type=zipfile.ZIP_DEFLATED)
            if copertine:
                if z.comment.startswith(b"ComicOptimizer") and b"webp" in z.comment \
                        and any(estensione_immagine(c) != ".webp" for c in copertine):   # non convertita: da rifare
                    z.comment = b""
                # cambiano nome (riscritte in coda) solo la prima pagina, se resta davanti, e le copertine già aggiunte
                pagine = sorted(filter(is_page_file, z.namelist()), key=get_natural_sort_key)
                davanti = [] if principale else pagine[:1]
                spostate = davanti + [p for p in pagine if _NOSTRE_COPERTINE.fullmatch(p) and p not in davanti]
                vecchie = [(z.read(p), os.path.splitext(p)[1]) for p in spostate]
                nuove = [(c, estensione_immagine(c)) for c in copertine]
                z.filelist = [v for v in z.filelist if v.filename not in spostate]
                for p in spostate:
                    del z.NameToInfo[p]
                for n, (dati, est) in enumerate(vecchie[:len(davanti)] + nuove + vecchie[len(davanti):], 1):
                    z.writestr(f"0 {n:03d}_copertina{est}", dati)
    except Exception:
        os.truncate(percorso, dimensione_iniziale)
        raise
    if avanzamento:
        avanzamento(dimensione_dati)


# nomi che dicono solo volume e capitolo ("Vol 03", "Ch.12 - Titolo"): la serie è la cartella sopra
# (Suwayomi scarica in <sorgente>/<serie>/<capitolo>, col gruppo di traduzione davanti: "TCB_Chapter 12")
_SOLO_NUMERI = re.compile(
    r"^\s*(?:(?:vol(?:ume)?|tome|tomo|v)\.?\s*(\d+(?:\.\d+)?))?[\s,._-]*"
    r"(?:(?:ch(?:apter)?|cap(?:itolo)?|ep(?:isode|isodio)?|c|#)\.?\s*(\d+(?:\.\d+)?))?"
    r"\s*(?:[-:–]\s*(.+?))?\s*$", re.I)


def dalla_cartella(percorso):
    """{Series, Number, Volume, Title} se il nome ha solo volume e capitolo; {} se no."""
    serie = os.path.basename(os.path.dirname(os.path.abspath(percorso)))
    nome = os.path.splitext(os.path.basename(percorso))[0] if os.path.isfile(percorso) \
        else os.path.basename(os.path.normpath(percorso))
    for prova in (nome, nome.split("_", 1)[-1]):
        m = _SOLO_NUMERI.match(prova)
        if serie and m and (m.group(1) or m.group(2)):
            vol, cap, titolo = m.groups()
            valori = {"Series": serie, "Number": pulisci_numero(cap or vol), "Volume": vol if cap else "", "Title": titolo or ""}
            return {k: v for k, v in valori.items() if v}
    return {}
