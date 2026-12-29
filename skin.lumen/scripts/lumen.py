# -*- coding: utf-8 -*-
"""Lumen: Menü der Startseite bearbeiten und Akzentfarbe wählen.

RunScript(special://skin/scripts/lumen.py,edit)        Editor
RunScript(special://skin/scripts/lumen.py,hide,<id>)   Standardkachel entfernen
RunScript(special://skin/scripts/lumen.py,color)       Akzentfarbe
RunScript(special://skin/scripts/lumen.py,ring)        Fokusrand weiss/farbig
RunScript(special://skin/scripts/lumen.py,reload,<min>) Widgets mit diesem Intervall neu laden

Die Kacheln stehen in den Skin-Einstellungen (lm.1.id, lm.1.label, ...).
Solange lm.set nicht gesetzt ist, zeigt der Skin sein Standardmenü.
Eigene Widgets einer Kachel: lm.N.wset = 1 und lm.N.wK.label/.target sowie der
Pfad in genau einem von lm.N.wK.poster/.wide/.square (die Darstellung).
lm.N.wK.refresh = 10/30/60: der Skin hängt lm.N.wK.sep (&reload= oder ?reload=)
und Window(Home).Property(lumen.r<min>) an den Pfad; ein Wecker ändert den Wert.
Dann ist lm.N.menu = 19000 und die Standard-Reihen der Kachel sind aus.
"""
import json
import sys
import time
import xbmc
import xbmcgui

SLOTS = 20
WIDGETS = 5
FIELDS = ('id', 'label', 'menu', 'action', 'widget', 'target')
STYLES = ('poster', 'wide', 'square')
REFRESH = ('', '10', '30', '60')
TMDB = 'plugin.video.themoviedb.helper'
OWN_ROWS = '19000'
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
            return dict(id=i, label=L(text), menu=menu, action=action, widget='', target='', widgets=[])


def base_menu(t):
    for i, _, menu, _, _ in BUILTIN:
        if i == t['id']:
            return menu
    return '18000'


def load_widgets(n):
    out = []
    for k in range(1, WIDGETS + 1):
        w = 'lm.%d.w%d.' % (n, k)
        for style in STYLES:
            path = get(w + style)
            if path:
                out.append(dict(label=get(w + 'label'), target=get(w + 'target') or 'videos', path=path, style=style,
                                refresh=get(w + 'refresh')))
                break
    return out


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
            t['widgets'] = load_widgets(n)
            items.append(t)
    return items


def save(items):
    reload_on = False
    for n in range(1, SLOTS + 1):
        t = items[n - 1] if n <= len(items) else {}
        ws = t.get('widgets') or []
        if t:
            t['menu'] = OWN_ROWS if ws else base_menu(t)
        for f in FIELDS:
            put('lm.%d.%s' % (n, f), t.get(f, ''))
        for k in range(1, WIDGETS + 1):
            w = ws[k - 1] if k <= len(ws) else {}
            pre = 'lm.%d.w%d.' % (n, k)
            put(pre + 'label', w.get('label', ''))
            put(pre + 'target', w.get('target', ''))
            for style in STYLES:
                put(pre + style, w.get('path', '') if w.get('style') == style else '')
            r = w.get('refresh', '') if w.get('path', '').startswith('plugin://') else ''
            put(pre + 'refresh', r)
            put(pre + 'sep', ('&reload=' if '?' in w['path'] else '?reload=') if r else '')
            reload_on = reload_on or bool(r)
        put('lm.%d.wset' % n, '1' if ws else '')
    if reload_on != has('Skin.HasSetting(lm.reload)'):
        xbmc.executebuiltin('Skin.ToggleSetting(lm.reload)')
    if reload_on:
        start_alarms()
    # Befehle laufen der Reihe nach; auf den letzten warten heisst: alles ist gespeichert
    xbmc.executebuiltin('Skin.SetBool(lm.set)', True)


def own(label, action, widget='', target='videos'):
    return dict(id='own', label=label, menu='18000', action=action, widget=widget, target=target, widgets=[])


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


# ---------- Addons durchsuchen ----------
KINDS = (('video', 'video', 'videos'), ('audio', 'music', 'music'), ('image', 'pictures', 'pictures'))


def addon_list():
    out = []
    for content, media, target in KINDS:
        for a in rpc('Addons.GetAddons', type='xbmc.python.pluginsource', content=content, enabled=True,
                     properties=['name']).get('addons') or []:
            out.append((a['name'], (a['addonid'], a['name'], media, target)))
    seen, res = set(), []
    for e in sorted(out, key=lambda e: e[0].lower()):
        if e[1][0] not in seen:
            seen.add(e[1][0])
            res.append(e)
    return res


