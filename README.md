# Lumen für Kodi

Ruhiger, dunkler Kodi-Skin im Stil von Lumen TV: Textkacheln, weisser Fokusrand, warmes Licht. Für **Kodi 21 (Omega)**.

![Vorschau](docs/vorschau.jpg)

## Installieren (mit automatischen Updates)
1. Kodi → Einstellungen → System → Addons → „Unbekannte Quellen“ einschalten.
2. Einstellungen → Dateimanager → „Quelle hinzufügen“ → `https://brgic.github.io/Lumen_Kodi/` eintragen, Name `Lumen`.
3. Einstellungen → Addons → „Aus ZIP-Datei installieren“ → `Lumen` → `repository.lumen-1.0.0.zip`.
4. „Aus Repository installieren“ → `Lumen Repository` → Oberfläche → Skin → `Lumen` → Installieren.

**Skin schon per ZIP installiert?** Vor Schritt 4 unter Einstellungen → Benutzeroberfläche → Skin auf **Estuary** wechseln. Kodi stürzt sonst ab, weil es den aktiven Skin ersetzen will.

Nur die ZIP, ohne Updates: [skin.lumen.zip](https://github.com/Brgic/Lumen_Kodi/releases/latest/download/skin.lumen.zip)

## Bedienung
- **Kachelleiste:** links/rechts wählt den Bereich, OK öffnet ihn.
- **Pfeil hoch:** Suche, Einstellungen, Ausschalten, Bearbeiten; während der Wiedergabe auch „Läuft gerade“.
- **Pfeil runter:** Neues, Ungesehenes, Genres usw. Zurück führt wieder zu den Kacheln.
- **Hintergrund:** Skin konfigurieren → 8 Verläufe oder ein eigenes Bild (wird abgedunkelt).
- **Menü bearbeiten:** Pfeil hoch → „Bearbeiten“. Kacheln verschieben, umbenennen, entfernen oder neue hinzufügen (Favorit, Addon, Ordner, Android-App), höchstens 20. Favoriten und Ordner zeigen ihren Inhalt als Reihe darunter. Den Knopf kann man in den Skin-Einstellungen ausblenden.
- **Widgets bearbeiten:** im Editor eine Kachel wählen → „Widgets“. Bis zu 5 eigene Reihen pro Kachel, aus einem Ordner in einem Addon, der Bibliothek, einem Favoriten oder einem Ordner; je als Hochformat, Querformat oder quadratisch. Eigene Widgets ersetzen die Standard-Reihen der Kachel, „Zurück zu den Standard-Widgets“ holt sie wieder.
- **Widgets von TMDb:** Widget hinzufügen → „Filme und Serien von TMDb“: im Trend, beliebt, im Kino, demnächst, bestbewertet – ohne eigene Bibliothek. Braucht das Addon „TMDb Helper“, der Skin bietet die Installation an.
- **Neu laden:** Widgets aus Addons laden auf Wunsch alle 10, 30 oder 60 Minuten neu (Widget wählen → „Neu laden“). TMDb-Widgets starten mit 60 Minuten.
- **Ansicht „Spotlight“:** in Videos unter Optionen → Ansicht. Oben das Hintergrundbild mit Titel, Infos und Inhalt, unten eine Reihe mit Querformat-Bildern.
- **Up Next:** Skin-Einstellungen → Allgemein → „Up Next (nächste Folge)“ installiert das Addon. Kurz vor Schluss einer Folge erscheint unten rechts eine Karte mit der nächsten Folge.
- **Eintrag aus einem Addon:** neue Kachel → „Eintrag aus einem Addon“, dann durch die Ordner des Addons gehen und einen Ordner oder ein einzelnes Video als Kachel nehmen.
- **Akzentfarbe:** Skin konfigurieren → Artwork → 24 Farben, auf Wunsch auch für den Fokusrand.

## Aufbau
- `skin.lumen/` – der Skin selbst, Texturen als einzelne PNGs
- `tools/package.sh` – packt die ZIP; GitHub Actions macht das bei jedem Push auf `main` und legt ein Release an
- `tools/repo.py` – baut daraus das Kodi-Repository im Branch `gh-pages` (GitHub Pages)
- `tools/build.py`, `tools/textures.py`, `tools/scripts/lumen.py` – damit wurde `skin.lumen/` aus Estuary erzeugt, z. B. für eine neue Kodi-Version:
  `python3 tools/build.py <xbmc>/addons/skin.estuary skin.lumen tools/lumen_mark.png`
  **Achtung:** Das überschreibt `skin.lumen/` komplett, Änderungen von Hand gehen dabei verloren.

Neue Version: Nummer in `skin.lumen/addon.xml` erhöhen und pushen. Kodi prüft einmal am Tag und installiert sie selbst.

## Noch nicht geprüft
Getestet in Kodi 21.3 unter Linux. Android TV, Live-TV und Wetter mit echten Daten sind noch offen.

## Lizenz
Bearbeitete Fassung von [Estuary](https://github.com/xbmc/xbmc/tree/Omega/addons/skin.estuary) von phil65 und Ichabod Fletchman (Team Kodi). Code: GPL 2.0, Grafiken: CC BY-SA 4.0, siehe `LICENSE.txt`. Schrift: Roboto.
