<div align="center">

![ComicOptimizer](comicoptimizer_banner.png)

### 📚 ComicOptimizer v4.8.1

**Das komplette Werkzeug, um deine digitale Comic-Bibliothek zu verwalten, zu reparieren und zu optimieren.**

Kostenlos und Open Source. Keine Werbung, keine Telemetrie: Deine Comics verlassen nie deinen Computer.

<a href="LICENSE"><img alt="GPL-3.0" src="https://img.shields.io/badge/Lizenz-GPL--3.0-7b7ff0"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="Version" src="https://img.shields.io/github/v/release/Shuren81/ComicOptimizer?label=Version&amp;color=2ea879"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="Windows" src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078d4"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="Linux" src="https://img.shields.io/badge/Linux-AppImage-f0b92b?logo=linux&amp;logoColor=white"></a>
<a href="#-macos"><img alt="macOS" src="https://img.shields.io/badge/macOS-Apple%20Silicon%20%7C%20Intel-111111?logo=apple"></a>
<a href="#-hauptfunktionen"><img alt="6 Sprachen" src="https://img.shields.io/badge/Sprachen-6-7a3fc0"></a>

**[Download](#-download)** · [Funktionen](#-hauptfunktionen) · [Screenshots](#screenshots) · [Datenschutz](#️-datenschutz-und-sicherheit) · [Neuigkeiten](#-neuigkeiten)

[English](README.md) · [Italiano](README.it.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · [Français](README.fr.md) · **Deutsch**

</div>

Mit Leidenschaft entwickelt von **Michele** *"Shuren"* **Bancheri**: ComicOptimizer entstand, um unordentliche, große Sammlungen in schlanke, einheitliche Bibliotheken zu verwandeln, bereit für jeden Reader.

<a id="screenshots"></a>

![Bibliothek](docs/schermate/de/libreria.png)

<img src="docs/schermate/de/info.png" alt="Infos und Umbenennen" width="49%"> <img src="docs/schermate/de/lavoro.png" alt="Arbeitsliste" width="49%">

### 🆕 Neuigkeiten

**v4.8: eigene Werte, und Serien mit ihrem Jahr.** In den *Optionen* gibt es bei der Qualität und der langen Seite jetzt neben den fertigen Stufen auch *Eigener Wert*. Die Online-Suche füllt auch *Count* (wie viele Hefte, nur bei abgeschlossenen Serien) und mit ComicVine und ComicsBox *Volume* (das Startjahr der Serie): Mit der neuen Schaltfläche `+Volume` hält `<Publisher>/<Series> (<Volume>)` gleichnamige Serien auseinander. Meldungen mit Dateilisten sind besser lesbar, auch `.cbt`-Dateien und Seiten in JPEG XL (`.jxl`) lassen sich öffnen, und das Fenster öffnet sich maximiert, wenn du es so geschlossen hast.

**v4.7: ein Ordner für Einzelbände.** Mit `<Series> (<Publisher>)` bekam jeder Einzelband einen eigenen Ordner. Unter *Optionen → Bibliotheken* kannst du jetzt *Einzelbände* ausfüllen, zum Beispiel `Einzelbände (<Publisher>)`: Dorthin kommen Comics ohne Nummer, die in ihrer Serie allein sind, beim Einsortieren in Ordner und beim automatischen Verschieben. Kommt der zweite Comic derselben Serie, geht er in einen eigenen Ordner. Leer ändert sich nichts. Und bis zum 6. Januar feiert das Willkommensfenster Neujahr. 🎆

**v4.6: die Suche in *Infos und Umbenennen*.** Die Online-Suche öffnet sich nicht mehr in einem eigenen Fenster: Sie steht an der Stelle der Felder, die Liste der Comics bleibt links und die beiden Cover stehen rechts. Das der Datei ist grün, das gefundene gelb; wenn du es übernimmst und *Als Hauptcover verwenden* einschaltest, wird es grün, und beim alten steht, auf welche Seite es kommt. *Zurück zu den Feldern* schließt nur die Suche. Cover gibt es jetzt auch für PDF, CBR und Ordner: Sie kommen mit *Infos speichern, umwandeln und verschieben ▸* in das neue CBZ. Bibliothek und Werkstatt sind jetzt gleich breit, mit einem Cover mehr pro Reihe. In den *Optionen* legst du fest, ob *Als Hauptcover verwenden* am Anfang an oder aus ist. Wenn eine Quelle als Titel nur die Art des Bandes angibt (*HC*, *TPB*…), kommt sie jetzt in *Format*, und der Titel bleibt leer. Sammelbände (*Vol. 1: …*) bekommen nicht mehr die Nummer eines Einzelhefts.

**v4.5: alternative Cover.** In der Online-Suche blätterst du mit den Pfeilen ◀ ▶ unter dem Cover durch alle, die ComicVine oder Metron zum Heft haben. *Alle nehmen* oder *Ausgewähltes nehmen* fügt sie beim Speichern zum CBZ hinzu: nach der ersten Seite, ab Seite 2, oder davor, wenn du *Als Hauptcover verwenden* einschaltest. Das Cover des Comics bleibt immer erhalten. In einem WebP-Comic werden auch sie zu WebP. Unter den ComicVine-Bildern können auch Innenseiten sein: Schau sie dir an, bevor du alle nimmst.

**v4.4: Suche nach ISBN.** Gib die ISBN eines Bandes in das Suchfeld ein oder füge sie ein (10 oder 13 Ziffern, mit oder ohne Bindestriche), egal welche Quelle gewählt ist: Serie, Titel, Verlag, Jahr und Autoren kommen aus SBN, dem Katalog der italienischen Bibliotheken, und die Nummer aus den bereits gespeicherten ComicsBox-Seiten, wenn das Heft dabei ist. Die ISBN steht im neuen Feld *GTIN*. Das gilt für in Italien erschienene Bände; Kioskhefte haben keine ISBN. Auch die Umwandlung in Graustufen und der EPUB-Export sind viel schneller. Bei ComicsBox kannst du auch den Link eines Autors einfügen (`comicsbox.it/autore/…`): Die Suche listet alle erfassten Werke mit Verlag und Datum auf. Oder drücke *Autor suchen…* und gib den Namen ein: Das geht bei ComicsBox, ComicVine, Metron, AniList, MangaDex und Manga Passion; sind die Werke Serien, wählst du danach das Heft. Um nur die CBR-Dateien zu bearbeiten, wähle in der Bibliothek den Filter *Nur CBR* (er gilt für den geöffneten Ordner und seine Unterordner) oder drücke *CBR auswählen* in der Arbeitsliste; während der Arbeit zeigt das Programm, bei welchem Comic es ist, zum Beispiel [3/120]. Wo es keinen Papierkorb gibt, etwa auf Netzlaufwerken (NAS), können Duplikate in einen Ordner *TRASH* in der Bibliothek verschoben werden, den das Programm nicht mehr prüft: Du leerst ihn, wann du willst. Dort kannst du sie auch endgültig löschen, nach einer Prüfung der verbleibenden Kopie. Beim ersten Start bietet das Programm an, den Ordner *TRASH* für alles zu aktivieren, was es entfernt, wo es keinen Papierkorb gibt (auch die Originale nach einer Konvertierung); das lässt sich in den *Optionen* ändern. Denk daran, ihn nach dem Prüfen zu leeren.

**v4.3: ComicsBox sucht zuerst auf der Festplatte.** Die Suche schaut zuerst in die bereits gespeicherten ComicsBox-Seiten, nach Serie, Titel und Nummer des Hefts, auch bei teilweiser Übereinstimmung; die Website wird nur aufgerufen, wenn nichts gefunden wird, oder mit *Auf der Website suchen*. Wählst du eine Serie, öffnet sich die Liste ihrer Hefte (Nummer, Titel, Datum), das der Datei ähnlichste ist schon ausgewählt.

**v4.2: Umwandlung in JPG.** *AKTIONEN → In JPG umwandeln*, in der Bibliothek und in der Werkstatt, macht aus allen Seiten JPG: für Reader, die kein WebP öffnen, oder für Comics mit Bildern in verschiedenen Formaten. Qualität und Größe (*Lesen auf*) sind die für WebP gewählten, und Seiten, die schon JPG sind, werden ohne Qualitätsverlust kopiert.

**v4.1: Winter-Design.** Von Dezember bis Februar zeigt sich das Programm von selbst winterlich (Nachtblau, Eis und Gold, mit Schnee auf dem Titel); vom 1. Dezember bis 6. Januar kommen Lichterkette und Weihnachtsmützen dazu. Unter *Optionen → Darstellung* kannst du es das ganze Jahr behalten (*Winter*) oder ganz abschalten (*Klassisch*). Außerdem enthält diese Version rund 360 Textkorrekturen und viele behobene Fehler: siehe [Changelog](CHANGELOG.md).

**v4.0: sechs Sprachen.** Neben Italienisch und Englisch gibt es das Programm jetzt auch auf brasilianischem Portugiesisch, Spanisch, Französisch und Deutsch: Die Sprache wählst du beim ersten Start oder unter *Optionen → Sprache*. Eine Übersetzung klingt holprig? Öffne ein Issue.

**v4.0: Suchquellen für jede Sprache.** *Grand Comics Database* sucht jetzt zuerst die Ausgaben aus dem Land deiner Sprache (Italien, USA, Brasilien, Spanien, Frankreich, Deutschland), mit Covern. Neue Quellen: *MangaDex* (Titel und Handlung von Manga in deiner Sprache, sofern vorhanden) und *Manga Passion* (in Deutschland erschienene Manga, Band für Band). Ein Schlüssel ist nicht nötig; bei *Grand Comics Database* hebt ein kostenloses Konto (*Optionen → Online-Suche*) das Limit von 30 Anfragen pro Stunde auf 2000 pro Tag an. Ohne Konto sind das etwa zehn Hefte pro Stunde: Das Programm sagt, in wie vielen Minuten du es erneut versuchen kannst, und bereits gesuchte Serien bleiben einen Tag gespeichert.

**v3.18–3.19: die Bibliothek auf einen Blick, ein klügeres ComicsBox.** Im Raster der Bibliothek zeigt jedes Cover seine Seitenzahl, und ein grünes ✓ markiert die Comics, die ihre Infos (ComicInfo.xml) schon haben: Was noch zu tun ist, fällt sofort auf. Von ComicsBox gelesene Seiten bleiben auf der Festplatte (Einträge der Hefte und volle Serienseiten laufen nicht ab), die Anfragen kommen in Abständen, und das Programm sagt, wenn es mittendrin aufgehört hat; im Suchfenster kannst du es *bis zum Ende der Serie weiter versuchen* und *die Einträge aller Hefte herunterladen* lassen, dann wird eine Serie mit 300 Heften in einem Zug übernommen. Bei Anthologie-Serien (z. B. 100% Panini) schlägt es den *StoryArc* („The Witcher“) vor, um die Hefte einer Saga wiederzufinden. In den Papierkorb verschobene Duplikate stehen im Protokoll und werden in einer Meldung gezählt.

**v3.17: Graustufen, Bibliotheken, Berichte.** *AKTIONEN → In Graustufen umwandeln* macht alle Seiten schwarz-weiß (für E-Ink-Reader), und in den *Optionen* lassen sich in Farbe gespeicherte Schwarz-Weiß-Seiten in Graustufen speichern, das spart Platz. *In Ordner sortieren* (Rechtsklick in der Bibliothek) kann Comics jetzt auch in eine andere Bibliothek verschieben, mit deren Ordnermuster. Die Zusammenfassung am Ende der Arbeit bietet *Bericht speichern…* (ein JSON mit jedem Comic und seinem SHA-256). Auf der Kommandozeile: `--output-dir` lässt die Originale unberührt, `--manifest` schreibt denselben Bericht, und beschädigte Archive, die Seiten verloren haben, enden mit Exit-Code 3.

**v3.16: Suwayomi.** Setze unter *Optionen → Bibliotheken* bei einer Bibliothek das Häkchen *Suwayomi*: Kapitel, die nur `Chapter 12` heißen, übernehmen die Serie vom Ordner darüber, und beim Import fragt das Programm nach, wenn die Namen nach Suwayomi-Kapiteln aussehen. Hunderte Comics blockieren das Fenster am Ende der Arbeit nicht mehr.

**v3.15: EPUB und Kommandozeile.** *EPUB exportieren* erstellt aus jedem CBZ ein EPUB für E-Reader (Kobo, Kindle, Komga), mit Serie, Autoren und Leserichtung bei Manga, und *Lesen auf* enthält jetzt auch die Kobo- und Kindle-Geräte. Auf einem Server wandelt `ComicOptimizer --convert ORDNER --webp` ohne Fenster um (siehe *Schnellstart*). Unter Debian werden RAR-Dateien mit `unar` gelesen.

**v3.14: auf Englisch.** Das ganze Programm gibt es auch auf Englisch: Die Sprache wählst du beim ersten Start (später unter *Optionen → Sprache*). Beim Start prüft es außerdem, ob 7-Zip, unrar und die nötigen Bibliotheken vorhanden sind, und bietet an, sie zu installieren (unter Linux mit der Paketverwaltung, sonst erklärt es, wo man sie herunterlädt).

Frühere Versionen: [CHANGELOG.md](CHANGELOG.md) (auf Englisch und Italienisch).

### ✨ Hauptfunktionen

***📚 Bibliothek***

* **Deine Sammlung im Programm:** eine oder mehrere Bibliotheken (z. B. deutsche Comics, Manga, US-Comics), jede mit eigenem Namen, Ordner und Ordnermuster. Ordnerbaum und Vorschaubilder (auch von allen Unterordnern zusammen) mit Seitenzahl und einem grünen ✓ auf den Comics, die ihre Infos haben, dazu Seiten, Infos und Umbenennen, Aktionen, Zusammenfügen und Papierkorb über die Schaltflächen oder per Rechtsklick.
* **Prüfung der Bibliothek:** Duplikate (innerhalb jeder Bibliothek, auch in verschiedenen Ordnern), beschädigte Dateien und Comics, die nicht in WebP sind. Beim ersten Mal wird alles gelesen, danach nur neue oder geänderte Dateien; ein Filter zeigt die Probleme der ganzen Bibliothek. Der Filter *Mögliche Duplikate* findet auch denselben Comic in verschiedenen Dateien (z. B. JPG und WebP), indem er das Aussehen einiger Seiten vergleicht: Er zeigt sie nur an. *Keine Duplikate / alle Kopien behalten* (Rechtsklick) markiert die Kopien, die du behalten willst, nicht mehr.
* **Aufgeräumte Ordner:** Comics verschiebst du, indem du sie auf den Baum ziehst, oder in Ordner, die aus ihren Infos gebildet werden (`<Publisher>/<Series>`), auf Wunsch auch automatisch nach der Bearbeitung. Nichts wird je überschrieben, und Verschiebungen lassen sich im Verlauf rückgängig machen.

***🛠️ Einheitliches Format***

* **Vollständige Umwandlung:** Importiere .pdf-, .cbr-, .rar-, .zip-, .cb7-, .7z-, .cbt- und (Comic-).epub-Dateien und mach daraus den Standard .cbz. Dateien mit Passwort oder DRM und reine Text-EPUBs werden in einer Meldung genannt, statt zu verschwinden.
* **WebP-Optimierung:** Verkleinere deine Sammlung drastisch, ohne auf Bildqualität zu verzichten. In den Optionen wählst du die Qualität und das Gerät, auf dem du liest: Seiten, die größer als sein Bildschirm sind, werden verkleinert. Auch Seiten in JPEG 2000 (`.jp2`) und JPEG XL (`.jxl`), die fast kein Reader öffnet, werden umgewandelt.
* **Aufräumen der Archive:** „Müll“ wie .DS_Store, __MACOSX oder temporäre Dateien wird automatisch entfernt.

### 🧠 Intelligenz und Kontrolle

* **Duplikat-Analyse:** Dateien mit gleichem Namen (z. B. .cbr und .cbz) und Archive mit identischem Inhalt (gleiche Seitenzahl und gleiche Bildgrößen) werden als Duplikate erkannt, auch bei verschiedenen Namen. Die Analyse startet von selbst, wenn du Dateien hinzufügst.
* **Erweiterter Editor:** ein eingebauter visueller Editor, um Seiten umzuordnen, schlechte Scans zu löschen oder einem vorhandenen Archiv neue Bilder hinzuzufügen. Ein Doppelklick auf eine Seite zeigt sie groß an.
* **Bilderordner:** Ein Ordner, der nur Bilder enthält (auch in Unterordnern), wird zu einem einzigen Comic, mit den Seiten in natürlicher Reihenfolge.
* **Comics zusammenfügen:** Mehrere ausgewählte Comics werden zu einem einzigen CBZ, mit Name und Ziel deiner Wahl.
* **Infos und Umbenennen:** Metadaten und Name eines oder mehrerer Comics in einem einzigen Fenster, mit Online-Suche, Vorschau und ohne Überschreiben.
* **Einbindung ins System:** Duplikate und ersetzte Originale landen im Papierkorb des Systems (send2trash, unter Linux mit gio trash als Ersatz).
* **Sechs Sprachen:** Italienisch, Englisch, brasilianisches Portugiesisch, Spanisch, Französisch und Deutsch; die Sprache wählst du beim ersten Start und änderst sie in den Optionen.

### 🔎 Online-Suche: was jede Quelle liefert

<details>
<summary>Tabellen öffnen</summary>

| Feld | ComicVine | ComicsBox | Metron | GCD | MyAnimeList | AniList | MangaDex | Manga Passion |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Series | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Year | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ ¹ |
| Number, Title | ✓ | ✓ | ✓ | ✓ | – | – | – | ✓ ¹ |
| Volume | Startjahr | Startjahr | 1, 2, 3… | – | – | – | – | – |
| Count | – | wenn beendet | wenn beendet | wenn beendet | wenn bekannt | wenn bekannt | wenn bekannt | wenn beendet |
| Publisher | ✓ | ✓ | ✓ | ✓ | – | – | – | ✓ |
| Writer, Penciller | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Characters | ✓ | – | ✓ | ✓ | – | ✓ | – | – |
| Teams | ✓ | – | ✓ | – | – | – | – | – |
| StoryArc | – | aus dem Titel | ✓ | – | – | – | – | – |
| Format | – ² | ✓ auf Englisch | – ² | – ² | – ² | – ² | – ² | – ² |
| Summary | ✓ | ✓ + Link | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ ¹ |
| LanguageISO | – | – | – | – | – | – | – | Deutsch |
| Alternative Cover | ✓ | – | ✓ | – | – | – | – | – |

¹ Number, Title, Year und Summary nur, wenn du einen Band wählst, nicht die Serie.<br>
² Ist der Titel nur „HC“, „TPB“ oder Ähnliches, wird er zu *Format*.

| Quelle | Zugang | Schritte |
| --- | --- | --- |
| ComicVine | kostenloser Schlüssel | Suche, Seite des Hefts, dann die Serie (Verlag und Startjahr) |
| ComicsBox | frei | liest die Seiten der Website: Suche, Heft, dann die Serie (Volume, Count, Format) |
| Metron | kostenloses Konto | Suche, Seite des Hefts, dann die Serie (Count) |
| Grand Comics Database | frei (30 Anfragen pro Stunde) oder kostenloses Konto | Suche nach der Serie, Liste ihrer Hefte (Count, ohne Nachdrucke), Seite des Hefts und Cover |
| MyAnimeList | kostenlose Client ID | eine einzige Anfrage |
| AniList, MangaDex | frei | eine einzige Anfrage |
| Manga Passion | frei | Suche nach der Ausgabe, Liste der Bände, Handlung des Bandes |

* **Count** wird nur ausgefüllt, wenn die Quelle sagt, wie viele Hefte die Serie am Ende hat. ComicVine sagt nicht, ob eine Serie beendet ist, daher kommt von dort kein Count.
* **Volume:** ComicVine liefert das Jahr der Originalausgabe, ComicsBox das der italienischen Ausgabe, Metron eine fortlaufende Nummer. Wenn du es in Ordnernamen verwendest, nimm für eine Serie am besten immer dieselbe Quelle.
* **ComicsBox:** mindestens 4 Sekunden zwischen zwei Anfragen. Die Seiten bleiben auf deiner Festplatte, und die Suche schaut zuerst dort nach.
* **MyAnimeList, AniList und MangaDex** kennen die Serie, nicht die einzelnen Bände: Die Nummer bleibt die deiner Datei.
* **Sprache:** Grand Comics Database sucht zuerst die Ausgaben aus dem Land deiner Sprache; MangaDex liefert Titel und Handlung in deiner Sprache, wenn es sie gibt.
* **ISBN:** Gibst du eine ISBN ein, wird SBN (der Katalog der italienischen Bibliotheken) verwendet, egal welche Quelle gewählt ist. SBN liefert Series, Number, Title, Year, Publisher, Autoren, Sprache und GTIN, ohne Cover und Handlung. Was fehlt, kommt aus den ComicsBox-Seiten auf deiner Festplatte, wenn der Comic dabei ist.

</details>

### 📥 Download

Lade es von der Seite [Releases](https://github.com/Shuren81/ComicOptimizer/releases) herunter.

#### 🪟 Windows

Lade die Datei **ComicOptimizer-…-windows.zip** herunter, entpacke den GANZEN Ordner und starte `ComicOptimizer.exe`. 7-Zip ist schon enthalten, sonst muss nichts installiert werden.

*App aktualisieren* lädt die neue Version herunter, prüft sie, ersetzt den Programmordner und startet das Programm neu (ab 4.4; bei einer älteren Version lade die Zip-Datei noch einmal von Hand herunter). Deine eigenen Dateien im Ordner bleiben, und wenn etwas schiefgeht, kommt die vorherige Version zurück. Ist der Ordner nicht beschreibbar (z. B. *Programme*), öffnet sich die Download-Seite.

Beim ersten Start zeigt Windows eventuell „Der Computer wurde durch Windows geschützt“, weil die Programmdatei nicht signiert ist: Klicke auf **Weitere Informationen → Trotzdem ausführen**.

Unter Windows liegt das Protokoll in `%LOCALAPPDATA%\ComicOptimizer\comicoptimizer.log`.

Die Windows-Version wird bei jeder neuen Release automatisch von GitHub Actions gebaut (`.github/workflows/build.yml`).

#### 🐧 Linux (AppImage)

Lade das AppImage von der Seite [Releases](https://github.com/Shuren81/ComicOptimizer/releases) herunter (oder baue es selbst mit `bash tools/build_appimage.sh`, siehe unten). Es aktualisiert sich über die Schaltfläche *App aktualisieren* selbst. So startest du es:

```bash
./ComicOptimizer-*.AppImage
```

Zum Lesen von RAR-Dateien brauchst du `p7zip-full` und `unrar`: Beim Start bietet das Programm an, sie zu installieren. Unter Debian, wo `unrar` in non-free liegt, installiert es stattdessen `unar` (frei, liest auch RAR5).

Das Protokoll des AppImage liegt in `~/.local/state/ComicOptimizer/comicoptimizer.log`.

#### 🍎 macOS

Lade die `.dmg`-Datei der [Version 4.7.2](https://github.com/Shuren81/ComicOptimizer/releases/tag/v4.7.2) herunter, der neuesten für Mac: `arm64` für Apple Silicon (M1 und neuer), `x86_64` für Intel. Öffne sie und ziehe die App in den Ordner *Programme*.

Die App ist nicht signiert, deshalb blockiert macOS sie beim ersten Mal: Öffne **Systemeinstellungen → Datenschutz & Sicherheit** und klicke auf **Dennoch öffnen** (bis macOS 14 genügt **Rechtsklick → Öffnen**).

**Nicht jede Version erscheint für Mac.** Eine neue gibt es nur mit neuen Funktionen oder wichtigen Korrekturen, nicht für Korrekturen, die nur Windows oder Linux betreffen. Wenn die neueste Version keine `.dmg`-Datei hat, nimm die hier verlinkte.
Auf dem Mac sucht *App aktualisieren* die neueste Version mit der `.dmg`-Datei für deinen Prozessor und öffnet ihre Seite.

Auf dem Mac liegt das Protokoll in `~/Library/Logs/ComicOptimizer`.

### 📦 Installation und Voraussetzungen (Linux / aus dem Quellcode)

Zum Starten des Programms genügen PyQt6 und Pillow, im Projektordner:

```bash
pip install -r requirements.txt
```

(oder nur `pip install PyQt6 Pillow`). Bei jedem Start prüft das Programm den Rest: Fehlen 7-Zip oder unrar (zum Lesen der Archive und RAR-Dateien) oder die Python-Bibliotheken `pymupdf`, `send2trash`, `beautifulsoup4` und `pillow-jxl-plugin`, bietet es an, sie zu installieren (unter Linux mit apt, dnf oder pacman, mit Abfrage deines Passworts); sonst erklärt es, wie es geht. Das geht auch über *Optionen → Externe Programme*. Von Hand unter Ubuntu/Mint:

```bash
sudo apt install p7zip-full unrar      # Debian: unar statt unrar
```

### 🛠️ Schnellstart

* **Start:** Führe `python3 main.py` im Projektordner aus. Beim ersten Mal wird nach der Sprache gefragt.
* **Bibliothek:** Das Fenster öffnet sich mit deiner Bibliothek (Bibliotheken fügst du in den *Optionen* hinzu, das Menü oben wechselt zwischen ihnen). Links der Ordnerbaum, rechts die Vorschaubilder; *⌂ Ganze Bibliothek* führt zurück zum Hauptordner. Klassische Auswahl: Ein Klick wählt nur diesen Comic, Strg+Klick fügt hinzu oder entfernt, Umschalt+Klick wählt einen Bereich, Ziehen auf freier Fläche zeichnet ein Rechteck; ein Doppelklick zeigt die Seiten; *📂 Ordner öffnen* (oder der Rechtsklick) öffnet den Ordner im Dateimanager. *AKTIONEN* (Reparieren/CBZ, In WebP umwandeln, Alle einsortieren, Duplikate in den Papierkorb) wirkt auf die ausgewählten Comics oder auf alle angezeigten. Zieh Comics auf einen Ordner im Baum, um sie zu verschieben. In den *Optionen* wiederholt *Jetzt prüfen* die schnelle Prüfung (intakte Dateien, Duplikate, WebP, ComicInfo), *Vollständige Prüfung* liest zusätzlich jede Seite; das Filtermenü zeigt die Probleme (Duplikate neben der Datei, die behalten wird). Das Feld *Nach Namen suchen* filtert, was du siehst; vom Hauptordner aus durchsucht es die ganze Bibliothek.
* **Optionen:** Ordner und Ordnermuster der Bibliothek, automatisches Verschieben, WebP-Qualität, „Lesen auf“ (Verkleinern der Seiten für dein Gerät), erneutes Komprimieren von WebP-Seiten, Originale gelöscht oder im Papierkorb, Prozesse, Muster zum Umbenennen, Prüfung beim Start, Größe der Vorschaubilder und Sprache.
* **Import:** Zieh deine Dateien oder Ordner irgendwohin ins Fenster: *Infos und Umbenennen* öffnet sich mit allen Comics der Arbeitsliste (auch mit den vorher hineingezogenen, einer nach dem anderen). Trag die Infos ein, benenne um, dann wandelt *Infos speichern, umwandeln und verschieben ▸* sie um (in CBZ oder WebP), verschiebt sie in die Bibliothek und nimmt sie aus der Liste; *Weiter* zeigt dagegen die Arbeitsliste, ohne umzuwandeln (auch beim erneuten Import von Dateien, die schon in der Liste sind, öffnet sich Infos und Umbenennen). Wenn du zur Bibliothek zurückkehrst, bleibt die Liste erhalten: Die Schaltfläche *WERKSTATT (N)* bringt dich wieder hin. Das X in der Arbeitsliste führt zur Bibliothek zurück; in der Bibliothek schließt es das ganze Programm und fragt vorher nach ungespeicherten Änderungen und laufenden Arbeiten (*← BIBLIOTHEK* führt zur Bibliothek zurück, die von selbst wieder erscheint, wenn die Liste leer ist). Dateien mit nicht unterstützten Endungen werden nicht importiert. Ein Ordner nur mit Bildern wird zu einem Comic: Die Seiten folgen der natürlichen Reihenfolge, zuerst die Bilder des Ordners, dann die der Unterordner (gibt es beides, fragt das Programm, ob die losen Bilder davor oder danach kommen). Aus gemischten Ordnern (Bilder plus Archive oder PDFs) werden nur die Archive und PDFs importiert.
* **Analyse:** Sie läuft automatisch. Jeder Comic zeigt seinen Zustand: zu erledigen, ok, repariert, umgewandelt, Duplikat oder beschädigt.
* **Auswahl:** Klicke auf die Karten, um sie auszuwählen, oder zieh mit der Maus über das Raster, um viele mit einem Rechteck auszuwählen (mit Strg nimmt das Rechteck sie heraus; am Rand scrollt das Raster von selbst). Umschalt+Klick wählt einen Bereich, „Alle auswählen“ oder `Strg+A` wählt alle; bei einer Auswahl wird die Schaltfläche zu „Auswahl aufheben“ (oder `Esc`). Mit einer Auswahl erscheinen „Umbenennen“, „In die Bibliothek“ und „Papierkorb“, ab zwei Comics auch „Zusammenfügen“; „AKTIONEN“ (Reparieren/CBZ, In WebP umwandeln, Alle einsortieren, Duplikate in den Papierkorb) wirkt auf die Auswahl oder auf alle passenden Comics der Liste. Ein Rechtsklick auf eine Karte zeigt dieselben Aktionen.
* **Nur umwandeln oder zusammenfügen:** In der Bibliothek öffnet *WERKSTATT ▸* die Arbeitsliste, auch wenn sie leer ist: Dorthin gezogene Comics überspringen *Infos und Umbenennen* und sind bereit zum Umwandeln oder Zusammenfügen (wie im alten ComicOptimizer).
* **Zusammenfügen:** „Zusammenfügen“ beginnt mit der natürlichen Reihenfolge der Namen; zieh die Comics in der Liste, um sie zu ändern (der erste liefert das Cover); ein Häkchen bestimmt, wessen Infos behalten werden, und wenn du mit der Maus über einen Comic fährst, siehst du sie. Wähle Name und Ziel, dann „Zusammenfügen“ oder „Zusammenfügen und umwandeln“ (WebP). Die Originale kommen erst in den Papierkorb, wenn das neue CBZ geprüft ist.
* **Optimierung:** Wähle, ob du die Dateien reparieren (einheitliche Seitenzahlen und Umwandlung in .CBZ) oder die Seiten in WebP umwandeln willst, um Platz zu sparen (oder in JPG, wenn dein Reader kein WebP öffnet).
* **Reihenfolge der Seiten:** In jeder Datei kannst du die Reihenfolge der Seiten ändern, neue hinzufügen und/oder welche entfernen. Die Seitenzahlen werden angepasst. Ein Doppelklick auf eine Seite zeigt sie groß an (Pfeile ← → oder Schaltflächen ◀ ▶ zum Blättern, Esc zum Schließen). Neue Seiten werden am Ende angehängt: **Denk daran, sie von Hand an die gewünschte Stelle zu ziehen**.
* **Infos und Umbenennen:** Doppelklick auf den Namen in der Karte, Taste `F2` oder die Schaltfläche „INFOS UND UMBENENNEN“. Ändere die Felder (bei mehreren ausgewählten Dateien bleibt ein leeres Feld unangetastet) oder suche online. Das Muster bildet den Namen aus den Feldern: Die Schaltflächen fügen Platzhalter hinzu und entfernen sie. „Metadaten speichern“ schreibt die ComicInfo.xml; ein CBR, ein PDF oder ein Ordner wird zum CBZ. Umbenennungen lassen sich im Verlauf rückgängig machen.
* **Mehrere Comics nacheinander suchen:** Ist *Automatisch übernehmen…* eingeschaltet und hat nur ein Ergebnis Serie und Nummer der Datei, werden seine Infos übernommen und der nächste Comic beginnt; angehalten wird nur bei Zweifelsfällen.
* **YACReader zeigt die Infos nicht?** YACReader liest die ComicInfo.xml nur, wenn ein Comic in seine Bibliothek kommt, und nur, wenn in seinen Einstellungen der Import der Infos aus ComicInfo.xml eingeschaltet ist. Schalte ihn ein und lass die Infos neu einlesen (oder entferne den Comic und füge ihn wieder hinzu).
* **EPUB exportieren:** unter *AKTIONEN* oder per Rechtsklick, ein EPUB von jedem CBZ in einem Ordner deiner Wahl, für E-Reader (Kobo, Kindle mit Send to Kindle, Komga, das sie an den Kobo schickt). WebP-Seiten werden zu JPEG; *Optionen → EPUB für E-Reader* bietet einen festen Ordner, die Seitengröße, Graustufen und einen Unterordner pro Serie. Bei Comics ohne Infos fragt es, ob du sie vorher eintragen willst. Das CBZ bleibt, wie es ist.
* **Kommandozeile (Linux):** ohne Fenster, für Server und Cron:
  ```bash
  ./ComicOptimizer-x86_64.AppImage --convert /comics/neu --webp --side 1448 --quality 85
  ```
  `--jpg` statt `--webp` wandelt in JPG um. Ohne beides werden Comics nur als CBZ repariert. Die Originale kommen in den Papierkorb, sobald der neue Comic geprüft ist; wo es keinen Papierkorb gibt (oft auf Servern), bleiben sie als `.bak`, außer du ergänzt `--delete-originals`. Mit `--output-dir ORDNER` landen die neuen Dateien dort (mit denselben Unterordnern), und die Originale werden nicht angerührt; `--manifest DATEI.json` schreibt einen Bericht über jeden Comic (Ergebnis, Seiten, Größe, SHA-256); `--grayscale` speichert Schwarz-Weiß-Seiten in Graustufen. `--help` listet alles auf. Exit-Code: 0 alles in Ordnung, 1 einige Fehler, 2 nichts zu tun, 3 einige beschädigte Archive haben Seiten verloren (Originale behalten).
* **Protokoll:** Die Schaltfläche „Log“ (oder die Taste `L`) öffnet das Protokollfenster, mit Filter nach Stufe, Suche und der Schaltfläche „Speichern“. Das Protokoll ist immer auf Italienisch.

### 🧩 Aufbau des Projekts

```
main.py                   Einstiegspunkt
comicoptimizer/
  config.py               Version, Konstanten, Pfade (APP_VERSION wird hier geändert)
  logsetup.py             Protokoll in Datei, Konsole und Protokollfenster
  utils.py                Papierkorb, 7z/unrar, Namen, temporäre Ordner, Formatierung, Abhängigkeiten
  doppioni.py             mögliche Duplikate (JPG und WebP), zu behaltende Kopien
  pdf.py                  PDF-Unterstützung (PyMuPDF)
  archives.py             Lesen, Prüfen und Entpacken der Archive
  images.py               Vorbereiten und Umwandeln der Seiten (WebP...)
  cbz.py                  Erstellen und Prüfen der CBZ-Dateien, ComicInfo.xml
  epub_export.py          CBZ → EPUB für E-Reader (EPUB exportieren)
  cli.py                  Kommandozeile (--convert), ohne Fenster
  workers.py              Arbeits-Threads (Import, Analyse, Verarbeitung...)
  style.py                Stylesheet (QSS)
  dialogs.py              Protokollfenster, Anhalten, Zusammenfügen, Verlauf, Begrüßung, Sprachwahl, allgemeine Widgets
  metadata_dialog.py      Fenster Infos und Umbenennen, Online-Suche
  comicinfo.py            Lesen und Schreiben der ComicInfo.xml, Namen aus Mustern
  ricerca.py              Suchquellen: ComicVine, MyAnimeList, AniList, ComicsBox, Metron, GCD, MangaDex, Manga Passion, SBN (ISBN)
  card.py                 Karte eines Comics im Raster
  editor.py               erweiterter Seiten-Editor
  library.py              Bibliothek: Baum, Vorschaubilder, Prüfung, Verschieben in Ordner
  opzioni.py              Fenster Optionen (Bibliotheken, WebP-Umwandlung, Infos und Umbenennen, Sprache)
  aggiorna.py             Versionsprüfung auf GitHub und Aktualisierung des AppImage
  lingua.py               Sprache der Oberfläche: tr(), die Liste der Sprachen
  en.py, pt_br.py, es.py, fr.py, de.py   die Übersetzungen, eine Datei pro Sprache
  main_window.py          Hauptfenster
  app.py                  Start der Qt-Anwendung, Sprachwahl beim ersten Start
tests/                    automatische Tests, einer pro Bereich (venv/bin/python tests/test_library.py, test_lingua.py, ...)
tools/make_banner.py      erzeugt das Banner (comicoptimizer_banner.png)
tools/make_drop_art.py    erzeugt das Bild der leeren Liste (comicoptimizer_drop.png)
tools/make_inverno.py     erzeugt die Bilder des Winter-Designs
tools/build_appimage.sh   baut das AppImage lokal
tools/build_windows.ps1   baut die Windows-exe lokal
tools/build_macos.sh      baut die macOS-App (DMG) auf einem Mac
.github/workflows/        automatischer Windows-Build beim Veröffentlichen einer Release
```

Der Code und seine Kommentare sind auf Italienisch: Im Code sind die italienischen Texte die Schlüssel, und jede Sprachdatei (`en.py`, `pt_br.py`, `es.py`, `fr.py`, `de.py`) ordnet ihnen ihre Sprache zu. Für eine neue Sprache: ihre Datei, dazu ein Eintrag in `LINGUE` und einer in `TESTI` (`lingua.py`).

**Lokal bauen** (ohne GitHub):

* **AppImage (Linux):** im Projektordner, mit fertigem `venv`: `bash tools/build_appimage.sh`. Beim ersten Mal lädt es `appimagetool` herunter. Das Ergebnis ist `ComicOptimizer-v<Version>-x86_64.AppImage`. Ein AppImage, das auf einem aktuellen System gebaut wurde, startet nur auf gleichen oder neueren Systemen.
* **Windows:** Du brauchst einen Windows-PC mit Python 3.12 (von python.org, mit "Add python.exe to PATH") und 7-Zip (von 7-zip.org). In der PowerShell im Projektordner: `powershell -ExecutionPolicy Bypass -File tools\build_windows.ps1`. Das Ergebnis ist `ComicOptimizer-v<Version>-windows.zip` (die exe liegt auch in `dist\ComicOptimizer`).
* **macOS:** Du brauchst einen Mac mit Python 3.12 (Installationsprogramm von python.org) und 7-Zip für macOS: Lade das "macOS"-Archiv von [7-zip.org](https://www.7-zip.org/download.html) herunter und entpacke es nach `tools/7zip-mac/` (es muss `7zz` und `License.txt` enthalten; 7-Zip liest auch RAR-Dateien, `unrar` ist nicht nötig). Im Terminal im Projektordner: `bash tools/build_macos.sh`. Das Ergebnis ist `ComicOptimizer-v<Version>-macos-<arm64|x86_64>.dmg`: Die App läuft auf Macs mit demselben Prozessor (Apple Silicon oder Intel) wie der, auf dem sie gebaut wurde. Sie ist nicht signiert: Auf einem anderen Mac blockiert macOS sie beim ersten Mal: Öffne **Systemeinstellungen → Datenschutz & Sicherheit** und klicke auf **Dennoch öffnen** (bis macOS 14 genügt **Rechtsklick → Öffnen**). Das Protokoll liegt in `~/Library/Logs/ComicOptimizer`.

Das Windows-Skript verwendet dieselben Optionen wie der automatische Build auf GitHub (`.github/workflows/build.yml`).

### 🛡️ Datenschutz und Sicherheit

**100 % lokal:** Weder Daten noch Bilder werden auf fremde Server hochgeladen. Alles geschieht auf deinem PC. Erste Ausnahme, nur wenn du sie nutzt: Die *Online-Suche* (Fenster Infos und Umbenennen) sendet an die gewählte Quelle (ComicVine, MyAnimeList, AniList, ComicsBox, Metron, Grand Comics Database, MangaDex oder Manga Passion) **den Text, den du siehst und bestätigst**, mit deinem API-Schlüssel oder Konto, falls die Quelle das verlangt, und lädt deren Einträge und Cover herunter (Seiten von ComicsBox bleiben in einem lokalen Cache, `comicsbox.sqlite` neben dem Protokoll: Einträge der Hefte und volle Serienseiten dauerhaft, Suchen und die neueste Seite einer Serie einen Tag lang; auch Serien von Grand Comics Database bleiben dort einen Tag). Niemals die Dateien oder ihren Pfad. Eine zweite Ausnahme, ebenfalls nur auf deinen Wunsch: Nach einem Fehler kann das Programm anbieten, das Protokoll an den Entwickler zu senden (an seinen Telegram-Bot; es enthält die Namen von Comics und Ordnern, nie die Comics selbst, und dein persönlicher Ordner wird zu `~`). Gesendet wird es nur, wenn du auf *Senden* klickst, und mit *Zeigen, was gesendet wird* siehst du vorher den ganzen Inhalt. Abschalten kannst du das unter *Optionen → Protokoll*. Dritte Ausnahme: *App aktualisieren* fragt, wenn du darauf klickst, bei GitHub nach der neuesten Version, und was dem Programm fehlt, wird nur heruntergeladen, wenn du der Installation zustimmst. Abgesehen von diesen Fällen nutzt das Programm kein Internet. Bei der Suche nach ISBN wird nur die ISBN gesendet, an SBN (`opac.sbn.it`), den Katalog der italienischen Bibliotheken.

**Ausfallsicherheit:** Wenn du eine Arbeit abbrichst, bleiben deine Originaldateien unversehrt: Sie kommen erst in den Papierkorb, wenn das neue Archiv erstellt und geprüft ist. Ist der Papierkorb nicht verfügbar (zum Beispiel auf einem Netzlaufwerk), bleibt das Original, wo es ist: Nichts wird endgültig gelöscht, außer du wählst das in den Optionen (und auch dann erst nach der Prüfung des neuen CBZ). Temporäre Ordner werden immer aufgeräumt.

### ✍️ Anmerkung des Autors

„ComicOptimizer entstand, um Ordnung ins digitale Chaos zu bringen.

Ein besonderer Dank geht an meine Frau, die Schriftstellerin [Keyla Damaer](https://keyladamaer.com/), für ihre ständige Unterstützung.“

### 🤖 Dank an die KI

Dieses Projekt wurde mit Hilfe künstlicher Intelligenz geschrieben, und es gibt nichts zu verbergen:

* **Gemini** half bei den ersten Versionen und beantwortete um drei Uhr nachts existenzielle Fragen zum Code.
* **Claude** (Anthropic) hat seit der 2.6 einen großen Teil des Codes geschrieben, umgeschrieben und getestet: Korrekturen, WebP-Umwandlung auf mehreren Kernen, schnellere PDFs, die neue Oberfläche, die Versionen für Windows und Linux, die Aufteilung in Module und die Übersetzungen. Es hat auch klaglos eine ganze Funktion gelöscht, als wir es uns anders überlegt haben.

Die Ideen, die Entscheidungen und das Testen stammen von Michele: Die KI schreibt den Code und macht ab und zu einen Vorschlag.

### ☕ Das Projekt unterstützen

ComicOptimizer ist kostenlos. Wenn es dir nützt, kannst du es über [GitHub Sponsors](https://github.com/sponsors/Shuren81), [PayPal](https://www.paypal.com/paypalme/michelebancheri) oder [Ko-fi](https://ko-fi.com/shuren81) unterstützen.

### 📜 Lizenz

[GNU GPL Version 3](LICENSE): Du darfst ComicOptimizer unter derselben Lizenz nutzen, untersuchen, verändern und weitergeben. Es wird ohne Gewähr bereitgestellt, so wie es ist.

***Mit ❤️ gemacht für alle, die Comics sammeln.***
