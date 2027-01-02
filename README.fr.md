<div align="center">

![ComicOptimizer](comicoptimizer_banner.png)

### 📚 ComicOptimizer v4.8.1

**L'outil complet pour gérer, réparer et optimiser votre bibliothèque de BD numériques.**

Gratuit et open source. Sans publicité ni télémétrie : vos BD ne quittent jamais votre ordinateur.

<a href="LICENSE"><img alt="GPL-3.0" src="https://img.shields.io/badge/licence-GPL--3.0-7b7ff0"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="version" src="https://img.shields.io/github/v/release/Shuren81/ComicOptimizer?label=version&amp;color=2ea879"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="Windows" src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078d4"></a>
<a href="https://github.com/Shuren81/ComicOptimizer/releases/latest"><img alt="Linux" src="https://img.shields.io/badge/Linux-AppImage-f0b92b?logo=linux&amp;logoColor=white"></a>
<a href="#-macos"><img alt="macOS" src="https://img.shields.io/badge/macOS-Apple%20Silicon%20%7C%20Intel-111111?logo=apple"></a>
<a href="#-fonctions-principales"><img alt="6 langues" src="https://img.shields.io/badge/langues-6-7a3fc0"></a>

**[Téléchargement](#-téléchargement)** · [Fonctions](#-fonctions-principales) · [Captures d'écran](#screenshots) · [Confidentialité](#️-confidentialité-et-sécurité) · [Nouveautés](#-nouveautés)

[English](README.md) · [Italiano](README.it.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · **Français** · [Deutsch](README.de.md)

</div>

Développé avec passion par **Michele** *"Shuren"* **Bancheri**, ComicOptimizer est né pour transformer des collections lourdes et en désordre en bibliothèques légères, standardisées et prêtes pour n'importe quel lecteur.

<a id="screenshots"></a>

![Bibliothèque](docs/schermate/fr/libreria.png)

<img src="docs/schermate/fr/info.png" alt="Infos et renommage" width="49%"> <img src="docs/schermate/fr/lavoro.png" alt="Liste de travail" width="49%">

### 🆕 Nouveautés

**v4.8 : des valeurs au choix, et les séries avec leur année.** Dans les *Options*, la qualité et le grand côté des pages ont maintenant aussi *Valeur personnalisée*, à côté des choix tout prêts. La recherche en ligne remplit aussi *Count* (le nombre de numéros, seulement pour les séries terminées) et, depuis ComicVine et ComicsBox, *Volume* (l'année où la série a commencé) : avec le nouveau bouton `+Volume`, `<Publisher>/<Series> (<Volume>)` sépare les séries qui portent le même nom. Les messages avec une liste de fichiers se lisent mieux, les fichiers `.cbt` et les pages JPEG XL (`.jxl`) s'ouvrent aussi, et la fenêtre se rouvre agrandie si vous l'avez fermée ainsi.

**v4.7 : un dossier pour les volumes uniques.** Avec `<Series> (<Publisher>)`, chaque volume unique avait un dossier pour lui seul. Dans *Options → Bibliothèques*, vous pouvez maintenant remplir *Volumes uniques*, par exemple `Volumes uniques (<Publisher>)` : les BD sans numéro et seules dans leur série y vont, avec le rangement en dossiers comme avec le déplacement automatique. Quand la deuxième de la même série arrive, elle va dans son propre dossier. Vide, rien ne change. Et jusqu'au 6 janvier, la fenêtre de bienvenue fête le Nouvel An. 🎆

**v4.6 : la recherche dans *Infos et renommage*.** La recherche en ligne ne s'ouvre plus dans une fenêtre à part : elle prend la place des champs, avec la liste des BD toujours à gauche et les deux couvertures à droite. Celle du fichier est verte et celle trouvée est jaune ; si vous la prenez et activez *Utiliser comme couverture principale*, elle devient verte, et l'ancienne indique à quelle page elle va. *Retour aux champs* ferme seulement la recherche. Les couvertures se prennent maintenant aussi pour les PDF, les CBR et les dossiers : elles entrent dans le nouveau CBZ avec *Enregistrer les infos, convertir et déplacer ▸*. La Bibliothèque et l'Atelier ont maintenant la même largeur, avec une couverture de plus par ligne. Dans les *Options*, vous choisissez si *Utiliser comme couverture principale* est activé ou non au départ. Quand une source donne comme titre seulement le type de volume (*HC*, *TPB*…), il va maintenant dans *Format* et le titre reste vide. Les recueils (*Vol. 1: …*) ne prennent plus le numéro d'un fascicule.

**v4.5 : couvertures alternatives.** Dans la recherche en ligne, les flèches ◀ ▶ sous la couverture parcourent toutes celles que ComicVine ou Metron possèdent pour le numéro. *Tout prendre* ou *Prendre la sélection* les ajoute au CBZ à l'enregistrement : après la première page, à partir de la 2, ou devant si vous activez *Utiliser comme couverture principale*. La couverture de la BD reste toujours. Dans une BD en WebP, elles passent aussi en WebP. Les images de ComicVine peuvent aussi contenir des pages intérieures : jetez un œil avant de tout prendre.

**v4.4 : recherche par ISBN.** Tapez ou collez l'ISBN d'un volume dans le champ de recherche (10 ou 13 chiffres, avec ou sans tirets), quelle que soit la source : série, titre, éditeur, année et auteurs viennent de SBN, le catalogue des bibliothèques italiennes, et le numéro des pages de ComicsBox déjà sur le disque, si l'album y est. L'ISBN est enregistré dans le nouveau champ *GTIN*. Cela vaut pour les volumes publiés en Italie ; les numéros vendus en kiosque n'ont pas d'ISBN. La conversion en niveaux de gris et l'export en EPUB sont aussi beaucoup plus rapides. Sur ComicsBox, vous pouvez aussi coller le lien d'un auteur (`comicsbox.it/autore/…`) : la recherche affiche toutes ses œuvres cataloguées, avec éditeur et date. Ou appuyez sur *Chercher un auteur…* et tapez le nom : cela marche sur ComicsBox, ComicVine, Metron, AniList, MangaDex et Manga Passion ; si les œuvres sont des séries, vous choisissez ensuite le numéro. Pour ne traiter que les CBR, choisissez le filtre *CBR seulement* dans la Bibliothèque (il vaut pour le dossier ouvert et ses sous-dossiers) ou appuyez sur *Sélectionner les CBR* dans la liste de travail ; pendant le travail, le programme indique à quelle BD il en est, par exemple [3/120]. Là où il n'y a pas de corbeille, comme sur les disques réseau (NAS), les doublons peuvent aller dans un dossier *TRASH* de la bibliothèque, que le programme n'analyse plus : vous le videz quand vous voulez. Là, vous pouvez aussi les supprimer définitivement, après une vérification de la copie gardée. Au premier démarrage, le programme propose d'activer le dossier *TRASH* pour tout ce qu'il retire là où il n'y a pas de corbeille (y compris les originaux après une conversion) ; cela se change dans les *Options*. Pensez à le vider après l'avoir vérifié.

**v4.3 : ComicsBox cherche d'abord sur le disque.** La recherche regarde d'abord les pages de ComicsBox déjà enregistrées sur le disque, par série, titre et numéro, même avec une correspondance partielle ; elle ne va sur le site que si elle ne trouve rien, ou avec *Rechercher sur le site*. Choisir une série ouvre la liste de ses numéros (numéro, titre, date), avec le plus proche du fichier déjà sélectionné.

**v4.2 : conversion en JPG.** *ACTIONS → Convertir en JPG*, dans la Bibliothèque et dans l'Atelier, passe toutes les pages en JPG : pour les liseuses qui n'ouvrent pas le WebP, ou pour les BD dont les images sont dans des formats différents. La qualité et la taille *Lire sur* sont celles choisies pour le WebP, et les pages déjà en JPG sont copiées sans perte de qualité.

**v4.1 : thème d'hiver.** De décembre à février, le programme prend tout seul ses couleurs d'hiver (bleu nuit, glace et or, avec de la neige sur le titre) ; du 1er décembre au 6 janvier, les guirlandes et les bonnets de Noël sont aussi de sortie. Dans *Options → Apparence*, vous pouvez le garder toute l'année (*Hiver*) ou jamais (*Classique*). Cette version apporte aussi environ 360 corrections de textes et de nombreux problèmes résolus : voir le [changelog](CHANGELOG.md).

**v4.0 : six langues.** En plus de l'italien et de l'anglais, le programme est maintenant en portugais brésilien, espagnol, français et allemand : la langue se choisit au premier démarrage ou dans *Options → Langue*. Une traduction sonne faux ? Ouvrez un ticket.

**v4.0 : des sources de recherche pour chaque langue.** *Grand Comics Database* cherche maintenant d'abord les éditions du pays de votre langue (Italie, États-Unis, Brésil, Espagne, France, Allemagne), avec leurs couvertures. Nouvelles sources : *MangaDex* (titre et résumé des mangas dans votre langue, quand ils existent) et *Manga Passion* (mangas publiés en Allemagne, tome par tome). Aucune clé n'est nécessaire ; pour *Grand Comics Database*, un compte gratuit (*Options → Recherche en ligne*) fait passer la limite de 30 requêtes par heure à 2000 par jour. Sans compte, cela fait une dizaine de numéros par heure : le programme indique dans combien de minutes réessayer, et les séries déjà recherchées restent enregistrées pendant un jour.

**v3.18–3.19 : la bibliothèque d'un coup d'œil, un ComicsBox plus malin.** Dans la grille de la Bibliothèque, chaque couverture affiche son nombre de pages, et un ✓ vert signale les BD qui ont déjà leurs infos (ComicInfo.xml) : celles qui restent à faire se repèrent tout de suite. Les pages lues sur ComicsBox sont conservées sur le disque (les fiches des numéros et les pages complètes des séries n'expirent pas), les requêtes sont espacées et le programme dit quand il s'est arrêté en cours de route ; dans la fenêtre de recherche, vous pouvez lui demander d'*insister jusqu'à la fin de la série* et de *télécharger les fiches de tous les numéros* : une série de 300 numéros s'applique alors d'une traite. Pour les séries anthologiques (par ex. 100% Panini), il propose le *StoryArc* (« The Witcher »), pour retrouver les numéros d'une même saga. Les doublons mis à la corbeille sont notés dans le journal et comptés dans un message.

**v3.17 : niveaux de gris, bibliothèques, rapports.** *ACTIONS → Convertir en niveaux de gris* passe toutes les pages en noir et blanc (pour les liseuses e-ink), et dans les *Options* les pages en noir et blanc enregistrées en couleur peuvent l'être en niveaux de gris, plus légères. *Ranger dans des dossiers* (clic droit dans la Bibliothèque) peut maintenant déplacer les BD dans une autre bibliothèque, avec son modèle de dossiers. Le résumé de fin de travail propose *Enregistrer le rapport…* (un JSON avec chaque BD et son SHA-256). En ligne de commande : `--output-dir` laisse les originaux intacts, `--manifest` écrit le même rapport, et les archives abîmées qui ont perdu des pages se terminent avec le code de sortie 3.

**v3.16 : Suwayomi.** Cochez *Suwayomi* sur une bibliothèque dans *Options → Bibliothèques* : les chapitres nommés seulement `Chapter 12` prennent la série du dossier au-dessus et, à l'importation, le programme pose la question quand les noms ressemblent à des chapitres de Suwayomi. Des centaines de BD ne bloquent plus la fenêtre à la fin du travail.

**v3.15 : EPUB et ligne de commande.** *Exporter en EPUB* crée, pour chaque CBZ, un EPUB prêt pour les liseuses (Kobo, Kindle, Komga), avec la série, les auteurs et le sens de lecture des mangas, et *Lire sur* propose maintenant les Kobo et les Kindle. Sur un serveur, `ComicOptimizer --convert DOSSIER --webp` convertit sans la fenêtre (voir *Prise en main*). Sous Debian, les RAR se lisent avec `unar`.

**v3.14 : en anglais.** Tout le programme est aussi en anglais : la langue se choisit au premier démarrage (ensuite dans *Options → Langue*). Au démarrage, il vérifie aussi que 7-Zip, unrar et les bibliothèques nécessaires sont présents, et propose de les installer (sous Linux avec le gestionnaire de paquets, sinon il explique où les télécharger).

Versions précédentes : [CHANGELOG.md](CHANGELOG.md) (en anglais et en italien).

### ✨ Fonctions principales

***📚 Bibliothèque***

* **Votre collection dans le programme :** une ou plusieurs bibliothèques (par ex. BD franco-belges, mangas, comics américains), chacune avec son nom, son dossier et son modèle de dossiers. Arborescence des dossiers et miniatures (aussi de tous les sous-dossiers ensemble) avec le nombre de pages et un ✓ vert sur les BD qui ont leurs infos, avec pages, Infos et renommage, Actions, Fusionner et Corbeille depuis les boutons ou le clic droit.
* **Vérification de la bibliothèque :** doublons (au sein de chaque bibliothèque, même dans des dossiers différents), fichiers abîmés et BD qui ne sont pas en WebP. La première fois, tout est lu ; ensuite, seulement les fichiers nouveaux ou modifiés. Un filtre montre les problèmes de toute la bibliothèque. Le filtre *Doublons possibles* trouve aussi la même BD enregistrée dans des fichiers différents (par ex. JPG et WebP) en comparant l'aspect de quelques pages : il ne fait que les montrer. *Pas des doublons / garder toutes les copies* (clic droit) ne signale plus les copies que vous voulez garder.
* **Dossiers en ordre :** les BD se déplacent en les faisant glisser sur l'arborescence, ou dans des dossiers construits à partir de leurs infos (`<Publisher>/<Series>`), automatiquement aussi après le traitement. Rien n'est jamais écrasé, et les déplacements s'annulent depuis l'Historique.

***🛠️ Standardisation universelle***

* **Conversion totale :** importez des fichiers .pdf, .cbr, .rar, .zip, .cb7, .7z, .cbt et .epub (de BD) et transformez-les au standard .cbz. Les fichiers protégés par mot de passe ou par DRM, et les EPUB de texte seul, sont signalés dans un message au lieu de disparaître.
* **Optimisation WebP :** réduisez fortement le poids de votre collection sans sacrifier la qualité visuelle. Dans les Options, choisissez la qualité et l'appareil sur lequel vous lisez : les pages plus grandes que son écran sont réduites. Les pages en JPEG 2000 (`.jp2`) et JPEG XL (`.jxl`), que presque aucun lecteur n'ouvre, sont converties aussi.
* **Nettoyage des archives :** les fichiers inutiles comme .DS_Store, __MACOSX ou les fichiers temporaires sont supprimés automatiquement.

### 🧠 Intelligence et contrôle

* **Analyse des doublons :** les fichiers de même nom (par ex. .cbr et .cbz) et les archives au contenu identique (même nombre de pages et mêmes dimensions d'images) sont reconnus comme doublons, même avec des noms différents. L'analyse démarre toute seule quand vous ajoutez des fichiers.
* **Éditeur avancé :** un éditeur visuel intégré pour réordonner les pages, supprimer les mauvais scans ou ajouter de nouvelles images à une archive existante. Double-cliquez sur une page pour la voir en grand.
* **Dossiers d'images :** un dossier qui ne contient que des images (y compris dans des sous-dossiers) devient une seule BD, avec les pages dans l'ordre naturel.
* **Fusion de BD :** plusieurs BD sélectionnées deviennent un seul CBZ, avec le nom et la destination de votre choix.
* **Infos et renommage :** métadonnées et nom d'une ou plusieurs BD dans une seule fenêtre, avec recherche en ligne, aperçu et sans rien écraser.
* **Intégration au système :** les doublons et les originaux remplacés vont dans la corbeille du système (send2trash, avec gio trash en secours sous Linux).
* **Six langues :** italien, anglais, portugais brésilien, espagnol, français et allemand ; la langue se choisit au premier démarrage et se change dans les Options.

### 🔎 Recherche en ligne : ce que donne chaque source

<details>
<summary>Ouvrir les tableaux</summary>

| Champ | ComicVine | ComicsBox | Metron | GCD | MyAnimeList | AniList | MangaDex | Manga Passion |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Series | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Year | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ ¹ |
| Number, Title | ✓ | ✓ | ✓ | ✓ | – | – | – | ✓ ¹ |
| Volume | année de début | année de début | 1, 2, 3… | – | – | – | – | – |
| Count | – | si terminée | si terminée | si terminée | si connu | si connu | si connu | si terminée |
| Publisher | ✓ | ✓ | ✓ | ✓ | – | – | – | ✓ |
| Writer, Penciller | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Characters | ✓ | – | ✓ | ✓ | – | ✓ | – | – |
| Teams | ✓ | – | ✓ | – | – | – | – | – |
| StoryArc | – | du titre | ✓ | – | – | – | – | – |
| Format | – ² | ✓ en anglais | – ² | – ² | – ² | – ² | – ² | – ² |
| Summary | ✓ | ✓ + lien | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ ¹ |
| LanguageISO | – | – | – | – | – | – | – | allemand |
| Couvertures alternatives | ✓ | – | ✓ | – | – | – | – | – |

¹ Number, Title, Year et Summary seulement en choisissant un volume, pas la série.<br>
² Si le titre est seulement « HC », « TPB » ou similaire, il devient *Format*.

| Source | Accès | Étapes |
| --- | --- | --- |
| ComicVine | clé gratuite | recherche, fiche du numéro, puis la série (éditeur et année de début) |
| ComicsBox | libre | lit les pages du site : recherche, numéro, puis la série (Volume, Count, Format) |
| Metron | compte gratuit | recherche, fiche du numéro, puis la série (Count) |
| Grand Comics Database | libre (30 requêtes par heure), ou compte gratuit | recherche de la série, liste de ses numéros (Count, sans les réimpressions), fiche et couverture |
| MyAnimeList | Client ID gratuit | une seule requête |
| AniList, MangaDex | libre | une seule requête |
| Manga Passion | libre | recherche de l'édition, liste des volumes, résumé du volume |

* **Count** n'est rempli que si la source dit combien de numéros la série compte au final. ComicVine ne dit pas si une série est terminée : pas de Count depuis cette source.
* **Volume :** ComicVine donne l'année de l'édition originale, ComicsBox celle de l'édition italienne, Metron un numéro progressif. Si vous l'utilisez dans les noms des dossiers, mieux vaut garder toujours la même source pour une série.
* **ComicsBox :** au moins 4 secondes entre deux requêtes. Les pages restent sur votre disque, et la recherche y regarde d'abord.
* **MyAnimeList, AniList et MangaDex** connaissent la série, pas chaque volume : le numéro reste celui de votre fichier.
* **Langue :** Grand Comics Database cherche d'abord les éditions du pays de votre langue ; MangaDex donne le titre et le résumé dans votre langue, quand ils existent.
* **ISBN :** si vous tapez un ISBN, c'est SBN (le catalogue des bibliothèques italiennes) qui est utilisé, quelle que soit la source choisie. Il donne Series, Number, Title, Year, Publisher, auteurs, langue et GTIN, sans couverture ni résumé. Ce qui manque est pris dans les pages de ComicsBox déjà sur le disque, si la BD y est.

</details>

### 📥 Téléchargement

Téléchargez-le depuis la page [Releases](https://github.com/Shuren81/ComicOptimizer/releases).

#### 🪟 Windows

Téléchargez le fichier **ComicOptimizer-…-windows.zip**, extrayez TOUT le dossier et lancez `ComicOptimizer.exe`. 7-Zip est déjà inclus, il n'y a rien d'autre à installer.

*Mettre à jour* télécharge la nouvelle version, la vérifie, remplace le dossier du programme et le redémarre (à partir de la 4.4 ; depuis une version plus ancienne, téléchargez le zip à la main une dernière fois). Vos fichiers dans le dossier restent, et en cas de problème la version précédente revient. Si le dossier n'est pas accessible en écriture (p. ex. *Programmes*), la page de téléchargement s'ouvre.

Au premier démarrage, Windows peut afficher « Windows a protégé votre ordinateur », car l'exécutable n'est pas signé : cliquez sur **Informations complémentaires → Exécuter quand même**.

Sous Windows, le journal se trouve dans `%LOCALAPPDATA%\ComicOptimizer\comicoptimizer.log`.

La version Windows est compilée automatiquement par GitHub Actions (`.github/workflows/build.yml`) à chaque nouvelle Release.

#### 🐧 Linux (AppImage)

Téléchargez l'AppImage depuis la page [Releases](https://github.com/Shuren81/ComicOptimizer/releases) (ou compilez-la chez vous avec `bash tools/build_appimage.sh`, voir plus bas). Elle se met à jour toute seule avec le bouton *Mettre à jour*. Pour la lancer :

```bash
./ComicOptimizer-*.AppImage
```

Pour lire les RAR, il faut `p7zip-full` et `unrar` : au démarrage, le programme propose de les installer. Sous Debian, où `unrar` est dans non-free, il installe `unar` à la place (libre, lit aussi les RAR5).

Le journal de l'AppImage se trouve dans `~/.local/state/ComicOptimizer/comicoptimizer.log`.

#### 🍎 macOS

Téléchargez le `.dmg` de la [version 4.7.2](https://github.com/Shuren81/ComicOptimizer/releases/tag/v4.7.2), la dernière pour Mac : `arm64` pour Apple Silicon (M1 et suivants), `x86_64` pour Intel. Ouvrez-le et faites glisser l'application dans *Applications*.

L'application n'est pas signée ; la première fois, macOS la bloque donc : ouvrez **Réglages Système → Confidentialité et sécurité** et cliquez sur **Ouvrir quand même** (jusqu'à macOS 14, **clic droit → Ouvrir** suffit).

**Toutes les versions ne sortent pas sur Mac.** Une nouvelle version n'est publiée qu'avec de nouvelles fonctions ou des corrections importantes, pas pour les corrections qui ne concernent que Windows ou Linux. Si la dernière version n'a pas de `.dmg`, utilisez celle indiquée ici.
Sur Mac, *Mettre à jour* cherche la dernière version qui a le `.dmg` pour votre processeur et ouvre sa page.

Sur Mac, le journal se trouve dans `~/Library/Logs/ComicOptimizer`.

### 📦 Installation et prérequis (Linux / depuis les sources)

Pour démarrer le programme, il suffit de PyQt6 et de Pillow, depuis le dossier du projet :

```bash
pip install -r requirements.txt
```

(ou simplement `pip install PyQt6 Pillow`). À chaque démarrage, le programme vérifie le reste : s'il manque 7-Zip ou unrar (pour lire les archives et les RAR) ou les bibliothèques Python `pymupdf`, `send2trash`, `beautifulsoup4` et `pillow-jxl-plugin`, il propose de les installer (sous Linux avec apt, dnf ou pacman, en demandant votre mot de passe), sinon il explique comment faire. C'est aussi possible depuis *Options → Programmes externes*. À la main, sous Ubuntu/Mint :

```bash
sudo apt install p7zip-full unrar      # Debian : unar à la place de unrar
```

### 🛠️ Prise en main

* **Démarrage :** lancez `python3 main.py` depuis le dossier du projet. La première fois, il demande la langue.
* **Bibliothèque :** la fenêtre s'ouvre sur votre bibliothèque (les bibliothèques s'ajoutent dans les *Options*, le menu du haut passe de l'une à l'autre). À gauche l'arborescence des dossiers, à droite les miniatures ; *⌂ Toute la bibliothèque* revient au dossier principal. Sélection classique : un clic choisit seulement cette BD, Ctrl+clic ajoute ou retire, Maj+clic sélectionne un intervalle, un glisser dans le vide trace un rectangle ; double-clic pour les pages ; *📂 Ouvrir le dossier* (ou le clic droit) l'ouvre dans le gestionnaire de fichiers. *ACTIONS* (Réparer/Convertir en CBZ, Convertir en WebP, Tout ranger dans la bibliothèque, Mettre les doublons à la corbeille) agit sur les BD sélectionnées, ou sur toutes celles affichées. Faites glisser les BD sur un dossier de l'arborescence pour les déplacer. Dans les *Options*, *Vérifier maintenant* refait la vérification rapide (fichiers intacts, doublons, WebP, ComicInfo) et *Vérification complète* lit aussi chaque page ; le menu des filtres montre les problèmes (les doublons à côté du fichier conservé). Le champ *Rechercher par nom* filtre ce que vous voyez ; depuis le dossier principal, il cherche dans toute la bibliothèque.
* **Options :** dossier et modèle de dossiers de la bibliothèque, déplacement automatique, qualité WebP, « Lire sur » (réduction des pages pour votre appareil), recompression des pages WebP, originaux supprimés ou mis à la corbeille, processus, modèle de renommage, vérification au démarrage, taille des miniatures et langue.
* **Importation :** déposez vos fichiers ou dossiers n'importe où dans la fenêtre : *Infos et renommage* s'ouvre avec toutes les BD de la liste de travail (y compris celles déposées avant, une à la fois). Écrivez les infos, renommez, puis *Enregistrer les infos, convertir et déplacer ▸* les convertit (en CBZ ou en WebP), les déplace dans la bibliothèque et les retire de la liste ; *Suivant*, au contraire, montre la liste de travail sans convertir (réimporter des fichiers déjà dans la liste rouvre quand même Infos et renommage). En revenant à la Bibliothèque, la liste est conservée : le bouton *ATELIER (N)* vous y ramène. Le X de la liste de travail revient à la Bibliothèque ; dans la Bibliothèque, il ferme tout le programme, après avoir posé la question pour les modifications non enregistrées et les travaux en cours (*← BIBLIOTHÈQUE* revient à la bibliothèque, qui réapparaît d'elle-même quand la liste est vide). Les fichiers dont l'extension n'est pas prise en charge ne sont pas importés. Un dossier qui ne contient que des images devient une BD : les pages suivent l'ordre naturel, d'abord les images du dossier, puis celles des sous-dossiers (s'il y a les deux, le programme demande si les images isolées vont avant ou après). Dans les dossiers mixtes (images plus archives ou PDF), seuls les archives et les PDF sont importés.
* **Analyse :** elle se fait automatiquement. Chaque BD affiche son état : à traiter, ok, réparée, convertie, doublon ou abîmée.
* **Sélection :** cliquez sur les cartes pour les sélectionner, ou faites glisser la souris sur la grille pour en sélectionner beaucoup avec un rectangle (avec Ctrl, le rectangle les retire ; près du bord, la grille défile toute seule). Maj+clic sélectionne un intervalle, « Tout sélectionner » ou `Ctrl+A` les sélectionne toutes ; avec une sélection, le bouton devient « Tout désélectionner » (ou `Échap`). Avec une sélection apparaissent « Renommer », « Déplacer dans la bibliothèque » et « Corbeille », et avec au moins deux BD aussi « Fusionner » ; « ACTIONS » (Réparer/Convertir en CBZ, Convertir en WebP, Tout ranger dans la bibliothèque, Mettre les doublons à la corbeille) agit sur la sélection, ou sur toutes les BD concernées de la liste. Le clic droit sur une carte montre les mêmes actions.
* **Seulement convertir ou fusionner :** dans la Bibliothèque, *ATELIER ▸* ouvre la liste de travail, même vide : les BD déposées là ne passent pas par *Infos et renommage* et sont prêtes à être converties ou fusionnées (comme dans l'ancien ComicOptimizer).
* **Fusion :** « Fusionner » part de l'ordre naturel des noms ; faites glisser les BD dans la liste pour le changer (la première donne la couverture) ; une coche choisit celle dont on garde les infos, et en passant la souris sur une BD vous les voyez. Choisissez le nom et la destination, puis « Fusionner » ou « Fusionner et convertir » (WebP). Les originaux ne vont à la corbeille qu'après la vérification du nouveau CBZ.
* **Optimisation :** choisissez de réparer les fichiers (numéros de page uniformes et conversion en .CBZ) ou de convertir les pages en WebP pour gagner de la place (ou en JPG, si votre liseuse n'ouvre pas le WebP).
* **Ordre des pages :** pour chaque fichier, vous pouvez changer l'ordre des pages, en ajouter et/ou en retirer. Les numéros de page sont adaptés. Double-cliquez sur une page pour la voir en grand (flèches ← → ou boutons ◀ ▶ pour parcourir, Échap pour fermer). Les nouvelles pages sont ajoutées à la fin : **pensez à les déplacer à la main à l'endroit voulu**.
* **Infos et renommage :** double-clic sur le nom dans la carte, touche `F2` ou bouton « INFOS ET RENOMMAGE ». Modifiez les champs (avec plusieurs fichiers sélectionnés, un champ vide n'est pas touché) ou cherchez en ligne. Le modèle construit le nom à partir des champs : les boutons ajoutent et retirent les balises. « Enregistrer les infos » écrit le ComicInfo.xml ; un CBR, un PDF ou un dossier devient un CBZ. Les renommages s'annulent depuis l'historique.
* **Chercher plusieurs BD à la suite :** avec *Appliquer automatiquement…* activé, si un seul résultat a la série et le numéro du fichier, ses infos sont appliquées et la suivante démarre ; l'arrêt n'a lieu que sur les cas douteux.
* **YACReader n'affiche pas les infos ?** YACReader ne lit le ComicInfo.xml que lorsqu'une BD entre dans sa bibliothèque, et seulement si l'importation des infos depuis ComicInfo.xml est activée dans ses réglages. Activez-la et faites-lui relire les infos (ou retirez puis rajoutez la BD).
* **Exporter en EPUB :** dans *ACTIONS* ou avec le clic droit, un EPUB de chaque CBZ dans le dossier de votre choix, pour les liseuses (Kobo, Kindle avec Send to Kindle, Komga qui les envoie à la Kobo). Les pages WebP deviennent des JPEG ; *Options → EPUB pour les liseuses* propose un dossier fixe, la taille des pages, les niveaux de gris et un sous-dossier par série. Pour les BD sans infos, il demande s'il faut d'abord les écrire. Le CBZ reste tel quel.
* **Ligne de commande (Linux) :** sans la fenêtre, pour les serveurs et cron :
  ```bash
  ./ComicOptimizer-x86_64.AppImage --convert /bd/nouvelles --webp --side 1448 --quality 85
  ```
  `--jpg` à la place de `--webp` convertit en JPG. Sans l'un ni l'autre, les BD sont seulement réparées en CBZ. Les originaux vont à la corbeille après la vérification de la nouvelle BD ; là où il n'y a pas de corbeille (souvent sur les serveurs), ils restent en `.bak`, sauf si vous ajoutez `--delete-originals`. Avec `--output-dir DOSSIER`, les nouveaux fichiers vont là (avec les mêmes sous-dossiers) et les originaux ne sont pas touchés ; `--manifest FICHIER.json` écrit un rapport de chaque BD (résultat, pages, taille, SHA-256) ; `--grayscale` enregistre en niveaux de gris les pages en noir et blanc. `--help` donne la liste complète. Code de sortie : 0 tout va bien, 1 quelques erreurs, 2 rien à faire, 3 des archives abîmées ont perdu des pages (originaux conservés).
* **Journal :** le bouton « Log » (ou la touche `L`) ouvre la fenêtre du journal, avec un filtre par niveau, une recherche et un bouton « Enregistrer ». Le journal est toujours en italien.

### 🧩 Structure du projet

```
main.py                   point d'entrée
comicoptimizer/
  config.py               version, constantes, chemins (APP_VERSION se change ici)
  logsetup.py             journal dans un fichier, console et fenêtre du journal
  utils.py                corbeille, 7z/unrar, noms, dossiers temporaires, mise en forme, dépendances
  doppioni.py             doublons possibles (JPG et WebP), copies à garder
  pdf.py                  prise en charge des PDF (PyMuPDF)
  archives.py             lecture, vérification et extraction des archives
  images.py               préparation et conversion des pages (WebP...)
  cbz.py                  création et vérification des CBZ, ComicInfo.xml
  epub_export.py          CBZ → EPUB pour les liseuses (Exporter en EPUB)
  cli.py                  ligne de commande (--convert), sans la fenêtre
  workers.py              threads de travail (importation, analyse, traitement...)
  style.py                feuille de style (QSS)
  dialogs.py              fenêtre du journal, arrêt, fusion, historique, bienvenue, choix de la langue, widgets génériques
  metadata_dialog.py      fenêtre Infos et renommage, recherche en ligne
  comicinfo.py            lecture et écriture du ComicInfo.xml, noms à partir des modèles
  ricerca.py              sources de recherche : ComicVine, MyAnimeList, AniList, ComicsBox, Metron, GCD, MangaDex, Manga Passion, SBN (ISBN)
  card.py                 carte d'une BD dans la grille
  editor.py               éditeur avancé des pages
  library.py              Bibliothèque : arborescence, miniatures, vérification, déplacements dans les dossiers
  opzioni.py              fenêtre Options (bibliothèques, conversion WebP, Infos et renommage, langue)
  aggiorna.py             vérification de la version sur GitHub et mise à jour de l'AppImage
  lingua.py               langue de l'interface : tr(), la liste des langues
  en.py, pt_br.py, es.py, fr.py, de.py   les traductions, un fichier par langue
  main_window.py          fenêtre principale
  app.py                  démarrage de l'application Qt, choix de la langue au premier démarrage
tests/                    tests automatiques, un par domaine (venv/bin/python tests/test_library.py, test_lingua.py, ...)
tools/make_banner.py      génère la bannière (comicoptimizer_banner.png)
tools/make_drop_art.py    génère le dessin de la liste vide (comicoptimizer_drop.png)
tools/make_inverno.py     génère les dessins du thème d'hiver
tools/build_appimage.sh   compile l'AppImage en local
tools/build_windows.ps1   compile l'exe Windows en local
tools/build_macos.sh      compile l'application macOS (DMG) sur un Mac
.github/workflows/        compilation automatique pour Windows, à la publication d'une Release
```

Le code et ses commentaires sont en italien : dans le code, les textes italiens sont les clés, et chaque fichier de langue (`en.py`, `pt_br.py`, `es.py`, `fr.py`, `de.py`) les associe à sa langue. Pour une nouvelle langue : son fichier, plus une entrée dans `LINGUE` et une dans `TESTI` (`lingua.py`).

**Compiler en local** (sans GitHub) :

* **AppImage (Linux) :** depuis le dossier du projet, avec le `venv` prêt : `bash tools/build_appimage.sh`. La première fois, il télécharge `appimagetool`. Le résultat est `ComicOptimizer-v<version>-x86_64.AppImage`. Une AppImage compilée sur un système récent ne démarre que sur des systèmes identiques ou plus récents.
* **Windows :** il faut un PC Windows avec Python 3.12 (de python.org, avec "Add python.exe to PATH") et 7-Zip (de 7-zip.org). Dans PowerShell, depuis le dossier du projet : `powershell -ExecutionPolicy Bypass -File tools\build_windows.ps1`. Le résultat est `ComicOptimizer-v<version>-windows.zip` (l'exe est aussi dans `dist\ComicOptimizer`).
* **macOS :** il faut un Mac avec Python 3.12 (installateur de python.org) et 7-Zip pour macOS : téléchargez l'archive "macOS" sur [7-zip.org](https://www.7-zip.org/download.html) et extrayez-la dans `tools/7zip-mac/` (elle doit contenir `7zz` et `License.txt` ; 7-Zip lit aussi les RAR, `unrar` n'est pas nécessaire). Dans le Terminal, depuis le dossier du projet : `bash tools/build_macos.sh`. Le résultat est `ComicOptimizer-v<version>-macos-<arm64|x86_64>.dmg` : l'application fonctionne sur les Mac qui ont le même processeur (Apple Silicon ou Intel) que celui qui l'a compilée. Elle n'est pas signée : sur un autre Mac, macOS la bloque la première fois : ouvrez **Réglages Système → Confidentialité et sécurité** et cliquez sur **Ouvrir quand même** (jusqu'à macOS 14, **clic droit → Ouvrir** suffit). Le journal se trouve dans `~/Library/Logs/ComicOptimizer`.

Le script pour Windows utilise les mêmes options que la compilation automatique sur GitHub (`.github/workflows/build.yml`).

### 🛡️ Confidentialité et sécurité

**100 % local :** aucune donnée ni image n'est envoyée à des serveurs externes. Tout se passe sur votre PC. Première exception, seulement si vous l'utilisez : la *Recherche en ligne* (fenêtre Infos et renommage) envoie à la source choisie (ComicVine, MyAnimeList, AniList, ComicsBox, Metron, Grand Comics Database, MangaDex ou Manga Passion) **le texte que vous voyez et confirmez**, avec votre clé API ou votre compte si la source le demande, et télécharge ses fiches et ses couvertures (les pages de ComicsBox restent dans un cache local, `comicsbox.sqlite`, à côté du journal : les fiches des numéros et les pages complètes des séries pour toujours, les recherches et la page la plus récente d'une série pendant un jour ; les séries de Grand Comics Database y restent aussi un jour). Jamais les fichiers ni leur chemin. Une deuxième exception, là encore seulement si vous le voulez : après une erreur, le programme peut proposer d'envoyer le journal au développeur (à son bot Telegram ; il contient les noms des BD et des dossiers, jamais les BD, et votre dossier personnel devient `~`). Il n'est envoyé que si vous cliquez sur *Envoyer*, et *Afficher ce qui sera envoyé* vous permet d'abord de tout voir. Cela se désactive dans *Options → Journal*. Troisième exception : *Mettre à jour*, quand vous cliquez dessus, demande à GitHub quelle est la dernière version, et ce qui manque au programme n'est téléchargé que si vous acceptez de l'installer. En dehors de ces cas, le programme n'utilise pas Internet. Si vous cherchez par ISBN, seul l'ISBN est envoyé, à SBN (`opac.sbn.it`), le catalogue des bibliothèques italiennes.

**Résilience :** si vous interrompez un travail, vos fichiers originaux restent intacts : ils ne vont à la corbeille qu'une fois la nouvelle archive créée et vérifiée. Si la corbeille n'est pas disponible (par exemple sur un disque réseau), l'original reste à sa place : rien n'est supprimé définitivement, sauf si vous le choisissez dans les Options (et même alors, seulement après la vérification du nouveau CBZ). Les dossiers temporaires sont toujours nettoyés.

### ✍️ Note de l'auteur

« ComicOptimizer est né pour mettre de l'ordre dans le chaos numérique.

Un merci tout particulier à ma femme, l'écrivaine [Keyla Damaer](https://keyladamaer.com/), pour son soutien constant. »

### 🤖 Remerciements à l'IA

Ce projet a été écrit avec l'aide de l'intelligence artificielle, et il n'y a rien à cacher :

* **Gemini** a accompagné les premières versions, en répondant à des questions existentielles sur le code à trois heures du matin.
* **Claude** (Anthropic) a écrit, réécrit et testé une bonne partie du code depuis la 2.6 : corrections, conversion WebP sur plusieurs cœurs, PDF plus rapides, nouvelle interface, versions Windows et Linux, découpage en modules et traductions. Il a aussi supprimé une fonction entière sans se plaindre, quand nous avons changé d'avis.

Les idées, les décisions et les essais sont de Michele : l'IA écrit le code et fait de temps en temps une suggestion.

### ☕ Soutenir le projet

ComicOptimizer est gratuit. S'il vous est utile, vous pouvez le soutenir avec [GitHub Sponsors](https://github.com/sponsors/Shuren81), [PayPal](https://www.paypal.com/paypalme/michelebancheri) ou [Ko-fi](https://ko-fi.com/shuren81).

### 📜 Licence

[GNU GPL version 3](LICENSE) : vous pouvez utiliser, étudier, modifier et redistribuer ComicOptimizer, sous la même licence. Il est fourni tel quel, sans garantie.

***Fait avec ❤️ pour les collectionneurs de BD.***
