#!/usr/bin/env python3
"""Baut das Kodi-Repository (Branch gh-pages).
repo.py <skin-zip> <zielordner> [basis-adresse]"""
import sys, os, io, hashlib, zipfile, shutil, re
ZIP, OUT = sys.argv[1:3]
BASE = (sys.argv[3] if len(sys.argv) > 3 else 'https://raw.githubusercontent.com/Brgic/Lumen_Kodi/gh-pages').rstrip('/')
# BASE muss eine andere Adresse sein als die Quelle, die man in Kodi einträgt (GitHub Pages):
# Kodi merkt sich deren Dateiliste und fände addons.xml dort sonst nicht.
HERE = os.path.dirname(os.path.abspath(__file__))
RID, RVER = 'repository.lumen', '1.0.0'   # RVER erhöhen, wenn sich BASE oder dieser Text ändert
repo_xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<addon id="{RID}" name="Lumen Repository" version="{RVER}" provider-name="Brgic">
	<extension point="xbmc.addon.repository" name="Lumen Repository">
		<dir>
			<info compressed="false">{BASE}/addons.xml</info>
			<checksum verify="sha256">{BASE}/addons.xml.sha256</checksum>
			<datadir zip="true">{BASE}</datadir>
			<hashes>sha256</hashes>
		</dir>
	</extension>
	<extension point="xbmc.addon.metadata">
		<platform>all</platform>
		<license>GPL-2.0-only</license>
		<source>https://github.com/Brgic/Lumen_Kodi</source>
		<assets>
			<icon>icon.png</icon>
		</assets>
		<summary lang="en_GB">Lumen skin with automatic updates</summary>
		<summary lang="de_DE">Lumen-Skin mit automatischen Updates</summary>
		<summary lang="hr_HR">Lumen presvlaka s automatskim ažuriranjem</summary>
	</extension>
</addon>
'''
def put(path, data):
    p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    open(p, 'wb').write(data); return hashlib.sha256(data).hexdigest()
icon = open(f'{HERE}/../skin.lumen/resources/icon.png', 'rb').read()
skin = open(ZIP, 'rb').read()
z = zipfile.ZipFile(io.BytesIO(skin)); skin_xml = z.read('skin.lumen/addon.xml').decode()
ver = re.search(r'<addon id="skin\.lumen" version="([^"]+)"', skin_xml)[1]
b = io.BytesIO()
with zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED) as o:
    for n, d in ((f'{RID}/addon.xml', repo_xml.encode()), (f'{RID}/icon.png', icon)):
        i = zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16; o.writestr(i, d)
rz = b.getvalue()
for path, data in ((f'skin.lumen/skin.lumen-{ver}.zip', skin), (f'{RID}/{RID}-{RVER}.zip', rz)):
    h = put(path, data); put(path + '.sha256', h.encode())
put(f'{RID}/icon.png', icon)
for f in ('icon.png', 'fanart.jpg'): put(f'skin.lumen/resources/{f}', z.read(f'skin.lumen/resources/{f}'))
strip = lambda s: re.sub(r'<\?xml[^>]*\?>\s*', '', s)
h = put('addons.xml', ('<?xml version="1.0" encoding="UTF-8"?>\n<addons>\n' + strip(skin_xml) + strip(repo_xml) + '</addons>\n').encode())
put('addons.xml.sha256', h.encode())
name = f'{RID}-{RVER}.zip'
put(name, rz)      # diese Datei sieht man in Kodi unter „Aus ZIP-Datei installieren“
put('index.html', f'<!DOCTYPE html>\n<html><head><meta charset="utf-8"><title>Lumen</title></head><body>\n<h1>Lumen für Kodi</h1>\n<a href="{name}">{name}</a>\n</body></html>\n'.encode())
put('.nojekyll', b'')
print(ver)
