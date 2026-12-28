# Lumen für Kodi

Ruhiger, dunkler Kodi-Skin im Stil von Lumen TV: Textkacheln, weisser Fokusrand, warmes Licht. Für **Kodi 21 (Omega)**.

![Vorschau](docs/vorschau.jpg)

## Installieren
1. Neueste ZIP laden: [skin.lumen.zip](https://github.com/Brgic/Lumen_Kodi/releases/latest/download/skin.lumen.zip) (nicht entpacken) und auf den TV kopieren.
2. Kodi → Einstellungen → System → Addons → „Unbekannte Quellen“ einschalten.
3. Einstellungen → Addons → „Aus ZIP-Datei installieren“ → Datei wählen.
4. „Skin behalten?“ mit Ja bestätigen.

## Bedienung
- **Kachelleiste:** links/rechts wählt den Bereich, OK öffnet ihn.
- **Pfeil hoch:** Suche, Einstellungen, Ausschalten; während der Wiedergabe auch „Läuft gerade“.
- **Pfeil runter:** Neues, Ungesehenes, Genres usw. Zurück führt wieder zu den Kacheln.
- **Hintergrund:** Skin konfigurieren → 8 Verläufe oder ein eigenes Bild (wird abgedunkelt).
- **Akzentfarbe:** Einstellungen → Benutzeroberfläche → Skin → Farben (Bernstein, weiss, eisblau, salbei).

## Aufbau
- `skin.lumen/` – der Skin selbst, Texturen als einzelne PNGs
- `tools/package.sh` – packt die ZIP; GitHub Actions macht das bei jedem Push auf `main` und legt ein Release an
- `tools/build.py`, `tools/textures.py` – damit wurde `skin.lumen/` aus Estuary erzeugt, z. B. für eine neue Kodi-Version:
  `python3 tools/build.py <xbmc>/addons/skin.estuary skin.lumen tools/lumen_mark.png`
  **Achtung:** Das überschreibt `skin.lumen/` komplett, Änderungen von Hand gehen dabei verloren.

Neue Version: Nummer in `skin.lumen/addon.xml` erhöhen und pushen.

## Noch nicht geprüft
Getestet in Kodi 21.3 unter Linux. Android TV, Live-TV und Wetter mit echten Daten sind noch offen.

## Lizenz
Bearbeitete Fassung von [Estuary](https://github.com/xbmc/xbmc/tree/Omega/addons/skin.estuary) von phil65 und Ichabod Fletchman (Team Kodi). Code: GPL 2.0, Grafiken: CC BY-SA 4.0, siehe `LICENSE.txt`. Schrift: Roboto.
