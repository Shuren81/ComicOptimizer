![ComicOptimizer](comicoptimizer_banner.png)

**English** · [Italiano](README.it.md)

### 📚 ComicOptimizer v3.14.0

The complete tool to manage, repair and optimize your digital comic library.

Built with passion by **Michele** *"Shuren"* **Bancheri**, ComicOptimizer was born to turn messy, heavy collections into smooth, standardized libraries ready for any reader.

### 🆕 What's new

**v3.14: now in English.** The whole program is also in English: you choose the language at the first start (later in *Options → Language*). At startup it also checks that 7-Zip, unrar and the libraries it needs are there, and offers to install them (on Linux with the package manager, otherwise it tells you where to download them).

**v3.13: one pass for new files.** Drop the comics, write their info and rename them in *Info and rename* (CBR, PDF and folders too: their info waits for the conversion), then **Save info and Convert ▸** (with the *To WebP* switch, green when on) does it all at once: one conversion per comic with the chosen info and name, the move into the library, and the comics done leave the work list.

**v3.13.4: ComicsBox links.** In the Online search with ComicsBox you can paste the link of an entry found in the browser: *Search* opens that one directly, ready for *Apply*.

**v3.11: info first, then the work.** Comics dropped in the window open *Info and rename* right away (the info is needed to move them into the library after the conversion); *Next ▸ Work list* goes to the conversion. The online search also works with several comics selected, one at a time (*Apply* moves to the next, *Skip* leaves it), and ignores leading zeros in the number ("Green Lantern 040" searches for 40).

**v3.10: quick check.** The library check no longer reads every page: it verifies the files are whole, finds duplicates and comics to convert, and notes which ones have a ComicInfo.xml (new *Without info* filter). Minutes instead of hours. The *Full check* (in Options) reads every page, one file at a time on spinning disks.

**v3.9: search and duplicates side by side.** In the Library a field searches by name among the comics shown (from the main folder, in the whole library). With the Duplicates filter each copy sits next to the comic that is kept, and the groups have alternating backgrounds.

**v3.7: several libraries.** In Options choose how many libraries you have (e.g. Italian comics, manga, American comics), each with its name, folder and folder pattern; a menu switches between them. Name and pattern live in a hidden file (`.comicoptimizer.json`) in the library folder. The check covers them all and warns that the first time is very long.

**v3.6: Options.** The Options button gathers the settings: WebP quality, **"Read on"** (pages bigger than the screen of your iPad, tablet or phone are scaled down: much lighter files, same sharpness), recompressing WebP pages, originals deleted or moved to the trash, processes, rename pattern, startup check and thumbnail size. The job summary shows the page size, before and after.

**v3.5: Library.** The window opens on your library: folder tree and thumbnails, pages and Info and rename with a double click, right-click menu, comics moved by dragging them onto folders. At startup it checks for duplicates, damaged files and comics not in WebP (after the first time, only the files that changed). With *Sort into folders* comics go into folders built from their info, like `<Publisher>/<Series>`, even on their own after being fixed. Files dropped anywhere open the work list.

**v3.4.1: Update app.** The button at the bottom shows the version in use and checks GitHub for a newer one: on Linux the AppImage updates itself, on Windows and macOS the release page opens.

**v3.4.0: Info and rename, one window.** The INFO AND RENAME button (or `F2`, or a double click on the name) opens one window for metadata and name. Every ComicInfo.xml field, on several files at once too (`≠` marks differing values), with online search on ComicVine, MyAnimeList, AniList and ComicsBox and extraction from the name. The new name is built from the metadata with a pattern like `<Series> - <Number> - <Title>`: field buttons turn green when in use and a second click removes them. CBZ files are saved instantly; other formats get converted. Renames can be undone from the history.

**v3.3.0: CB7, EPUB and rename history.** CB7 (7-Zip) files and comic EPUBs are imported too, with the pages in reading order and the book's info (title, series, author, language) ready for the ComicInfo.xml. Renames are kept in a history on disk (🕘 Renames): they can be undone even after closing the program.

**v3.2.0: comic info.** The INFO button writes the ComicInfo.xml file (series, number, title, year, author, publisher, language, manga) that Komga, Kavita and YACReader read. The info is filled in from an existing ComicInfo or from the name; with a pattern the comic also gets a new name, built from the info.

**v3.1.0: tagging parts of the name.** In the Rename window you select part of the name with the mouse and right-click to say what it is (Title, Number, Year, Author, Publisher, Edition, Language, P1, P2…): the rule applies to every file in the window, even with titles of different length.