def browse_addon(files_too):
    """Durch die Ordner eines Addons gehen. Ergebnis: dict(path, label, target, folder) oder None."""
    start = pick(L(31735), addon_list())
    if not start:
        return None
    aid, name, media, target = start
    stack = [('plugin://%s/' % aid, name)]
    while stack:
        path, label = stack[-1]
        files = rpc('Files.GetDirectory', directory=path, media=media).get('files') or []
        rows, vals = ['+  ' + L(31757)], [None]
        for f in files:
            folder = f.get('filetype') == 'directory'
            if folder or files_too:
                rows.append(('\u203a  ' if folder else '\u2022  ') + f['label'])
                vals.append(f)
        n = DLG.select(' / '.join(x[1] for x in stack[-3:]), rows)
        if n < 0:
            stack.pop()
        elif n == 0:
            return dict(path=path, label=label, target=target, folder=True)
        elif vals[n].get('filetype') == 'directory':
            stack.append((vals[n]['file'], vals[n]['label']))
        else:
            return dict(path=vals[n]['file'], label=vals[n]['label'], target=target, folder=False)
    return None


def from_addon_entry():
    e = browse_addon(True)
    if not e:
        return None
    name = DLG.input(L(31732), e['label'])
    if not name:
        return None
    if e['folder']:
        return own(name, 'ActivateWindow(%s,%s,return)' % (e['target'], quote(e['path'])), e['path'], e['target'])
    return own(name, 'PlayMedia(%s)' % quote(e['path']))


LIBRARY = [  # Text, Pfad, Fenster, Darstellung
    (31010, 'special://skin/playlists/inprogress_movies.xsp', 'videos', 'poster'),
    (20386, 'special://skin/playlists/recent_unwatched_movies.xsp', 'videos', 'poster'),
    (31007, 'special://skin/playlists/unwatched_movies.xsp', 'videos', 'poster'),
    (31006, 'special://skin/playlists/random_movies.xsp', 'videos', 'poster'),
    (626, 'videodb://inprogresstvshows', 'videos', 'poster'),
    (20387, 'special://skin/playlists/recent_unwatched_episodes.xsp', 'videos', 'wide'),
    (31122, 'special://skin/playlists/unwatched_tvshows.xsp', 'videos', 'poster'),
    (517, 'musicdb://recentlyplayedalbums', 'music', 'square'),
    (359, 'musicdb://recentlyaddedalbums/', 'music', 'square'),
    (31012, 'special://skin/playlists/random_albums.xsp', 'music', 'square'),
]


TMDB_LISTS = [  # Text, info, tmdb_type
    (31764, 'trending_week', 'movie'), (31765, 'popular', 'movie'), (31766, 'now_playing', 'movie'),
    (31767, 'upcoming', 'movie'), (31768, 'top_rated', 'movie'), (31769, 'trending_week', 'tv'),
    (31770, 'popular', 'tv'), (31771, 'airing_today', 'tv'), (31772, 'on_the_air', 'tv'), (31773, 'top_rated', 'tv'),
]


def from_tmdb():
    if not has('System.HasAddon(%s)' % TMDB):
        if not DLG.yesno(L(31778), L(31777)):
            return None
        xbmc.executebuiltin('InstallAddon(%s)' % TMDB, True)
        for _ in range(60):   # die Installation läuft im Hintergrund weiter
            if has('System.HasAddon(%s)' % TMDB):
                break
            xbmc.sleep(500)
        else:
            return None
    e = pick(L(31778), [(L(a), (a, b, c)) for a, b, c in TMDB_LISTS])
    if not e:
        return None
    path = 'plugin://%s/?info=%s&tmdb_type=%s' % (TMDB, e[1], e[2])
    return dict(label=L(e[0]), path=path, target='videos', style='poster', refresh='60')


def start_alarms():
    for m in REFRESH[1:]:
        name = 'lumen_r' + m
        if not has('System.HasAlarm(%s)' % name):
            xbmc.executebuiltin('AlarmClock(%s,"RunScript(special://skin/scripts/lumen.py,reload,%s)",%s,silent,loop)'
                                % (name, m, m))


def reload(m):
    xbmcgui.Window(10000).setProperty('lumen.r' + m, str(int(time.time())))


def refresh_name(r):
    return L(31775) if not r else L(31776) % r


def widget_source():
    """Quelle für ein Widget: dict(path, label, target, style) oder None."""
    kind = pick(L(31748), [(L(31756) + ' …', 'addon'), (L(31778) + ' …', 'tmdb'), (L(31758) + ' …', 'lib'),
                           (L(31734) + ' …', 'fav'), (L(31736) + ' …', 'folder')])
    if kind == 'tmdb':
        return from_tmdb()
    if kind == 'addon':
        e = browse_addon(False)
        if e:
            e['style'] = 'square' if e['target'] == 'music' else 'poster'
        return e
    if kind == 'lib':
        e = pick(L(31758), [(L(a), (a, b, c, d)) for a, b, c, d in LIBRARY])
        return e and dict(label=L(e[0]), path=e[1], target=e[2], style=e[3])
    if kind == 'fav':
        favs = rpc('Favourites.GetFavourites', properties=['window', 'windowparameter']).get('favourites') or []
        e = pick(L(31734), [(f['title'], f) for f in favs if f.get('type') == 'window' and f.get('windowparameter')])
        if e:
            t = 'music' if e.get('window', '').lower().startswith('music') else 'videos'
            return dict(label=e['title'], path=e['windowparameter'], target=t,
                        style='square' if t == 'music' else 'poster')
        return None
    if kind == 'folder':
        t = pick(L(31736), [(L(3), 'videos'), (L(2), 'music')])
        if not t:
            return None
        path = DLG.browse(0, L(31736), 'video' if t == 'videos' else 'music')
        if path:
            return dict(label=path.rstrip('/\\').replace('\\', '/').split('/')[-1], path=path, target=t,
                        style='square' if t == 'music' else 'poster')
    return None


