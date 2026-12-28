# -*- coding: utf-8 -*-
"""Lumen: Menü der Startseite bearbeiten und Akzentfarbe wählen.

RunScript(special://skin/scripts/lumen.py,edit)        Editor
RunScript(special://skin/scripts/lumen.py,hide,<id>)   Standardkachel entfernen
RunScript(special://skin/scripts/lumen.py,color)       Akzentfarbe
RunScript(special://skin/scripts/lumen.py,ring)        Fokusrand weiss/farbig

Die Kacheln stehen in den Skin-Einstellungen (lm.1.id, lm.1.label, ...).
Solange lm.set nicht gesetzt ist, zeigt der Skin sein Standardmenü.
"""
import json
import sys
import xbmc
import xbmcgui

SLOTS = 20
FIELDS = ('id', 'label', 'menu', 'action', 'widget', 'target')
# id: (Text, Widget-Gruppe, Aktion, alter Ausblende-Schalter)
BUILTIN = [
    ('movies', 342, '5000', '', 'HomeMenuNoMovieButton'),
    ('tvshows', 20343, '6000', '', 'HomeMenuNoTVShowButton'),
    ('music', 2, '7000', 'ActivateWindow(Music,root,return)', 'HomeMenuNoMusicButton'),
    ('disc', 427, '21000', 'PlayDisc', ''),
    ('musicvideos', 20389, '16000', 'ActivateWindow(Videos,musicvideos,return)', 'HomeMenuNoMusicVideoButton'),
    ('livetv', 19020, '12000', 'ActivateWindow(TVChannels)', 'HomeMenuNoTVButton'),
    ('radio', 19021, '13000', 'ActivateWindow(RadioChannels)', 'HomeMenuNoRadioButton'),
    ('games', 15016, '17000', 'ActivateWindow(Games)', 'HomeMenuNoGamesButton'),
    ('addons', 24001, '8000', 'ActivateWindow(1100)', 'HomeMenuNoProgramsButton'),
    ('pictures', 1, '4000', 'ActivateWindow(Pictures)', 'HomeMenuNoPicturesButton'),
    ('video', 3, '11000', 'ActivateWindow(Videos,root)', 'HomeMenuNoVideosButton'),
    ('favorites', 10134, '14000', 'ActivateWindow(favouritesbrowser)', 'HomeMenuNoFavButton'),
    ('weather', 8, '15000', '', 'HomeMenuNoWeatherButton'),
]
COLORS = [  # Datei in colors/, Farbe
    ('bernstein', 'F2A93B'),
    ('gelb', 'F5D547'),
    ('gold', 'D4AF37'),
    ('orange', 'F58235'),
    ('koralle', 'FF7A66'),
    ('rot', 'E5484D'),
    ('kirsche', 'C2255C'),
    ('pink', 'F06BB0'),
    ('flieder', 'C9A7F5'),
    ('violett', '9B6DFF'),
    ('indigo', '6C7BFF'),
    ('blau', '3B8BFF'),
    ('eisblau', '8FC3EA'),
    ('cyan', '35C9E8'),
    ('tuerkis', '2EC4B6'),
    ('mint', '8FE3C0'),
    ('gruen', '4CC26A'),
    ('limette', 'B5DB4C'),
    ('salbei', '9CC9A3'),
    ('oliv', 'A3A35A'),
    ('sand', 'D9C3A0'),
    ('kupfer', 'C77B4F'),
    ('silber', 'B8BEC9'),
    ('weiss', 'F5F5F3'),
]
L = xbmc.getLocalizedString
DLG = xbmcgui.Dialog()