**v3.0.0: rename.** Rename one or more comics from the app (double click on the name, F2 or the "Rename" button), with a free pattern like `<p1> - #<num> - <p3>`, the "_ → space" and "Title Case" keys, and a preview before touching the files. **New look:** cyberpunk banner at the top, no more drop box (files can be dropped anywhere in the window) and a list that clears itself when all the comics are converted. **Easier selection:** drag the mouse to select with a rectangle (the grid scrolls by itself), "Select all" or `Ctrl+A`.

**v2.9.0: preview, folders and merging.** In the editor a double click opens the page in large (← → arrows to browse). A folder of images dropped in the app becomes a comic. With "Merge selected" several comics, even of different formats, become a single CBZ.

**v2.8.0: reorganized code.** The program is now split into several modules (see [Project structure](#-project-structure)) instead of one huge file. Nothing changes in use, but developing and fixing gets easier.

**v2.7: new interface.** Rounded buttons, thin scroll bars and a consistent style across the app. The top bar adapts to the visible buttons, the "Analyze" button is gone (analysis starts by itself) and the log's save button is simply called "Save".

**v2.6: safer and faster.**

* **Originals kept safe:** the new CBZ is verified (integrity and page count) before the original is touched, and the original goes to the trash instead of being deleted.
* **No lost pages:** very light pages (blank, credits, simple WebP) are no longer discarded.
* **Metadata kept:** the ComicInfo.xml file stays in the archive (useful for Komga, Kavita, YACReader...).
* **Multi-core WebP conversion:** much faster on large collections. Pages already in WebP are not recompressed and, if the WebP is heavier than the original, the page stays as it is.
* **Better, faster PDFs:** scanned pages are extracted at their original quality; the others are rendered as JPEG (much lighter than the old PNG). Long PDFs use several cores.
* **Duplicates by content:** recognized even with different names.
* **End of job:** summary with space saved and time taken, system notification and sound (can be turned off with "🔔 Alerts").
* **Windows and Linux:** Windows executable (7-Zip included) and Linux AppImage, built automatically.

The full details are in [CHANGELOG.md](CHANGELOG.md).

### 🚀 What's new in v2.0+

**Version 2.0** was a turning point for the project:

* **Native PDF support:** smooth PDF to CBZ conversion with high-fidelity image extraction.
* **Turbo engine:** optimized memory handling and doubled processing speed.
* **Asynchronous interface:** thanks to advanced threading, the UI stays responsive even while scanning thousands of files.
* **Conflict handling:** a smart system to decide whether to overwrite, rename or skip existing files.

### ✨ Main features

***📚 Library***

* **Your collection in the program:** one or more libraries (e.g. Italian comics, manga, American comics), each with its own name, folder and folder pattern. Folder tree and thumbnails (also of all the subfolders together), with pages, Info and rename, Fix, Merge and Trash from the buttons or the right-click menu.
* **Library check:** duplicates (even in different folders), damaged files and comics not in WebP. The first time it reads everything, then only new or changed files; a filter shows the problems of the whole library.
* **Tidy folders:** comics moved by dragging them onto the tree, or into folders built from their info (`<Publisher>/<Series>`), automatically too after fixing them. Never any overwriting; moves can be undone from the History.

***🛠️ Universal standardization***

* **Full conversion:** import .pdf, .cbr, .rar, .zip, .cb7, .7z and (comic) .epub files and turn them into the .cbz standard. Password-protected or DRM files, and text-only EPUBs, are reported in a message instead of disappearing.
* **WebP optimization:** drastically cut the size of your collection without sacrificing visual quality. In Options choose the quality and the device you read on: pages bigger than its screen are scaled down.
* **Archive cleanup:** "junk" files like .DS_Store, __MACOSX or temporary files are removed automatically.

### 🧠 Intelligence and control

* **Duplicate analysis:** files with the same name (e.g. .cbr and .cbz) and archives with identical content (same page count and image sizes) are recognized as duplicates, even with different names. The analysis starts automatically when you add files.
* **Advanced Editor:** a built-in visual editor to reorder pages, delete bad scans or add new images to an existing archive. Double click a page to see it in large.
* **Image folders:** a folder that contains only images (in subfolders too) becomes a single comic, with the pages in natural order.
* **Merging comics:** several selected comics become a single CBZ, with the name and destination of your choice.
* **Info and rename:** metadata and name of one or more comics in a single window, with online search, preview and no overwriting.
* **System integration:** duplicates and replaced originals go to the system trash (send2trash, with gio trash as a fallback on Linux).
* **Italian and English:** the interface language is chosen at the first start and can be changed in Options.

### 📥 Download

Download it from the [Releases](https://github.com/Shuren81/ComicOptimizer/releases) page.

#### 🪟 Windows

Download the **ComicOptimizer-…-windows.zip** file, extract the WHOLE folder and run `ComicOptimizer.exe`. 7-Zip is already included, nothing else to install.

At the first start Windows may show "Windows protected your PC" because the executable is not signed: click **More info → Run anyway**.

On Windows the log is in `%LOCALAPPDATA%\ComicOptimizer\comicoptimizer.log`.

#### 🐧 Linux (AppImage)

Download the AppImage from the [Releases](https://github.com/Shuren81/ComicOptimizer/releases) page (or build it locally with `bash tools/build_appimage.sh`, see below). It updates itself with the *Update app* button. To run it:

```bash
./ComicOptimizer-*.AppImage
```

To read RAR files you need `p7zip-full` and `unrar`: at startup the program offers to install them.

The AppImage log is in `~/.local/state/ComicOptimizer/comicoptimizer.log`.

The Windows version is built automatically by GitHub Actions (`.github/workflows/build.yml`) for every new Release.

### 📦 Installation and requirements (Linux / from source)

**1. System dependencies (Linux/Ubuntu/Mint)**

To handle archives and PDF files, open the terminal and install:

```bash
sudo apt update
sudo apt install p7zip-full unrar
```

**2. Python dependencies**

Install the required libraries with pip, from the project folder:

```bash
pip install -r requirements.txt
```

(or by hand: `pip install PyQt6 Pillow pymupdf send2trash`)

### 🛠️ Quick start

* **Start:** run `python3 main.py` from the project folder. The first time it asks for the language.
* **Library:** the window opens on your library (libraries are added in *Options*, the menu at the top switches between them). On the left the folder tree, on the right the thumbnails; *⌂ Whole library* goes back to the main folder. Classic selection: a click picks only that comic, Ctrl+click adds or removes, Shift+click a range, dragging on empty space draws a rectangle; double click for the pages; *📂 Open folder* (or the right-click menu) opens it in the file manager. *ACTIONS* (Repair/Convert CBZ, Convert WebP, Put them all in the library, Trash duplicates) works on the selected comics, or on all the comics shown. Drag comics onto a folder in the tree to move them. In *Options*, *Check now* redoes the quick check (whole files, duplicates, WebP, ComicInfo) and *Full check* also reads every page; the filter menu shows the problems (duplicates next to the file that is kept). The *Search by name* field filters what you see; from the main folder it searches the whole library.
* **Options:** library folder and folder pattern, automatic moving, WebP quality, "Read on" (page reduction for your device), recompressing WebP pages, originals deleted or in the trash, processes, rename pattern, startup check, thumbnail size and language.
* **Import:** drop your files or folders anywhere in the window: *Info and rename* opens with all the comics of the work list (including those dropped earlier, one at a time): write the info, rename, then *Save info and Convert ▸* converts them (to CBZ or WebP), moves them into the library and removes them from the list; *Next* shows the work list without converting instead (re-importing files already in the list reopens Info and rename anyway). Going back to the Library keeps the list: the *WORK (N)* button brings you back. The X in the work list goes back to the Library; in the Library it closes the whole program, asking first about unsaved changes and running jobs (*← LIBRARY* goes back to the library, which reappears by itself when the list empties). Files with unsupported extensions are not imported. A folder of only images becomes a comic: pages follow natural order, first the folder's images then those of the subfolders (if there are both, the app asks whether the loose images go before or after). In mixed folders (images plus archives or PDFs) only the archives are imported.
* **Analysis:** done automatically. Each comic shows its state: to fix, ok, repaired, converted, duplicate or damaged.
* **Selection:** click the cards to select them, or drag the mouse over the grid to select many with a rectangle (with Ctrl the rectangle removes them; near the edge the grid scrolls by itself). Shift+click selects a range, "Select all" or `Ctrl+A` selects them all; with a selection the button becomes "Deselect all" (or `Esc`). With a selection "Rename", "Move to library" and "Trash" appear, with at least two comics "Merge" too; "ACTIONS" (Repair/Convert CBZ, Convert WebP, Put them all in the library, Trash duplicates) works on the selected comics, or on all the suitable comics in the list. Right-clicking a card shows the same actions.
* **Merge:** "Merge" joins the comics in natural name order. Choose name and destination, then "Merge" or "Merge and convert" (WebP). The originals go to the trash only after the new CBZ is verified.
* **Optimization:** choose whether to repair the files (uniform page numbers and conversion to .CBZ) or convert the pages to WebP to save space.
* **Page order:** for each file you can change the page order, add new pages and/or remove some. Page numbers are adjusted. Double click a page to see it in large (← → arrows or ◀ ▶ buttons to browse, Esc to close). New pages are added at the end: **remember to move them by hand to the position you want**.
* **Info and rename:** double click the name on the card, the `F2` key or the "INFO AND RENAME" button. Change the fields (with several files selected, an empty field is left alone), or search online. The pattern builds the name from the fields: the buttons add and remove the placeholders. "Save metadata" writes the ComicInfo.xml; a CBR, a PDF or a folder becomes a CBZ. Renames can be undone from the history.
* **Log:** the "Log" button (or the `L` key) opens the log window, with a level filter, search and a "Save" button. The log is always in Italian.

### 🧩 Project structure

```
main.py                   entry point
comicoptimizer/
  config.py               version, constants, paths (APP_VERSION is changed here)
  logsetup.py             log to file, console and log window
  utils.py                trash, 7z/unrar, names, temporary folders, formatting, dependencies
  pdf.py                  PDF support (PyMuPDF)
  archives.py             reading, checking and extracting archives
  images.py               preparing and converting pages (WebP...)
  cbz.py                  creating and verifying CBZ files, ComicInfo.xml
  workers.py              worker threads (import, analysis, processing...)
  style.py                style sheet (QSS)
  dialogs.py              log window, stop, merge, history, welcome, language choice, generic widgets
  metadata_dialog.py      Info and rename window, online search
  comicinfo.py            reading and writing ComicInfo.xml, names from patterns
  ricerca.py              search sources: ComicVine, MyAnimeList, AniList, ComicsBox, Metron, GCD
  card.py                 a comic's card in the grid
  editor.py               advanced page editor
  library.py              Library: tree, thumbnails, check, moves into folders
  opzioni.py              Options window (libraries, WebP conversion, Info and rename, language)
  aggiorna.py             version check on GitHub and AppImage update
  lingua.py, en.py        interface language: tr() and the English translations
  main_window.py          main window
  app.py                  Qt application startup, language choice at the first start
tests/                    automated tests, one per area (venv/bin/python tests/test_library.py, test_lingua.py, ...)
tools/make_banner.py      generates the banner (comicoptimizer_banner.png)
tools/make_drop_art.py    generates the empty-list artwork (comicoptimizer_drop.png)
tools/build_appimage.sh   builds the AppImage locally
tools/build_windows.ps1   builds the Windows exe locally
tools/build_macos.sh      builds the macOS app (DMG) on a Mac
.github/workflows/        automatic Windows build, when a Release is published
```

The code and its comments are in Italian: in the code the Italian texts are the keys, and `en.py` maps them to English.

**Building locally** (without GitHub):

* **AppImage (Linux):** from the project folder, with the `venv` ready: `bash tools/build_appimage.sh`. The first time it downloads `appimagetool`. The result is `ComicOptimizer-v<version>-x86_64.AppImage`. An AppImage built on a recent system only starts on the same or newer systems.
* **Windows:** you need a Windows PC with Python 3.12 (from python.org, with "Add python.exe to PATH") and 7-Zip (from 7-zip.org). From PowerShell in the project folder: `powershell -ExecutionPolicy Bypass -File tools\build_windows.ps1`. The result is `ComicOptimizer-v<version>-windows.zip` (the exe is also in `dist\ComicOptimizer`).
* **macOS:** you need a Mac with Python 3.12 (installer from python.org) and 7-Zip for macOS: download the "macOS" archive from [7-zip.org](https://www.7-zip.org/download.html) and extract it into `tools/7zip-mac/` (it must contain `7zz` and `License.txt`; 7-Zip also reads RAR files, `unrar` is not needed). From the Terminal in the project folder: `bash tools/build_macos.sh`. The result is `ComicOptimizer-v<version>-macos-<arm64|x86_64>.dmg`: the app works on Macs with the same processor (Apple Silicon or Intel) as the one that built it. It is not signed: on another Mac, open it the first time with **right click → Open**. The log is in `~/Library/Logs/ComicOptimizer`.

The Windows script uses the same options as the automatic build on GitHub (`.github/workflows/build.yml`).

### 🛡️ Privacy and security

**100% local:** no data or image is uploaded to external servers. Everything happens on your PC. The only exception, and only if you use it: the *Online search* (Info and rename window) sends to the chosen source (ComicVine, MyAnimeList, AniList, ComicsBox, Metron or Grand Comics Database) **the text you see and confirm**, with your API key if the source needs one, and downloads its entries and covers (ComicsBox pages stay in a local cache, `comicsbox.sqlite` next to the log, for 14 days). Never the files or their path. Without opening it the app does not use the Internet. A second exception, again only if you choose it: after an error the program may offer to send the log to the developer (to their Telegram bot; it holds the names of comics and folders, never the comics, and your home folder becomes `~`). It is sent only if you press *Send*, and *Show what I send* lets you see all of it first. Turn it off in *Options → Log*.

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