def style_name(style):
    return L({'poster': 31752, 'wide': 31753, 'square': 31754}[style])


def edit_widget(ws, k):
    last = 0
    while True:
        w = ws[k]
        acts = []
        if k > 0:
            acts.append((L(31749), 'up'))
        if k < len(ws) - 1:
            acts.append((L(31750), 'down'))
        acts += [(L(31732), 'name'), ('%s: %s' % (L(31751), style_name(w['style'])), 'style')]
        if w['path'].startswith('plugin://'):
            acts.append(('%s: %s' % (L(31774), refresh_name(w.get('refresh'))), 'refresh'))
        acts.append((L(31755), 'del'))
        names = [a[1] for a in acts]
        n = DLG.select(w['label'], [a[0] for a in acts], preselect=names.index(last) if last in names else 0)
        if n < 0:
            return k
        last = names[n]
        if last in ('up', 'down'):
            new = k - 1 if last == 'up' else k + 1
            ws.insert(new, ws.pop(k))
            k = new
        elif last == 'name':
            name = DLG.input(L(31732), w['label'])
            if name:
                w['label'] = name
        elif last == 'style':
            s = pick(L(31751), [(style_name(x), x) for x in STYLES])
            if s:
                w['style'] = s
        elif last == 'refresh':
            r = pick(L(31774), [(refresh_name(x), x or 'off') for x in REFRESH])
            if r:
                w['refresh'] = '' if r == 'off' else r
        else:
            ws.pop(k)
            return max(0, min(k, len(ws) - 1))


def edit_widgets(items, pos):
    t = items[pos]
    ws, k = t.setdefault('widgets', []), 0
    while True:
        rows = ['%d.  %s  ·  %s' % (i + 1, w['label'], style_name(w['style'])) for i, w in enumerate(ws)]
        extra = ['+  ' + L(31748)] + ([L(31759)] if ws else [])
        n = DLG.select('%s  ·  %s' % (t['label'], L(31746)), rows + extra, preselect=k)
        if n < 0:
            return
        if n < len(ws):
            k = edit_widget(ws, n)
        elif n == len(ws):
            if len(ws) >= WIDGETS:
                DLG.ok(L(31746), L(31760) % WIDGETS)
                continue
            if not ws and t['id'] != 'own' and not DLG.yesno(L(31746), L(31762)):
                continue
            w = widget_source()
            if not w:
                continue
            name = DLG.input(L(31732), w['label'])
            if not name:
                continue
            w['label'] = name
            ws.append(dict(label=w['label'], path=w['path'], target=w['target'], style=w['style'],
                           refresh=w.get('refresh', '')))
            k = edit_widget(ws, len(ws) - 1)
        else:
            del ws[:]
            k = 0
        save(items)


def add(items):
    if len(items) >= SLOTS:
        DLG.ok(L(31720), L(31740) % SLOTS)
        return None
    used = {t['id'] for t in items}
    entries = [(L(b[1]), ('std', b[0])) for b in BUILTIN if b[0] not in used]
    entries += [(L(31734) + ' …', ('own', from_favourite)), (L(31735) + ' …', ('own', from_addon)),
                (L(31756) + ' …', ('own', from_addon_entry)), (L(31736) + ' …', ('own', from_folder))]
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
        nw = len(t.get('widgets') or [])
        acts += [(L(31732), 'name'), (L(31746) + ' (%s)' % (nw or L(31747)), 'widgets'), (L(31733), 'del')]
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
        elif last == 'widgets':
            edit_widgets(items, pos)
            continue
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
            save([])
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
    args = sys.argv[1:] or ['edit']
    if args[0] == 'reload':   # vom Wecker, darf neben dem Editor laufen
        reload(args[1] if len(args) > 1 else '10')
        return
    if args[0] == 'alarms':
        if has('Skin.HasSetting(lm.reload)'):
            start_alarms()
        return
    home = xbmcgui.Window(10000)
    if home.getProperty('lumen.busy'):   # nie zwei Editoren gleichzeitig
        return
    home.setProperty('lumen.busy', '1')
    try:
        run(args)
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