def rpc(method, **params):
    r = json.loads(xbmc.executeJSONRPC(json.dumps(
        {'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params})))
    return r.get('result') or {}


def quote(s):
    return '"%s"' % s.replace('\\', '\\\\').replace('"', '\\"')


def get(name):
    return xbmc.getInfoLabel('Skin.String(%s)' % name)


def put(name, value):
    if get(name) == value:
        return
    if value:
        xbmc.executebuiltin('Skin.SetString(%s,%s)' % (name, quote(value)))
    else:
        xbmc.executebuiltin('Skin.Reset(%s)' % name)


def has(cond):
    return xbmc.getCondVisibility(cond)


# ---------- Menü ----------
def builtin(bid):
    for i, text, menu, action, _ in BUILTIN:
        if i == bid:
            return dict(id=i, label=L(text), menu=menu, action=action, widget='', target='')


def load():
    if not has('Skin.HasSetting(lm.set)'):
        # Laufwerk und Spiele nur, wenn sie im Standardmenü gerade zu sehen sind
        off = {'disc': '!System.HasMediaDVD', 'games': '!System.GetBool(gamesgeneral.enable)'}
        return [builtin(b[0]) for b in BUILTIN
                if not (b[4] and has('Skin.HasSetting(%s)' % b[4])) and not (b[0] in off and has(off[b[0]]))]
    items = []
    for n in range(1, SLOTS + 1):
        t = {f: get('lm.%d.%s' % (n, f)) for f in FIELDS}
        if t['id']:
            items.append(t)
    return items


def save(items):
    for n in range(1, SLOTS + 1):
        t = items[n - 1] if n <= len(items) else {}
        for f in FIELDS:
            put('lm.%d.%s' % (n, f), t.get(f, ''))
    # Befehle laufen der Reihe nach; auf den letzten warten heisst: alles ist gespeichert
    xbmc.executebuiltin('Skin.SetBool(lm.set)', True)


def own(label, action, widget='', target='videos'):
    return dict(id='own', label=label, menu='18000', action=action, widget=widget, target=target)


def pick(heading, entries):
    """entries: [(Text, Wert)] -> Wert oder None"""
    if not entries:
        DLG.ok(heading, L(31739))
        return None
    n = DLG.select(heading, [e[0] for e in entries])
    return entries[n][1] if n >= 0 else None


def from_favourite():
    favs = rpc('Favourites.GetFavourites', properties=['window', 'windowparameter', 'path']).get('favourites') or []
    out = []
    for f in favs:
        kind, title = f.get('type'), f['title']
        if kind == 'window':
            p, w = f.get('windowparameter', ''), f.get('window', 'videos')
            act = 'ActivateWindow(%s,%s,return)' % (w, quote(p)) if p else 'ActivateWindow(%s)' % w
            out.append((title, own(title, act, p, w)))
        elif kind == 'media':
            out.append((title, own(title, 'PlayMedia(%s)' % quote(f['path']))))
        elif kind == 'script':
            out.append((title, own(title, 'RunScript(%s)' % quote(f['path']))))
        elif kind == 'androidapp':
            out.append((title, own(title, 'StartAndroidActivity(%s)' % quote(f['path'].split('/')[-1]))))
    return pick(L(31734), out)


def from_addon():
    seen = {}
    for content in ('video', 'audio', 'image', 'executable'):
        for a in rpc('Addons.GetAddons', content=content, enabled=True, properties=['name']).get('addons') or []:
            seen[a['addonid']] = a['name']
    out = [(n, own(n, 'RunAddon(%s)' % i)) for i, n in sorted(seen.items(), key=lambda x: x[1].lower())]
    return pick(L(31735), out)


def from_folder():
    kind = pick(L(31736), [(L(3), 'videos'), (L(2), 'music')])
    if not kind:
        return None
    path = DLG.browse(0, L(31736), 'video' if kind == 'videos' else 'music')
    if not path:
        return None
    name = path.rstrip('/\\').replace('\\', '/').split('/')[-1]
    name = DLG.input(L(31732), name)
    return own(name, 'ActivateWindow(%s,%s,return)' % (kind, quote(path)), path, kind) if name else None


def from_android():
    files = rpc('Files.GetDirectory', directory='androidapp://sources/apps/').get('files') or []
    out = [(f['label'], own(f['label'], 'StartAndroidActivity(%s)' % quote(f['file'].rstrip('/').split('/')[-1])))
           for f in sorted(files, key=lambda f: f['label'].lower())]
    return pick(L(31737), out)


def add(items):
    if len(items) >= SLOTS:
        DLG.ok(L(31720), L(31740) % SLOTS)
        return None
    used = {t['id'] for t in items}
    entries = [(L(b[1]), ('std', b[0])) for b in BUILTIN if b[0] not in used]
    entries += [(L(31734) + ' …', ('own', from_favourite)), (L(31735) + ' …', ('own', from_addon)),
                (L(31736) + ' …', ('own', from_folder))]
    if has('System.Platform.Android'):
        entries.append((L(31737) + ' …', ('own', from_android)))
    choice = pick(L(31721), entries)
    if not choice:
        return None
    return builtin(choice[1]) if choice[0] == 'std' else choice[1]()


def edit_tile(items, pos):
    last = 0
    while True:
        t = items[pos]
        acts = []
        if pos > 0:
            acts += [(L(31730), 'left'), (L(31741), 'first')]
        if pos < len(items) - 1:
            acts += [(L(31731), 'right'), (L(31742), 'last')]
        acts += [(L(31732), 'name'), (L(31733), 'del')]
        names = [a[1] for a in acts]
        n = DLG.select('%s  ·  %d / %d' % (t['label'], pos + 1, len(items)), [a[0] for a in acts],
                       preselect=names.index(last) if last in names else 0)
        if n < 0:
            return pos
        last = names[n]
        if last in ('left', 'right', 'first', 'last'):
            new = {'left': pos - 1, 'right': pos + 1, 'first': 0, 'last': len(items) - 1}[last]
            items.insert(new, items.pop(pos))
            pos = new
        elif last == 'name':
            name = DLG.input(L(31732), t['label'])
            if not name:
                continue
            t['label'] = name
        else:
            if len(items) == 1:
                DLG.ok(L(31720), L(31743))
                continue
            if t['id'] == 'own' and not DLG.yesno(t['label'], L(31744)):
                continue
            items.pop(pos)
            save(items)
            return min(pos, len(items) - 1)
        save(items)


def edit():
    items, pos = load(), 0
    while True:
        rows = ['%d.  %s' % (n + 1, t['label']) for n, t in enumerate(items)]
        n = DLG.select(L(31720), rows + ['+  ' + L(31721), L(31722)], preselect=pos)
        if n < 0:
            return
        if n < len(items):
            pos = edit_tile(items, n)
        elif n == len(items):
            t = add(items)
            if t:
                items.append(t)
                save(items)
                pos = edit_tile(items, len(items) - 1)
            else:
                pos = n
        elif DLG.yesno(L(31722), L(31745)):
            for i in range(1, SLOTS + 1):
                for f in FIELDS:
                    put('lm.%d.%s' % (i, f), '')
            for b in BUILTIN:
                if b[4]:
                    xbmc.executebuiltin('Skin.Reset(%s)' % b[4], True)
            xbmc.executebuiltin('Skin.Reset(lm.set)', True)
            xbmc.sleep(200)
            items, pos = load(), 0


def hide(bid):
    items = load()
    rest = [t for t in items if t['id'] != bid]
    if rest and len(rest) < len(items):
        save(rest)


# ---------- Farben ----------
def current():
    name = rpc('Settings.GetSettingValue', setting='lookandfeel.skincolors').get('value') or 'SKINDEFAULT'
    if name.lower().endswith('.xml'):
        name = name[:-4]
    ring = name.endswith('-rand')
    base = name[:-5] if ring else name
    return ('bernstein' if base in ('SKINDEFAULT', 'defaults', '') else base), ring


def apply(base, ring):
    name = base + '-rand' if ring else ('SKINDEFAULT' if base == 'bernstein' else base)
    rpc('Settings.SetSettingValue', setting='lookandfeel.skincolors', value=name)


def color():
    base, ring = current()
    entries = []
    for name, value in COLORS:
        li = xbmcgui.ListItem(name.capitalize().replace('Tuerkis', 'Türkis').replace('Gruen', 'Grün'))
        li.setLabel2('FF' + value)
        entries.append(li)
    chosen = DLG.colorpicker(L(31723), 'FF' + dict(COLORS).get(base, COLORS[0][1]), colorlist=entries)
    for name, value in COLORS:
        if chosen and chosen.upper()[-6:] == value and name != base:
            apply(name, ring)


def main():
    home = xbmcgui.Window(10000)
    if home.getProperty('lumen.busy'):   # nie zwei Editoren gleichzeitig
        return
    home.setProperty('lumen.busy', '1')
    try:
        run(sys.argv[1:] or ['edit'])
    finally:
        home.clearProperty('lumen.busy')


def run(args):
    if args[0] == 'edit':
        edit()
    elif args[0] == 'hide' and len(args) > 1:
        hide(args[1])
    elif args[0] == 'color':
        color()
    elif args[0] == 'ring':
        base, ring = current()
        apply(base, not ring)


main()
