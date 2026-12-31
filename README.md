<p align="center"><img src="tools/lumen_mark.png" width="96" alt="Lumen-Logo"></p>
<h1 align="center">Lumen für Kodi</h1>
<p align="center">Ruhiger, dunkler Skin im Stil von Lumen TV: eine Kachelleiste, klare Schrift, warmes Licht.<br>Für Kodi 21 (Omega), mit automatischen Updates.</p>

<p align="center">
  <a href="https://github.com/Brgic/Lumen_Kodi/releases/latest"><img alt="Neuste Version" src="https://img.shields.io/github/v/release/Brgic/Lumen_Kodi?label=Version&color=F2A93B"></a>
  <a href="https://github.com/Brgic/Lumen_Kodi/actions/workflows/build.yml"><img alt="Build" src="https://github.com/Brgic/Lumen_Kodi/actions/workflows/build.yml/badge.svg?branch=main"></a>
  <img alt="Kodi 21 Omega" src="https://img.shields.io/badge/Kodi-21%20Omega-F2A93B">
</p>

<p align="center">
  <a href="#installieren"><b>Installieren</b></a> · <a href="#bedienung">Bedienung</a> · <a href="https://github.com/Brgic/Lumen_Kodi/releases">Alle Versionen</a>
</p>

![Startseite mit Kachelleiste](docs/start.jpg)

*Lumen is a calm, dark Kodi 21 skin with one row of tiles, a menu and widget editor, and automatic updates. The interface is available in English.*

## Was es kann

- **Menü nach Wunsch:** Kacheln direkt am TV verschieben, umbenennen, entfernen oder neue anlegen. Möglich sind Favoriten, Addons, einzelne Einträge aus Addons, Ordner und Android-Apps, zusammen höchstens 20.
- **Eigene Widgets:** bis zu 5 Reihen pro Kachel, im Hochformat, Querformat oder quadratisch.
- **Filme und Serien von TMDb:** im Trend, beliebt, im Kino oder demnächst, auch ohne eigene Bibliothek.
- **Spotlight:** Ansicht mit grossem Hintergrundbild, Titel und Inhalt.
- **Up Next:** Karte mit der nächsten Folge kurz vor dem Ende, im Lumen-Look.
- **24 Akzentfarben,** auf Wunsch auch für den Fokusrand. Dazu 8 Hintergründe oder ein eigenes Bild, das abgedunkelt wird.

| Reihen unter der Kachel | Ansicht „Spotlight“ |
|---|---|
| ![Reihen mit Filmen](docs/reihen.jpg) | ![Ansicht Spotlight](docs/spotlight.jpg) |
| **Menü bearbeiten** | **Akzentfarbe wählen** |
| ![Menü-Editor](docs/menue.jpg) | ![Farbauswahl](docs/farben.jpg) |

Filme und Bilder in den Screenshots sind erfunden.

## Installieren

1. **Unbekannte Quellen erlauben:** Einstellungen → System → Addons → „Unbekannte Quellen“.
2. **Quelle eintragen:** Einstellungen → Dateimanager → „Quelle hinzufügen“. Name `Lumen`, Adresse:
   ```
   https://brgic.github.io/Lumen_Kodi/
   ```
3. **Repository installieren:** Einstellungen → Addons → „Aus ZIP-Datei installieren“ → `Lumen` → `repository.lumen-1.0.0.zip`.
4. **Skin installieren:** „Aus Repository installieren“ → `Lumen Repository` → Aussehen und Verhalten → Skins → `Lumen`.

Danach sucht Kodi etwa einmal am Tag nach neuen Versionen und installiert sie selbst, solange automatische Addon-Updates eingeschaltet sind.

> [!WARNING]
> **Lumen schon per ZIP installiert?** Vor Schritt 4 auf den Skin **Estuary** wechseln (Einstellungen → Benutzeroberfläche → Skin). Kodi stürzt sonst ab, weil es den gerade aktiven Skin ersetzen will.

Ohne automatische Updates geht es auch: [skin.lumen.zip](https://github.com/Brgic/Lumen_Kodi/releases/latest/download/skin.lumen.zip) laden und über „Aus ZIP-Datei installieren“ auswählen.

## Bedienung

| Auf der Startseite | |
|---|---|
| **Links / rechts** | Kachel wählen, OK öffnet sie |
| **Runter** | Reihen der Kachel: Neues, Ungesehenes, eigene Widgets |
| **Zurück** | wieder zu den Kacheln |
| **Hoch** | Suchen, Einstellungen, Power, Bearbeiten; während der Wiedergabe auch „Läuft gerade“ |

**Menü und Widgets:** hoch → „Bearbeiten“, dann eine Kachel wählen.

- Eigene Widgets kommen aus Addons, der Bibliothek, Favoriten, Ordnern oder von TMDb. Sie ersetzen die Standard-Reihen der Kachel. „Zurück zu den Standard-Widgets“ holt diese wieder.
- Widgets aus Addons laden auf Wunsch alle 10, 30 oder 60 Minuten neu.
- „Standardmenü wiederherstellen“ setzt alles zurück.

**In den Skin-Einstellungen:**

| Bereich | Einstellung |
|---|---|
| Allgemein | Up Next installieren und einrichten |
| Hauptmenüeinträge | Menü bearbeiten, Knopf „Bearbeiten“ ausblenden |
| Artwork | Akzentfarbe, Fokusrand, Hintergrund, eigenes Bild |

**Spotlight:** in Videos unter Optionen → Ansicht.

**Zusätzliche Addons:** Die TMDb-Widgets brauchen „TMDb Helper“, die Karte für die nächste Folge braucht „Up Next“. Der Skin bietet beide zur Installation an, ohne sie läuft alles andere normal.

## Für Entwickler

| Pfad | Inhalt |
|---|---|
| `skin.lumen/` | der Skin, Texturen als einzelne PNGs |
| `skin.lumen/scripts/lumen.py` | Editor für Menü und Widgets, Farbauswahl |
| `tools/package.sh` | packt die installierbare ZIP |
| `tools/repo.py` | baut das Kodi-Repository im Branch `gh-pages` |
| `tools/build.py` | hat den Skin ursprünglich aus Estuary erzeugt, Stand 1.1.0 |

**Neue Version:** Nummer in `skin.lumen/addon.xml` erhöhen und auf `main` pushen. GitHub Actions baut ZIP, Release und Repository.

> [!CAUTION]
> `tools/build.py` nicht über den aktuellen Skin laufen lassen. Es überschreibt `skin.lumen/` und kennt die Funktionen ab 1.2.0 nicht.

## Lizenz

Bearbeitete Fassung von [Estuary](https://github.com/xbmc/xbmc/tree/Omega/addons/skin.estuary) von phil65 und Ichabod Fletchman (Team Kodi). Code: GPL 2.0, Grafiken: CC BY-SA 4.0, siehe [LICENSE.txt](LICENSE.txt). Schrift: Roboto (SIL Open Font License).

Lumen ist ein privates Projekt und gehört nicht zu Kodi oder TMDb.
