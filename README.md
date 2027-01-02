<div align="center">

![ComicOptimizer](comicoptimizer_banner.png)

### 📚 ComicOptimizer v4.8.0

**The complete tool to manage, repair and optimize your digital comic library.**

Free and open source. No ads, no telemetry: your comics never leave your computer.

<a href="LICENSE"><img alt="GPL-3.0" src="https://img.shields.io/badge/license-GPL--3.0-7b7ff0"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="release" src="https://img.shields.io/github/v/release/Shuren81/ComicOptimizer?label=release&amp;color=2ea879"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="Windows" src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078d4"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="Linux" src="https://img.shields.io/badge/Linux-AppImage-f0b92b?logo=linux&amp;logoColor=white"></a>
<a href="#-macos"><img alt="macOS" src="https://img.shields.io/badge/macOS-Apple%20Silicon%20%7C%20Intel-111111?logo=apple"></a>
<a href="#-main-features"><img alt="6 languages" src="https://img.shields.io/badge/languages-6-7a3fc0"></a>

**[Download](#-download)** · [Features](#-main-features) · [Screenshots](#screenshots) · [Privacy](#️-privacy-and-security) · [What's new](#-whats-new)

**English** · [Italiano](README.it.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md)

</div>

Built with passion by **Michele** *"Shuren"* **Bancheri**, ComicOptimizer was born to turn messy, heavy collections into smooth, standardized libraries ready for any reader.

<a id="screenshots"></a>

![Library](docs/schermate/en/libreria.png)

<img src="docs/schermate/en/info.png" alt="Info and rename" width="49%"> <img src="docs/schermate/en/lavoro.png" alt="Work list" width="49%">

### 🆕 What's new

**v4.8: your own values, and series with their year.** In *Options* the quality and the long side of the pages now have *Custom value*, next to the ready-made choices. Online search also fills in *Count* (how many issues, only for series that have ended) and, from ComicVine and ComicsBox, *Volume* (the year the series started): with the new `+Volume` button, `<Publisher>/<Series> (<Volume>)` keeps series with the same name apart. Messages with a list of files are easier to read, `.cbt` files and JPEG XL pages (`.jxl`) open too, and the window opens maximized if you closed it that way.

**v4.7: one folder for one-shots.** With `<Series> (<Publisher>)` every one-shot got a folder to itself. In *Options → Libraries* you can now fill in *One-shots*, e.g. `One-shots (<Publisher>)`: comics with no number that are alone in their series go there, both with *Sort into folders* and with automatic moves. When a second one of the same series arrives, it gets its own folder. Left empty, nothing changes. And until 6 January the welcome window celebrates New Year. 🎆

**v4.6: search inside *Info and rename*.** The online search no longer opens in a separate window: it takes the place of the fields, with the list of comics still on the left and the two covers on the right. The file's cover is green and the one found is yellow; if you take it and turn on *Use as main cover* it becomes green, and the old one says which page it moves to. *Back to the fields* closes only the search. Covers can now also be taken for PDFs, CBRs and folders: they go into the new CBZ with *Save info, convert and move ▸*. The Library and the Workshop now have the same width, with one more cover per row. In *Options* you choose whether *Use as main cover* starts on or off. When a source gives only the type of volume as the title (*HC*, *TPB*…), it now goes into *Format* and the title stays empty. Collected volumes (*Vol. 1: …*) no longer get the number of an issue.

**v4.5: alternate covers.** In the online search, arrows ◀ ▶ under the cover browse all the covers ComicVine or Metron has for the issue. *Take all* or *Take selected* adds them to the CBZ when you save: after the first page, from page 2 on, or in front if you turn on *Use as main cover*. The comic's own cover always stays. In a WebP comic they become WebP too. ComicVine images may also include some inside pages: have a look before taking them all.

**v4.4: search by ISBN.** Type or paste the ISBN of a volume in the search field (10 or 13 digits, with or without hyphens), whatever source is selected: series, title, publisher, year and authors come from SBN, the catalog of Italian libraries, and the number from the ComicsBox pages already on disk, when the comic is there. The ISBN is saved in the new *GTIN* field. It works for books published in Italy; newsstand issues have no ISBN. Grayscale conversion and EPUB export are also much faster. On ComicsBox you can also paste the link of an author (`comicsbox.it/autore/…`): the search lists all their catalogued works, with publisher and date. Or press *Search author…* and type the name: it works on ComicsBox, ComicVine, Metron, AniList, MangaDex and Manga Passion; where the works are series, you then choose the issue. To work only on the CBR files, pick the *CBR only* filter in the Library (it covers the open folder and its subfolders) or press *Select CBR* in the work list; while it works, the program shows which comic it is on, for example [3/120]. Where there is no trash, as on network drives (NAS), *Trash duplicates* can put them in a *TRASH* folder inside the library, which the program no longer checks: you empty it whenever you like. There you can also delete them forever, after a check of the copy that stays. At the first start the program offers to enable the *TRASH* folder for everything it removes where there is no trash (also the originals after a conversion); you can change it in *Options*. Remember to empty it after checking it.

**v4.3: ComicsBox searches your disk first.** The search first looks in the ComicsBox pages already saved on disk, by series, issue title and number, even with a partial match; the website is contacted only if nothing is found, or with *Search the website*. Choosing a series opens the list of its issues (number, title, date), with the one most like the file already selected.

**v4.2: convert to JPG.** *ACTIONS → Convert to JPG*, in the Library and in the Workshop, turns every page into JPG for readers that can't open WebP, or for comics with mixed image formats. It uses the quality and the *Read on* size chosen for WebP, and pages already in JPG are copied without losing quality.

**v4.1: winter theme.** From December to February the program puts on its winter look by itself (midnight blue, ice and gold, with snow on the title); from December 1 to January 6 the lights and the Santa hats come out too. In *Options → Appearance* you can keep it all year (*Winter*) or never (*Classic*). This version also has about 360 text corrections and many fixes: see the [changelog](CHANGELOG.md).

**v4.0: six languages.** Besides Italian and English, the program is now in Brazilian Portuguese, Spanish, French and German: choose at the first start or in *Options → Language*. Found a clumsy translation? Open an issue.

**v4.0: search sources for every language.** *Grand Comics Database* now looks first for the editions of your language's country (Italy, USA, Brazil, Spain, France, Germany), with their covers. New sources: *MangaDex* (manga title and plot in your language, when available) and *Manga Passion* (manga published in Germany, volume by volume). No key needed; for *Grand Comics Database* a free account (*Options → Online search*) raises the limit from 30 requests an hour to 2000 a day. Without an account that is about ten issues an hour: the program tells you when to try again, and the series already searched stay saved for a day.

**v3.18–3.19: the library at a glance, a smarter ComicsBox.** In the Library grid every cover shows its page count, and a green ✓ marks the comics that already have their info (ComicInfo.xml), so the ones still to do stand out. ComicsBox keeps the pages it has read on disk (issue pages and full series pages never expire), spaces its requests and says when it stopped halfway; in the search window you can tell it to *keep trying until the whole series is read* and to *download the page of every issue*, so a 300-issue series is then applied in one go. For anthology series (e.g. 100% Panini) it suggests the *StoryArc* («The Witcher»), to find the issues of one saga. Duplicates sent to the trash are written in the log and counted in a message.

**v3.17: grayscale, libraries, reports.** *ACTIONS → Convert to grayscale* turns every page black and white (for e-ink readers), and in *Options* black-and-white pages saved in color can be stored in grayscale, lighter. *Sort into folders* (right click in the Library) can now move comics into another library, with its folder pattern. The end-of-work summary has *Save report…* (a JSON with every comic and its SHA-256). On the command line: `--output-dir` leaves the originals untouched, `--manifest` writes the same report, and damaged archives that lost pages end with exit code 3.

**v3.16: Suwayomi.** Tick *Suwayomi* on a library in *Options → Libraries*: chapters named only `Chapter 12` take the series from the folder above, and on import the program asks when names look like Suwayomi chapters. Hundreds of comics no longer freeze the window at the end of the work.

**v3.15: EPUB and command line.** *Export as EPUB* makes an e-reader-ready EPUB of each CBZ (Kobo, Kindle, Komga), with series, authors and manga direction, and *Read on* now lists Kobo and Kindle e-readers. On a server, `ComicOptimizer --convert FOLDER --webp` converts without the window (see *Quick start*). On Debian, RAR files are read with `unar`.

**v3.14: now in English.** The whole program is also in English: you choose the language at the first start (later in *Options → Language*). At startup it also checks that 7-Zip, unrar and the libraries it needs are there, and offers to install them (on Linux with the package manager, otherwise it tells you where to download them).

Earlier versions: [CHANGELOG.md](CHANGELOG.md).

### ✨ Main features

***📚 Library***

* **Your collection in the program:** one or more libraries (e.g. Italian comics, manga, American comics), each with its own name, folder and folder pattern. Folder tree and thumbnails (also of all the subfolders together) with the page count and a green ✓ on the comics that have their info, with pages, Info and rename, Actions, Merge and Trash from the buttons or the right-click menu.
* **Library check:** duplicates (inside each library, even in different folders), damaged files and comics not in WebP. The first time it reads everything, then only new or changed files; a filter shows the problems of the whole library. The *Possible duplicates* filter also finds the same comic saved in different files (e.g. JPG and WebP) by comparing how a few pages look: it only shows them. *Not duplicates / keep all the copies* (right-click) stops marking the copies you want to keep.
* **Tidy folders:** comics moved by dragging them onto the tree, or into folders built from their info (`<Publisher>/<Series>`), automatically too after fixing them. Never any overwriting; moves can be undone from the History.

***🛠️ Universal standardization***

* **Full conversion:** import .pdf, .cbr, .rar, .zip, .cb7, .7z, .cbt and (comic) .epub files and turn them into the .cbz standard. Password-protected or DRM files, and text-only EPUBs, are reported in a message instead of disappearing.
* **WebP optimization:** drastically cut the size of your collection without sacrificing visual quality. In Options choose the quality and the device you read on: pages bigger than its screen are scaled down. Pages in JPEG 2000 (`.jp2`) and JPEG XL (`.jxl`), which almost no reader opens, are converted too.
* **Archive cleanup:** "junk" files like .DS_Store, __MACOSX or temporary files are removed automatically.

### 🧠 Intelligence and control

* **Duplicate analysis:** files with the same name (e.g. .cbr and .cbz) and archives with identical content (same page count and image sizes) are recognized as duplicates, even with different names. The analysis starts automatically when you add files.
* **Advanced Editor:** a built-in visual editor to reorder pages, delete bad scans or add new images to an existing archive. Double click a page to see it in large.
* **Image folders:** a folder that contains only images (in subfolders too) becomes a single comic, with the pages in natural order.
* **Merging comics:** several selected comics become a single CBZ, with the name and destination of your choice.
* **Info and rename:** metadata and name of one or more comics in a single window, with online search, preview and no overwriting.
* **System integration:** duplicates and replaced originals go to the system trash (send2trash, with gio trash as a fallback on Linux).
* **Six languages:** Italian, English, Brazilian Portuguese, Spanish, French and German; the interface language is chosen at the first start and can be changed in Options.

### 🔎 Online search: what comes from each source

<details>
<summary>Open the tables</summary>

| Field | ComicVine | ComicsBox | Metron | GCD | MyAnimeList | AniList | MangaDex | Manga Passion |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Series | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Year | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ ¹ |
| Number, Title | ✓ | ✓ | ✓ | ✓ | – | – | – | ✓ ¹ |
| Volume | start year | start year | 1, 2, 3… | – | – | – | – | – |
| Count | – | if ended | if ended | if ended | if known | if known | if known | if ended |
| Publisher | ✓ | ✓ | ✓ | ✓ | – | – | – | ✓ |
| Writer, Penciller | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Characters | ✓ | – | ✓ | ✓ | – | ✓ | – | – |
| Teams | ✓ | – | ✓ | – | – | – | – | – |
| StoryArc | – | from the title | ✓ | – | – | – | – | – |
| Format | – ² | ✓ in English | – ² | – ² | – ² | – ² | – ² | – ² |
| Summary | ✓ | ✓ + link | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ ¹ |
| LanguageISO | – | – | – | – | – | – | – | German |
| Alternate covers | ✓ | – | ✓ | – | – | – | – | – |

¹ Number, Title, Year and Summary only when you choose a volume, not the series.<br>
² If the title is only “HC”, “TPB” or similar, it becomes *Format*.

| Source | Access | Steps |
| --- | --- | --- |
| ComicVine | free key | search, issue page, then the series (publisher and start year) |
| ComicsBox | open | reads the pages of the site: search, issue, then the series (Volume, Count, Format) |
| Metron | free account | search, issue page, then the series (Count) |
| Grand Comics Database | open (30 requests an hour), or a free account | search for the series, list of its issues (Count, without reprints), issue page and cover |
| MyAnimeList | free Client ID | a single request |
| AniList, MangaDex | open | a single request |
| Manga Passion | open | search for the edition, list of its volumes, summary of the volume |

* **Count** is filled in only when the source says how many issues the series has in the end. ComicVine doesn't say whether a series has ended, so there is no Count from there.
* **Volume:** ComicVine gives the year of the original edition, ComicsBox the year of the Italian one, Metron a progressive number. If you use it in the folder names, it is best to always use the same source for a series.
* **ComicsBox:** at least 4 seconds between one request and the next. The pages stay on your disk, and the search looks there first.
* **MyAnimeList, AniList and MangaDex** know the series, not the single volumes: the number stays the one of your file.
* **Language:** Grand Comics Database looks first for the editions of your language's country; MangaDex gives title and plot in your language, when it has them.
* **ISBN:** if you type an ISBN, SBN (the catalog of Italian libraries) is used, whatever source is selected. It gives Series, Number, Title, Year, Publisher, authors, language and GTIN, with no cover and no plot. What is missing is taken from the ComicsBox pages already on your disk, if the comic is there.

</details>

### 📥 Download

Download it from the [Releases](https://github.com/Shuren81/ComicOptimizer/releases) page.

#### 🪟 Windows

Download the **ComicOptimizer-…-windows.zip** file, extract the WHOLE folder and run `ComicOptimizer.exe`. 7-Zip is already included, nothing else to install.

*Update app* downloads the new version, checks it, replaces the program folder and restarts it (from 4.4 on; from an older version, download the zip by hand once more). Your own files in the folder stay, and if something goes wrong the previous version comes back. If the folder can't be written to (e.g. *Program Files*), it opens the download page.

At the first start Windows may show "Windows protected your PC" because the executable is not signed: click **More info → Run anyway**.

On Windows the log is in `%LOCALAPPDATA%\ComicOptimizer\comicoptimizer.log`.

The Windows version is built automatically by GitHub Actions (`.github/workflows/build.yml`) for every new Release.

#### 🐧 Linux (AppImage)

Download the AppImage from the [Releases](https://github.com/Shuren81/ComicOptimizer/releases) page (or build it locally with `bash tools/build_appimage.sh`, see below). It updates itself with the *Update app* button. To run it:

```bash
./ComicOptimizer-*.AppImage
```

To read RAR files you need `p7zip-full` and `unrar`: at startup the program offers to install them. On Debian, where `unrar` is in non-free, it installs `unar` instead (free, reads RAR5 too).

The AppImage log is in `~/.local/state/ComicOptimizer/comicoptimizer.log`.

#### 🍎 macOS

Download the `.dmg` from [version 4.7.2](https://github.com/Shuren81/ComicOptimizer/releases/tag/v4.7.2), the latest one for Mac: `arm64` for Apple Silicon (M1 and later), `x86_64` for Intel. Open it and drag the app to *Applications*.

The app isn't signed, so the first time macOS blocks it: open **System Settings → Privacy & Security** and click **Open Anyway** (up to macOS 14, **right click → Open** is enough).

**Not every release has a Mac version.** A new one comes out only with new features or major fixes, not for fixes that concern only Windows or Linux. If the latest release has no `.dmg`, use the version linked here.
On a Mac *Update app* looks for the latest release that has the `.dmg` for your processor, and opens its page.

On a Mac the log is in `~/Library/Logs/ComicOptimizer`.

### 📦 Installation and requirements (Linux / from source)

Only PyQt6 and Pillow are needed to start the program, from the project folder:

```bash
pip install -r requirements.txt
```

(or just `pip install PyQt6 Pillow`). At every start the program checks the rest: if 7-Zip or unrar (to read archives and RAR files) or the Python libraries `pymupdf`, `send2trash`, `beautifulsoup4` and `pillow-jxl-plugin` are missing, it offers to install them (on Linux with apt, dnf or pacman, asking for your password), otherwise it explains how. You can also do it from *Options → External programs*. By hand on Ubuntu/Mint:

```bash
sudo apt install p7zip-full unrar      # Debian: unar instead of unrar
```

### 🛠️ Quick start

* **Start:** run `python3 main.py` from the project folder. The first time it asks for the language.
* **Library:** the window opens on your library (libraries are added in *Options*, the menu at the top switches between them). On the left the folder tree, on the right the thumbnails; *⌂ Entire library* goes back to the main folder. Classic selection: a click picks only that comic, Ctrl+click adds or removes, Shift+click a range, dragging on empty space draws a rectangle; double click for the pages; *📂 Open folder* (or the right-click menu) opens it in the file manager. *ACTIONS* (Repair/Convert CBZ, Convert to WebP, Move all to library, Trash duplicates) works on the selected comics, or on all the comics shown. Drag comics onto a folder in the tree to move them. In *Options*, *Check now* redoes the quick check (whole files, duplicates, WebP, ComicInfo) and *Full check* also reads every page; the filter menu shows the problems (duplicates next to the file that is kept). The *Search by name* field filters what you see; from the main folder it searches the whole library.
* **Options:** library folder and folder pattern, automatic moving, WebP quality, "Read on" (page reduction for your device), recompressing WebP pages, originals deleted or in the trash, processes, rename pattern, startup check, thumbnail size and language.
* **Import:** drop your files or folders anywhere in the window: *Info and rename* opens with all the comics of the work list (including those dropped earlier, one at a time): write the info, rename, then *Save info, convert and move ▸* converts them (to CBZ or WebP), moves them into the library and removes them from the list; *Next* shows the work list without converting instead (re-importing files already in the list reopens Info and rename anyway). Going back to the Library keeps the list: the *WORKSHOP (N)* button brings you back. The X in the work list goes back to the Library; in the Library it closes the whole program, asking first about unsaved changes and running jobs (*← LIBRARY* goes back to the library, which reappears by itself when the list empties). Files with unsupported extensions are not imported. A folder of only images becomes a comic: pages follow natural order, first the folder's images then those of the subfolders (if there are both, the app asks whether the loose images go before or after). In mixed folders (images plus archives or PDFs) only the archives are imported.
* **Analysis:** done automatically. Each comic shows its state: to fix, ok, repaired, converted, duplicate or damaged.
* **Selection:** click the cards to select them, or drag the mouse over the grid to select many with a rectangle (with Ctrl the rectangle removes them; near the edge the grid scrolls by itself). Shift+click selects a range, "Select all" or `Ctrl+A` selects them all; with a selection the button becomes "Deselect all" (or `Esc`). With a selection "Rename", "Move to library" and "Trash" appear, with at least two comics "Merge" too; "ACTIONS" (Repair/Convert CBZ, Convert to WebP, Move all to library, Trash duplicates) works on the selected comics, or on all the suitable comics in the list. Right-clicking a card shows the same actions.
* **Convert or merge only:** in the Library, *WORKSHOP ▸* opens the work list, empty too: comics dropped there skip *Info and rename*, ready to convert or merge (like the old ComicOptimizer).
* **Merge:** "Merge" starts from the natural name order; drag the comics in the list to change it (the first one gives the cover); a tick chooses whose info to keep, and hovering a comic shows its info. Choose name and destination, then "Merge" or "Merge and convert" (WebP). The originals go to the trash only after the new CBZ is verified.
* **Optimization:** choose whether to repair the files (uniform page numbers and conversion to .CBZ) or convert the pages to WebP to save space (or to JPG, if your reader can't open WebP).
* **Page order:** for each file you can change the page order, add new pages and/or remove some. Page numbers are adjusted. Double click a page to see it in large (← → arrows or ◀ ▶ buttons to browse, Esc to close). New pages are added at the end: **remember to move them by hand to the position you want**.
* **Info and rename:** double click the name on the card, the `F2` key or the "INFO AND RENAME" button. Change the fields (with several files selected, an empty field is left alone), or search online. The pattern builds the name from the fields: the buttons add and remove the placeholders. "Save metadata" writes the ComicInfo.xml; a CBR, a PDF or a folder becomes a CBZ. Renames can be undone from the history.
* **Searching several comics in a row:** with *Apply automatically…* on, if only one result has the file's series and number its info is applied and the next one starts; it stops only on doubtful cases.
* **YACReader doesn't show the info?** YACReader reads the ComicInfo.xml only when a comic enters its library, and only if importing info from ComicInfo.xml is on in its settings. Turn it on and have it reread the info (or remove and re-add the comic).
* **Export as EPUB:** in *ACTIONS* or the right-click menu, an EPUB of each CBZ in a folder you choose, for e-readers (Kobo, Kindle with Send to Kindle, Komga sending to Kobo). WebP pages become JPEG; *Options → EPUB export for e-readers* has a fixed folder, page size, grayscale and one subfolder per series. Comics without info: it asks whether to write it first. The CBZ stays as it is.
* **Command line (Linux):** without the window, for servers and cron:
  ```bash
  ./ComicOptimizer-x86_64.AppImage --convert /comics/new --webp --side 1448 --quality 85
  ```
  `--jpg` instead of `--webp` converts to JPG. Without either, comics are only repaired as CBZ. The originals go to the trash after the new comic is verified; where there is no trash (often on servers) they stay as `.bak`, unless you add `--delete-originals`. With `--output-dir FOLDER` the new files go there (same subfolders) and the originals are not touched; `--manifest FILE.json` writes a report of every comic (result, pages, size, SHA-256); `--grayscale` stores black-and-white pages in grayscale. `--help` lists everything. Exit code: 0 all fine, 1 some errors, 2 nothing to do, 3 some damaged archives lost pages (originals kept).
* **Log:** the "Log" button (or the `L` key) opens the log window, with a level filter, search and a "Save" button. The log is always in Italian.

### 🧩 Project structure

```
main.py                   entry point
comicoptimizer/
  config.py               version, constants, paths (APP_VERSION is changed here)
  logsetup.py             log to file, console and log window
  utils.py                trash, 7z/unrar, names, temporary folders, formatting, dependencies
  doppioni.py             possible duplicates (JPG and WebP), copies to keep
  pdf.py                  PDF support (PyMuPDF)
  archives.py             reading, checking and extracting archives
  images.py               preparing and converting pages (WebP...)
  cbz.py                  creating and verifying CBZ files, ComicInfo.xml
  epub_export.py          CBZ → EPUB for e-readers (Export as EPUB)
  cli.py                  command line (--convert), without the window
  workers.py              worker threads (import, analysis, processing...)
  style.py                style sheet (QSS)
  dialogs.py              log window, stop, merge, history, welcome, language choice, generic widgets
  metadata_dialog.py      Info and rename window, online search
  comicinfo.py            reading and writing ComicInfo.xml, names from patterns
  ricerca.py              search sources: ComicVine, MyAnimeList, AniList, ComicsBox, Metron, GCD, MangaDex, Manga Passion, SBN (ISBN)
  card.py                 a comic's card in the grid
  editor.py               advanced page editor
  library.py              Library: tree, thumbnails, check, moves into folders
  opzioni.py              Options window (libraries, WebP conversion, Info and rename, language)
  aggiorna.py             version check on GitHub and AppImage update
  lingua.py               interface language: tr(), the list of languages
  en.py, pt_br.py, es.py, fr.py, de.py   the translations, one file per language
  main_window.py          main window
  app.py                  Qt application startup, language choice at the first start
tests/                    automated tests, one per area (venv/bin/python tests/test_library.py, test_lingua.py, ...)
tools/make_banner.py      generates the banner (comicoptimizer_banner.png)
tools/make_drop_art.py    generates the empty-list artwork (comicoptimizer_drop.png)
tools/make_inverno.py     generates the winter theme artwork
tools/build_appimage.sh   builds the AppImage locally
tools/build_windows.ps1   builds the Windows exe locally
tools/build_macos.sh      builds the macOS app (DMG) on a Mac
.github/workflows/        automatic Windows build, when a Release is published
```

The code and its comments are in Italian: in the code the Italian texts are the keys, and each language file (`en.py`, `pt_br.py`, `es.py`, `fr.py`, `de.py`) maps them to its language. For a new language: its file, plus one entry in `LINGUE` and one in `TESTI` (`lingua.py`).

**Building locally** (without GitHub):

* **AppImage (Linux):** from the project folder, with the `venv` ready: `bash tools/build_appimage.sh`. The first time it downloads `appimagetool`. The result is `ComicOptimizer-v<version>-x86_64.AppImage`. An AppImage built on a recent system only starts on the same or newer systems.
* **Windows:** you need a Windows PC with Python 3.12 (from python.org, with "Add python.exe to PATH") and 7-Zip (from 7-zip.org). From PowerShell in the project folder: `powershell -ExecutionPolicy Bypass -File tools\build_windows.ps1`. The result is `ComicOptimizer-v<version>-windows.zip` (the exe is also in `dist\ComicOptimizer`).
* **macOS:** you need a Mac with Python 3.12 (installer from python.org) and 7-Zip for macOS: download the "macOS" archive from [7-zip.org](https://www.7-zip.org/download.html) and extract it into `tools/7zip-mac/` (it must contain `7zz` and `License.txt`; 7-Zip also reads RAR files, `unrar` is not needed). From the Terminal in the project folder: `bash tools/build_macos.sh`. The result is `ComicOptimizer-v<version>-macos-<arm64|x86_64>.dmg`: the app works on Macs with the same processor (Apple Silicon or Intel) as the one that built it. It is not signed: on another Mac, the first time macOS blocks it: open **System Settings → Privacy & Security** and click **Open Anyway** (up to macOS 14, **right click → Open** is enough). The log is in `~/Library/Logs/ComicOptimizer`.

The Windows script uses the same options as the automatic build on GitHub (`.github/workflows/build.yml`).

### 🛡️ Privacy and security

**100% local:** no data or image is uploaded to external servers. Everything happens on your PC. First exception, only if you use it: the *Online search* (Info and rename window) sends to the chosen source (ComicVine, MyAnimeList, AniList, ComicsBox, Metron, Grand Comics Database, MangaDex or Manga Passion) **the text you see and confirm**, with your API key or account if the source needs one, and downloads its entries and covers (ComicsBox pages stay in a local cache, `comicsbox.sqlite` next to the log: issue pages and full series pages for good, searches and the newest page of a series for a day; Grand Comics Database series are kept there for a day too). Never the files or their path. A second exception, again only if you choose it: after an error the program may offer to send the log to the developer (to their Telegram bot; it holds the names of comics and folders, never the comics, and your home folder becomes `~`). It is sent only if you press *Send*, and *Show what will be sent* lets you see all of it first. Turn it off in *Options → Log*. Third exception: *Update app*, when you press it, asks GitHub for the latest version, and what the program is missing is downloaded only if you agree to install it. Apart from these cases, the app does not use the Internet. If you search by ISBN, only the ISBN is sent, to SBN (`opac.sbn.it`), the catalog of Italian libraries.

**Resilience:** if you stop a job, your original files stay intact: they go to the trash only after the new archive has been created and verified. If the trash is not available (for example on a network disk) the original stays where it is: nothing is ever deleted for good, unless you choose it in Options (and even then only after the new CBZ is verified). Temporary folders are always cleaned up.

### ✍️ Author's note

"ComicOptimizer was born to bring order to digital chaos.

Special thanks to my wife, the writer [Keyla Damaer](https://keyladamaer.com/), for her constant support."

### 🤖 Thanks to AI

This project was written with the help of artificial intelligence, and there is nothing to hide:

* **Gemini** helped with the first versions, answering existential questions about code at three in the morning.
* **Claude** (Anthropic) wrote, rewrote and tested much of the code from 2.6 on: fixes, multi-core WebP conversion, faster PDFs, the new interface, the Windows and Linux versions, the split into modules and the English version. It also deleted a whole feature without complaining, when we changed our minds.

The ideas, decisions and testing are Michele's: the AI writes the code and now and then makes a suggestion.

### ☕ Support the project

ComicOptimizer is free. If you find it useful you can support it with [GitHub Sponsors](https://github.com/sponsors/Shuren81), [PayPal](https://www.paypal.com/paypalme/michelebancheri) or [Ko-fi](https://ko-fi.com/shuren81).

### 📜 License

[GNU GPL version 3](LICENSE): you can use, study, modify and redistribute ComicOptimizer, under the same license. It is provided as is, without warranty.

***Made with ❤️ for comic collectors.***
