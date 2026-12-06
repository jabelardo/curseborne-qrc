#!/usr/bin/env python3
"""Build the static site in docs/ from data/*.yml, data/pages.json and static/.

    python3 tools/build.py

Needs only PyYAML. docs/ is deleted and written from scratch: don't edit it by hand. If any data is incomplete (a
missing field, book reference, page, or status effect that a [[link]] points to), nothing is written and the problems are listed.
The data and the visible strings are Spanish; everything else is English.
"""
import hashlib
import html
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'


def static_version(name):
    """A short hash of static/<name>, added to its address (style.css?v=…) so browsers fetch it again when it
    changes instead of keeping the copy GitHub Pages lets them cache for 10 minutes."""
    return hashlib.sha256((ROOT / 'static' / name).read_bytes()).hexdigest()[:10]
OUTPUT = ROOT / 'docs'
STATUS_GROUPS = ['Combate', 'Social', 'General']   # the Core's tags; General = no tag
GROUP_TITLES = {'General': 'Generales'}
AREA_GROUPS = ['Menor', 'Moderada', 'Mayor']   # the Complication in the book's brackets

errors = []


def load(name):
    path = DATA / name
    return yaml.safe_load(path.read_text(encoding='utf-8')) if path.exists() else None


def slug(text):
    s = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def sort_key(text):
    """Spanish alphabetical order: ignore accents and case."""
    return unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode().lower()


SITE = load('site.yml')
PAGES = json.loads((DATA / 'pages.json').read_text(encoding='utf-8'))
STATUS = load('status_effects.yml')
STATUS_BY_NAME = {e['name']: e for e in (STATUS or {}).get('effects', [])}
AREAS = load('area_effects.yml')
TRICKS = load('tricks.yml')
DREAD = load('dread_powers.yml')
SPELLS = load('spells.yml')
LINEAGES = load('lineages.yml')
CREATION = load('character_creation.yml')


def page_ref(entry, where):
    """The page shown for an entry: the Compacta's when it has one, otherwise the Core's, marked «LR»."""
    for book, prefix in (('compacta', ''), ('core', 'LR ')):
        ref = entry.get(book)
        if ref:
            page = PAGES.get(book, {}).get(ref)
            if page is None:
                errors.append(f'{where}: {book} reference «{ref}» has no page; run tools/pages.py')
                return '?'
            return f'{prefix}{page}'
    errors.append(f'{where}: no `compacta` or `core` reference')
    return '?'


def summary_intro(text):
    """The short intro before the first colon of a summary («Infección mística o biológica»), or None. The Foundry
    compendium uses it as the tooltip of the status or area effect."""
    head, sep, _ = ' '.join((text or '').split()).partition(': ')
    return head if sep and '[[' not in head and '*' not in head else None


# --- Text markup -----------------------------------------------------------------------------------------------------

LINK = re.compile(r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]')


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\*(.+?)\*', r'<em>\1</em>', s)
    s = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)', r'<a href="\2">\1</a>', s)
    return s


def render(s, base='', where='', tips=True):
    """Turn the data markup into HTML. With tips=False, [[links]] become plain italics (no card inside a card)."""
    parts, last = [], 0
    for m in LINK.finditer(s or ''):
        parts.append(inline(s[last:m.start()]))
        name, shown = m.group(1).strip(), (m.group(2) or m.group(1)).strip()
        if name not in STATUS_BY_NAME:
            errors.append(f'{where}: [[{name}]] is not a status effect in data/status_effects.yml')
            parts.append(html.escape(shown))
        elif not tips:
            parts.append(f'<em>{html.escape(shown)}</em>')
        else:
            parts.append(status_tip(STATUS_BY_NAME[name], shown, base))
        last = m.end()
    parts.append(inline((s or '')[last:]))
    return ''.join(parts)


def status_tip(e, shown, base):
    """A status effect's name with its pop-up card (on hover or tap) and a link to its row."""
    tags = ', '.join(t for t in e['types'] if t != 'General')
    page = page_ref(e, e['name'])
    meta = f'{tags} · pág. {page}' if tags else f'pág. {page}'
    return (f'<span class="status" tabindex="0"><a href="{base}estados.html#{slug(e["name"])}">{html.escape(shown)}</a>'
            f'<span class="tip" role="tooltip"><strong>{html.escape(e["name"])}</strong> <em>{meta}</em>'
            f'<span>{render(e["summary"], base, e["name"], tips=False)}</span>'
            f'<span class="resolution"><strong>Resolución:</strong> {render(e["resolution"], base, e["name"], tips=False)}</span>'
            f'</span></span>')


# --- Common layout ---------------------------------------------------------------------------------------------------

def built_sections():
    return {s['id'] for s in SITE['sections'] if s['id'] in BUILDERS and BUILDERS[s['id']][0]() is not None}


def layout(title, body, current='', base='', head=''):
    built = built_sections()
    links = []
    for s in SITE['sections']:
        if s['id'] in built:
            mark = ' aria-current="page"' if s['id'] == current else ''
            links.append(f'<a href="{base}{s["file"]}"{mark}>{html.escape(s["title"])}</a>')
        else:
            links.append(f'<span class="pending" title="En preparación">{html.escape(s["title"])}</span>')
    full_title = f'{html.escape(title)} · {html.escape(SITE["title"])}' if title else html.escape(SITE['title'])
    home_mark = ' aria-current="page"' if current == 'home' else ''
    nl = '\n'
    return f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full_title}</title>
<link rel="stylesheet" href="{base}style.css?v={static_version("style.css")}">{nl + head if head else ""}
</head>
<body>
<header>
<h1><a href="{base}index.html">{html.escape(SITE["title"])}</a></h1>
<p>{html.escape(SITE["subtitle"])}</p>
</header>
<nav>
<a href="{base}index.html"{home_mark}>Inicio</a>
{nl.join(links)}
</nav>
<main>
{body}
</main>
<footer>
<p>{render(SITE["footer"])}</p>
</footer>
<script>(function () {{ /* a narrow screen scrolls the menu (and the Lineage row) sideways: show the current link */
    var rows = document.querySelectorAll('nav, .lin-nav');
    for (var i = 0; i < rows.length; i++) {{
        var row = rows[i], a = row.querySelector('[aria-current]');
        if (a && row.scrollWidth > row.clientWidth) {{ row.scrollLeft = a.offsetLeft - (row.clientWidth - a.offsetWidth) / 2; }}
    }}
}}());</script>
</body>
</html>
'''


# --- Pages -----------------------------------------------------------------------------------------------------------

def home():
    built = built_sections()
    items = []
    for s in SITE['sections']:
        if s['id'] in built:
            items.append(f'<li><a href="{s["file"]}">{html.escape(s["title"])}</a></li>')
        else:
            items.append(f'<li><span class="pending">{html.escape(s["title"])}</span> <small>(en preparación)</small></li>')
    nl = '\n'
    body = f'''<h2>Bienvenida</h2>
<p>{render(SITE["welcome"])}</p>
<h3>Contenido</h3>
<ul class="link-list">
{nl.join(items)}
</ul>'''
    return {'index.html': layout('', body, 'home')}


def status_effects():
    for e in STATUS['effects']:
        for field in ('name', 'types', 'summary', 'resolution'):
            if not e.get(field):
                errors.append(f'status_effects.yml: «{e.get("name", "?")}» has no «{field}»')
        if e.get('summary') and not summary_intro(e['summary']):
            errors.append(f'status_effects.yml: «{e["name"]}»: the summary has no short intro before a colon')
        for t in e.get('types') or []:
            if t not in STATUS_GROUPS:
                errors.append(f'status_effects.yml: «{e["name"]}» has type «{t}» (must be one of {", ".join(STATUS_GROUPS)})')
    page = page_ref(STATUS, 'status_effects.yml')
    titles = {group: GROUP_TITLES.get(group, group) for group in STATUS_GROUPS}
    toc = ' · '.join(f'<a href="#{slug(t)}">{html.escape(t)}</a>' for t in titles.values())
    parts = ['<h2>Efectos de estado</h2>',
             f'<p>{render(STATUS["intro"], where="status_effects.yml")} <span class="page">(pág. {page})</span></p>',
             f'<p class="toc">{toc}</p>']
    with_id = set()
    nl = '\n'
    for group in STATUS_GROUPS:
        rows = []
        effects = sorted((e for e in STATUS['effects'] if group in (e.get('types') or [])), key=lambda e: sort_key(e['name']))
        for e in effects:
            ident = slug(e['name'])
            id_attr = '' if ident in with_id else f' id="{ident}"'   # an effect in two groups: the first row gets the id
            with_id.add(ident)
            note = f'<br><small>{render(e["note"], where=e["name"])}</small>' if e.get('note') else ''
            rows.append(f'<tr{id_attr}><th scope="row">{html.escape(e["name"])}{note}</th>'
                        f'<td data-label="Qué hace">{render(e["summary"], where=e["name"])}</td>'
                        f'<td data-label="Resolución">{render(e["resolution"], where=e["name"])}</td>'
                        f'<td class="num" data-label="Pág.">{page_ref(e, e["name"])}</td></tr>')
        parts.append(f'''<h3 id="{slug(titles[group])}">{html.escape(titles[group])}</h3>
<div class="table-wrap"><table class="cards">
<colgroup><col class="c-name"><col><col><col class="c-page"></colgroup>
<thead><tr><th>Efecto</th><th>Qué hace</th><th>Resolución</th><th>Pág.</th></tr></thead>
<tbody>
{nl.join(rows)}
</tbody>
</table></div>''')
    return {'estados.html': layout('Efectos de estado', nl.join(parts), 'status_effects')}


def area_effects():
    for e in AREAS['effects']:
        for field in ('name', 'complication', 'summary', 'consequence'):
            if not e.get(field):
                errors.append(f'area_effects.yml: «{e.get("name", "?")}» has no «{field}»')
        if e.get('summary') and not summary_intro(e['summary']):
            errors.append(f'area_effects.yml: «{e["name"]}»: the summary has no short intro before a colon')
        if e.get('complication') and e['complication'] not in AREA_GROUPS:
            errors.append(f'area_effects.yml: «{e["name"]}» has complication «{e["complication"]}» '
                          f'(must be one of {", ".join(AREA_GROUPS)})')
    page = page_ref(AREAS, 'area_effects.yml')
    toc = ' · '.join(f'<a href="#{slug(g)}">{html.escape(g)}</a>' for g in AREA_GROUPS)
    parts = ['<h2>Efectos de área</h2>',
             f'<p>{render(AREAS["intro"], where="area_effects.yml")} <span class="page">(pág. {page})</span></p>',
             f'<p class="toc">{toc}</p>']
    nl = '\n'
    for group in AREA_GROUPS:
        rows = []
        effects = sorted((e for e in AREAS['effects'] if e.get('complication') == group), key=lambda e: sort_key(e['name']))
        for e in effects:
            where = e['name']
            note = f'<br><small>{render(e["note"], where=where)}</small>' if e.get('note') else ''
            summary = render(e['summary'], where=where)
            if e.get('exemption'):
                summary += f'<br><strong>Excepto:</strong> {render(e["exemption"], where=where)}'
            consequence = render(e['consequence'], where=where)
            for key, label in (('influence', 'En influencia'), ('investigation', 'En investigación')):
                if e.get(key):
                    consequence += f'<br><strong>{label}:</strong> {render(e[key], where=where)}'
            rows.append(f'<tr id="{slug(e["name"])}"><th scope="row">{html.escape(e["name"])}{note}</th>'
                        f'<td data-label="Qué hace">{summary}</td>'
                        f'<td data-label="Si no se paga">{consequence}</td>'
                        f'<td class="num" data-label="Pág.">{page_ref(e, where)}</td></tr>')
        if not rows:
            continue
        parts.append(f'''<h3 id="{slug(group)}">{html.escape(group)}</h3>
<div class="table-wrap"><table class="cards">
<colgroup><col class="c-name"><col><col><col class="c-page"></colgroup>
<thead><tr><th>Efecto</th><th>Qué hace</th><th>Si no se paga</th><th>Pág.</th></tr></thead>
<tbody>
{nl.join(rows)}
</tbody>
</table></div>''')
    return {'areas.html': layout('Efectos de área', nl.join(parts), 'area_effects')}


def ordered_tricks(group):
    """A group's Tricks in Spanish alphabetical order; a Trick with `under` goes right after its parent, in data order."""
    tricks = group['tricks']
    names = {t['name'] for t in tricks}
    for t in tricks:
        if t.get('under') and t['under'] not in names:
            errors.append(f'tricks.yml: «{t["name"]}» is under «{t["under"]}», which is not in «{group["title"]}»')
    result = []
    for t in sorted((t for t in tricks if not t.get('under')), key=lambda t: sort_key(t['name'])):
        result.append(t)
        result.extend(c for c in tricks if c.get('under') == t['name'])
    return result


def tricks():
    for g in TRICKS['groups']:
        for field in ('id', 'title', 'intro', 'tricks'):
            if not g.get(field):
                errors.append(f'tricks.yml: group «{g.get("title", "?")}» has no «{field}»')
        for t in g.get('tricks') or []:
            for field in ('name', 'cost', 'compacta', 'effect'):
                if not t.get(field):
                    errors.append(f'tricks.yml: «{t.get("name", "?")}» has no «{field}»')
    nl = '\n'
    appendix = render(TRICKS['appendix']['text'], where='tricks.yml').replace(
        '{page}', page_ref(TRICKS['appendix'], 'tricks.yml appendix'))
    toc = ' · '.join(f'<a href="#{g["id"]}">{html.escape(re.sub(r"^Trucos (de )?", "", g["title"]))}</a>'
                     for g in TRICKS['groups'])
    parts = ['<h2>Trucos</h2>',
             f'<p>{render(TRICKS["intro"], where="tricks.yml")} <span class="page">(pág. {page_ref(TRICKS, "tricks.yml")})</span></p>',
             f'<p>{appendix}</p>',
             f'<p class="toc">{toc}</p>']
    used = set()
    for g in TRICKS['groups']:
        rows = []
        for t in ordered_tricks(g):
            ident = slug(t['name'])
            if ident in used:   # same name in two groups (Cambiar Actitud): the second id carries the group's
                ident = f'{ident}-{g["id"]}'
            used.add(ident)
            where = f'{t["name"]} ({g["title"]})'
            requires = f'<br><small>Requiere: {render(t["requires"], where=where)}</small>' if t.get('requires') else ''
            sub = ' class="sub"' if t.get('under') else ''
            mark = '<span class="sub-mark" aria-hidden="true">↳ </span>' if t.get('under') else ''
            rows.append(f'<tr id="{ident}"{sub}><th scope="row">{mark}{html.escape(t["name"])}{requires}</th>'
                        f'<td class="num" data-label="Coste">{html.escape(str(t["cost"]))}</td>'
                        f'<td data-label="Efecto">{render(t["effect"], where=where)}</td>'
                        f'<td class="num" data-label="Pág.">{page_ref(t, where)}</td></tr>')
        parts.append(f'''<h3 id="{g["id"]}">{html.escape(g["title"])}</h3>
<p>{render(g["intro"], where=g["title"])}</p>
<div class="table-wrap"><table class="cards">
<colgroup><col class="c-name"><col class="c-cost"><col><col class="c-page"></colgroup>
<thead><tr><th>Truco</th><th>Coste</th><th>Efecto</th><th>Pág.</th></tr></thead>
<tbody>
{nl.join(rows)}
</tbody>
</table></div>''')
    return {'trucos.html': layout('Trucos', nl.join(parts), 'tricks')}


def dread_powers():
    for g in DREAD['groups']:
        for field in ('id', 'title', 'compacta', 'intro', 'powers'):
            if not g.get(field):
                errors.append(f'dread_powers.yml: group «{g.get("title", "?")}» has no «{field}»')
        for p in g.get('powers') or []:
            for field in ('name', 'compacta', 'type', 'effect'):
                if not p.get(field):
                    errors.append(f'dread_powers.yml: «{p.get("name", "?")}» has no «{field}»')
    nl = '\n'
    curse = DREAD['curse_dice']
    toc = ' · '.join(f'<a href="#{g["id"]}">{html.escape(g["title"])}</a>' for g in DREAD['groups'])
    parts = ['<h2>Poderes Temibles</h2>',
             f'<p>{render(DREAD["intro"], where="dread_powers.yml")} '
             f'<span class="page">(pág. {page_ref(DREAD, "dread_powers.yml")})</span></p>',
             f'<p>{render(DREAD["fields"], where="dread_powers.yml")}</p>',
             f'<p><strong>Poderes Temibles como dados de maldición:</strong> {render(curse["text"], where="dread_powers.yml")} '
             f'<span class="page">(pág. {page_ref(curse, "dread_powers.yml curse_dice")})</span></p>',
             f'<p class="toc">{toc}</p>']
    used = set()
    for g in DREAD['groups']:
        rows = []
        for p in sorted(g['powers'], key=lambda p: sort_key(p['name'])):
            ident = slug(p['name'])
            if ident in used:
                errors.append(f'dread_powers.yml: «{p["name"]}» appears twice')
            used.add(ident)
            where = f'{p["name"]} ({g["title"]})'
            notes = ''.join(f'<br><small>{label}: {render(str(p[key]), where=where)}</small>'
                            for key, label in (('requires', 'Requisito'), ('injuries', 'Heridas')) if p.get(key))
            rows.append(f'<tr id="{ident}"><th scope="row">{html.escape(p["name"])}{notes}</th>'
                        f'<td data-label="Tipo">{render(p["type"], where=where)}</td>'
                        f'<td data-label="Efecto">{render(p["effect"], where=where)}</td>'
                        f'<td class="num" data-label="Pág.">{page_ref(p, where)}</td></tr>')
        parts.append(f'''<h3 id="{g["id"]}">{html.escape(g["title"])} <span class="page">(pág. {page_ref(g, g["title"])})</span></h3>
<p>{render(g["intro"], where=g["title"])}</p>
<div class="table-wrap"><table class="cards">
<colgroup><col class="c-name"><col class="c-type"><col><col class="c-page"></colgroup>
<thead><tr><th>Poder</th><th>Tipo</th><th>Efecto</th><th>Pág.</th></tr></thead>
<tbody>
{nl.join(rows)}
</tbody>
</table></div>''')
    return {'poderes-temibles.html': layout('Poderes Temibles', nl.join(parts), 'dread_powers')}


COST = re.compile(r'^(Sangrar|Retener) (\d+) dados? de maldición$')


def short_cost(cost):
    """«Sangrar 1 dado de maldición» -> «Sangrar 1» for the table column (its header says they are curse dice)."""
    m = COST.match(cost)
    return f'{m.group(1)} {m.group(2)}' if m else cost


def spell_page(s, practice):
    """hechizos/<slug>.html: one spell with its advances."""
    nl = '\n'
    base = '../'
    where = s['name']
    rows = []
    for a in s['advances']:
        rows.append(f'<tr><th scope="row">{html.escape(a["name"])}</th>'
                    f'<td class="num" data-label="Entramado">{a["level"]}</td>'
                    f'<td data-label="Efecto">{render(a["effect"], base, where)}</td></tr>')
    body = f'''<h2>{html.escape(s["name"])}</h2>
<ul class="facts">
<li><strong>Práctica:</strong> <a href="{base}hechizos.html#{slug(practice["name"])}">{html.escape(practice["name"])}</a> (Linaje: {html.escape(practice["lineage"])})</li>
<li><strong>Coste:</strong> {html.escape(s["cost"])}</li>
<li><strong>Sintonías:</strong> {html.escape(s["attunements"])}</li>
<li><strong>Página:</strong> {page_ref(s, where)}</li>
</ul>
<p>{render(s["summary"], base, where)}</p>
<h3>Avances</h3>
<div class="table-wrap"><table class="cards">
<colgroup><col class="c-name"><col class="c-level"><col></colgroup>
<thead><tr><th>Avance</th><th>Entramado</th><th>Efecto</th></tr></thead>
<tbody>
{nl.join(rows)}
</tbody>
</table></div>
<p><a href="{base}hechizos.html#{slug(practice["name"])}">← {html.escape(practice["name"])}</a> · <a href="{base}hechizos.html">Todos los hechizos</a></p>'''
    return layout(s['name'], body, 'spells', base)


def spell_row(s, base, where, row_id=None, note='', attrs=''):
    """A spell's row in a spells table, its name linked to its own page. attrs: more attributes for the <tr>."""
    id_attr = f' id="{row_id}"' if row_id else ''
    id_attr += attrs
    small = f'<br><small>{note}</small>' if note else ''
    return (f'<tr{id_attr}><th scope="row"><a href="{base}hechizos/{slug(s["name"])}.html">{html.escape(s["name"])}</a>{small}</th>'
            f'<td data-label="Coste">{html.escape(short_cost(s["cost"]))}</td>'
            f'<td data-label="Sintonías">{html.escape(s["attunements"])}</td>'
            f'<td data-label="Efecto">{render(s["summary"], base, where)}</td>'
            f'<td class="num" data-label="Pág.">{page_ref(s, where)}</td></tr>')


SPELLS_HEAD = '''<colgroup><col class="c-name"><col class="c-spell-cost"><col class="c-att"><col><col class="c-page"></colgroup>
<thead><tr><th>Hechizo</th><th>Coste</th><th>Sintonías</th><th>Efecto</th><th>Pág.</th></tr></thead>'''


def spells():
    for p in SPELLS['practices']:
        for field in ('name', 'lineage', 'compacta', 'spells'):
            if not p.get(field):
                errors.append(f'spells.yml: practice «{p.get("name", "?")}» has no «{field}»')
        for s in p.get('spells') or []:
            for field in ('name', 'compacta', 'cost', 'attunements', 'summary', 'advances'):
                if not s.get(field):
                    errors.append(f'spells.yml: «{s.get("name", "?")}» has no «{field}»')
            for a in s.get('advances') or []:
                for field in ('name', 'level', 'effect'):
                    if not a.get(field):
                        errors.append(f'spells.yml: «{s.get("name", "?")}», advance «{a.get("name", "?")}» has no «{field}»')
    nl = '\n'
    lineages = (LINEAGES or {}).get('lineages', [])
    known = {lin['name'] for lin in lineages}
    for p in SPELLS['practices']:
        if p.get('lineage') not in known:
            errors.append(f'spells.yml: practice «{p.get("name", "?")}» has lineage «{p.get("lineage")}», not a Lineage in lineages.yml')
    groups = [(lin, sorted((p for p in SPELLS['practices'] if p.get('lineage') == lin['name']), key=lambda p: sort_key(p['name'])))
              for lin in lineages]
    groups = [(lin, ps) for lin, ps in groups if ps]
    toc = '<br>\n'.join(f'<a href="#{lin["file"]}">{html.escape(lin["name"])}</a>: '
                        + ' · '.join(f'<a href="#{slug(p["name"])}">{html.escape(p["name"])}</a>' for p in ps)
                        for lin, ps in groups)
    casting, fields = SPELLS['casting'], SPELLS['fields']
    parts = ['<h2>Hechizos</h2>',
             f'<p>{render(SPELLS["intro"], where="spells.yml")} <span class="page">(pág. {page_ref(SPELLS, "spells.yml")})</span></p>',
             f'<p>{render(casting["text"], where="spells.yml")} <span class="page">(pág. {page_ref(casting, "spells.yml casting")})</span></p>',
             f'<p>{render(fields["text"], where="spells.yml")} <span class="page">(pág. {page_ref(fields, "spells.yml fields")})</span></p>',
             f'<p class="toc">{toc}</p>']
    files, used = {}, set()
    for lin, ps in groups:
        parts.append(f'<h3 id="{lin["file"]}">Prácticas de {html.escape(lin["title"][0].lower() + lin["title"][1:])}</h3>')
        for p in ps:
            rows = []
            for s in sorted(p['spells'], key=lambda s: sort_key(s['name'])):
                ident = slug(s['name'])
                if ident in used:
                    errors.append(f'spells.yml: «{s["name"]}» appears twice')
                used.add(ident)
                rows.append(spell_row(s, '', f'{s["name"]} ({p["name"]})', row_id=ident))
                files[f'hechizos/{ident}.html'] = spell_page(s, p)
            parts.append(f'''<h4 id="{slug(p["name"])}">{html.escape(p["name"])} <span class="page">(pág. {page_ref(p, p["name"])})</span></h4>
<div class="table-wrap"><table class="cards">
{SPELLS_HEAD}
<tbody>
{nl.join(rows)}
</tbody>
</table></div>''')
    files['hechizos.html'] = layout('Hechizos', nl.join(parts), 'spells')
    return files


def practice_link(name, base, where):
    """A Practice's name linked to its table in hechizos.html."""
    if name not in {p['name'] for p in (SPELLS or {}).get('practices', [])}:
        errors.append(f'{where}: «{name}» is not a Practice in data/spells.yml')
        return html.escape(name)
    return f'<a href="{base}hechizos.html#{slug(name)}">{html.escape(name)}</a>'


def lineage_nav(current, base):
    """The Lineage buttons at the top of linajes.html («Todos», current='') and of each Lineage's page (current=file)."""
    def button(href, label, here):
        return f'<a href="{base}{href}"{" aria-current=\"page\"" if here else ""}>{html.escape(label)}</a>'
    buttons = [button('linajes.html', 'Todos', not current)]
    buttons += [button(f'linajes/{lin["file"]}.html', lin['name'], lin['file'] == current) for lin in LINEAGES['lineages']]
    return f'<div class="lin-nav" role="navigation" aria-label="Linajes"><span>Linaje:</span>{"".join(buttons)}</div>'


def lineage_page(lin):
    """linajes/<file>.html: a Lineage's rules, Families and background."""
    nl = '\n'
    base = '../'
    where = lin['name']
    practices = ' · '.join(f'{practice_link(p["name"], base, where)} ({html.escape(p["theme"])})'
                           for p in lin.get('practices') or [])
    parts = ['<div class="with-lin-nav">', lineage_nav(lin['file'], base), f'<h2>{html.escape(lin["title"])}</h2>',
             f'<p>{render(lin["shorthand"], base, where)} <span class="page">(pág. {page_ref(lin, where)})</span></p>']
    facts = [f'<li><strong>Prácticas:</strong> {practices}</li>'] if practices else []
    if has_creation(lin):
        facts.append(f'<li><strong>Creación de personaje:</strong> <a href="{base}creacion.html?linaje={lin["file"]}">las '
                     f'opciones de los {html.escape(lin["name"])}, paso a paso</a></li>')
    if facts:
        parts.append(f'<ul class="facts">{"".join(facts)}</ul>')
    parts.append('<p class="toc"><a href="#reglas">Reglas</a> · <a href="#familias">Familias</a> · '
                 '<a href="#trasfondo">Trasfondo</a></p>')
    parts.append('<h3 id="reglas">Reglas</h3>')
    for r in lin['rules']:
        w = f'{where}: {r["title"]}'
        points = nl.join(f'<li>{render(p, base, w)}</li>' for p in r['points'])
        parts.append(f'<h4 id="{slug(r["title"])}">{html.escape(r["title"])} '
                     f'<span class="page">(pág. {page_ref(r, w)})</span></h4>\n<ul class="rules">\n{points}\n</ul>')
    parts.append(f'''<h3 id="familias">Familias</h3>
<p>{render(lin["families_intro"], base, where)}</p>
{families_table(lin, base)}''')
    lore = nl.join(f'<li>{render(b["text"], base, where)} <span class="page">(pág. {page_ref(b, f"{where}: lore")})</span></li>'
                   for b in lin['lore'])
    parts.append(f'<h3 id="trasfondo">Trasfondo</h3>\n<ul class="lore">\n{lore}\n</ul>')
    parts.append(f'<p><a href="{base}linajes.html">← Todos los Linajes</a></p>')
    parts.append('</div>')
    return layout(lin['title'], nl.join(parts), 'lineages', base)


def fam_attrs(*families):
    """The attributes that tag an element with its Families for the Family picker of creacion.html."""
    return f' class="fam" data-fam="{" ".join(slug(f["name"]) for f in families)}"'


def families_table(lin, base, ids=True, fam=False):
    """What resolves the Condena and the Herencia of each Senda Mayor: the Lineage, then its Families. fam: tag the
    Family rows for the Family picker (creacion.html)."""
    nl = '\n'
    where = lin['name']
    with_practices = any(f.get('practices') for f in lin['families'])
    label = html.escape(lin['urge_label'])

    def row(ident, name, note, entry, w, extra=''):
        cells = [f'<th scope="row">{name}<br><small>{note}</small></th>',
                 f'<td data-label="{label}">{render(entry["urge"], base, w)}</td>',
                 f'<td data-label="Herencia">{render(entry["inheritance"], base, w)}</td>']
        if with_practices:
            cells.append(f'<td data-label="Prácticas">'
                         f'{"<br>".join(practice_link(p, base, w) for p in entry.get("practices") or [])}</td>')
        cells.append(f'<td class="num" data-label="Pág.">{page_ref(entry, w)}</td>')
        id_attr = f' id="{ident}"' if ident and ids else ''
        return f'<tr{id_attr}{extra}>{"".join(cells)}</tr>'

    rows = [row('', 'Linaje', 'Si tu Senda Mayor es el Linaje', lin['lineage_path'], f'{where}: lineage_path')]
    for f in sorted(lin['families'], key=lambda f: sort_key(f['name'])):
        rows.append(row(slug(f['name']), html.escape(f['name']), render(f['who'], base, f['name']), f, f['name'],
                        fam_attrs(f) if fam else ''))
    practices_col = '<col class="c-family-practices">' if with_practices else ''
    practices_head = '<th>Prácticas</th>' if with_practices else ''
    return f'''<div class="table-wrap"><table class="cards">
<colgroup><col class="c-name"><col><col>{practices_col}<col class="c-page"></colgroup>
<thead><tr><th>Familia</th><th>{label}</th><th>Herencia</th>{practices_head}<th>Pág.</th></tr></thead>
<tbody>
{nl.join(rows)}
</tbody>
</table></div>'''


def lineages():
    for lin in LINEAGES['lineages']:
        n = lin.get('name', '?')
        for field in ('name', 'title', 'file', 'compacta', 'shorthand', 'curse', 'practices', 'rules', 'urge_label',
                      'families_intro', 'lineage_path', 'families', 'lore'):
            if not lin.get(field):
                errors.append(f'lineages.yml: «{n}» has no «{field}»')
        for r in lin.get('rules') or []:
            for field in ('title', 'compacta', 'points'):
                if not r.get(field):
                    errors.append(f'lineages.yml: «{n}», rule «{r.get("title", "?")}» has no «{field}»')
        for f in [lin.get('lineage_path') or {}] + (lin.get('families') or []):
            for field in ('urge', 'inheritance'):
                if not f.get(field):
                    errors.append(f'lineages.yml: «{n}», «{f.get("name", "lineage_path")}» has no «{field}»')
        for f in lin.get('families') or []:
            for field in ('name', 'who', 'compacta'):
                if not f.get(field):
                    errors.append(f'lineages.yml: «{n}», family «{f.get("name", "?")}» has no «{field}»')
    nl = '\n'
    rows, files = [], {}
    for lin in LINEAGES['lineages']:
        where = lin['name']
        practices = '<br>'.join(f'{practice_link(p["name"], "", where)} <small>({html.escape(p["theme"])})</small>'
                                for p in lin['practices'])
        rows.append(f'<tr id="{slug(lin["name"])}"><th scope="row"><a href="linajes/{lin["file"]}.html">'
                    f'{html.escape(lin["title"])}</a></th>'
                    f'<td data-label="Qué son">{render(lin["shorthand"], where=where)}</td>'
                    f'<td data-label="Condena">{render(lin["curse"], where=where)}</td>'
                    f'<td data-label="Prácticas">{practices}</td>'
                    f'<td class="num" data-label="Pág.">{page_ref(lin, where)}</td></tr>')
        files[f'linajes/{lin["file"]}.html'] = lineage_page(lin)
    body = f'''<div class="with-lin-nav">
{lineage_nav('', '')}
<h2>Linajes</h2>
<p>{render(LINEAGES["intro"], where="lineages.yml")} <span class="page">(pág. {page_ref(LINEAGES, "lineages.yml")})</span></p>
<div class="table-wrap"><table class="cards">
<colgroup><col class="c-name"><col><col><col class="c-practices"><col class="c-page"></colgroup>
<thead><tr><th>Linaje</th><th>Qué son</th><th>Condena</th><th>Prácticas</th><th>Pág.</th></tr></thead>
<tbody>
{nl.join(rows)}
</tbody>
</table></div>
</div>'''
    files['linajes.html'] = layout('Linajes', body, 'lineages')
    return files


# --- Character creation ----------------------------------------------------------------------------------------------

ATTRIBUTE_AREAS = ('Mental', 'Físico', 'Social')
CREATION_INSERTS = ('lineage_path_major', 'lineage_path_minor', 'torments', 'families_major', 'families_minor', 'roles',
                    'contacts', 'edges', 'inheritance', 'spells', 'motifs', 'traits')


def has_creation(lin):
    """Whether a Lineage has all the options its character creation page needs (see lineages.yml)."""
    path = lin.get('lineage_path') or {}
    return (CREATION is not None and bool(lin.get('torments')) and all(path.get(k) for k in ('skills', 'major', 'minor'))
            and all(all(f.get(k) for k in ('skills', 'major', 'minor', 'secret_spells', 'motifs'))
                    for f in lin.get('families') or []))


def spell_index():
    """Each spell by name, with its Practice."""
    return {s['name']: (s, p) for p in (SPELLS or {}).get('practices', []) for s in p.get('spells') or []}


def attributes_text(values, sep=', '):
    """[3, 0, 1] -> «Mental 3, Social 1»."""
    return sep.join(f'{area} {n}' for area, n in zip(ATTRIBUTE_AREAS, values) if n)


def attributes_html(values):
    """Attributes for a narrow table column: one per line, or in a row on phones (see style.css)."""
    sep = '<span class="attr-sep">, </span>'
    return f'<span class="attrs">{sep.join(f"<span>{a} {n}</span>" for a, n in zip(ATTRIBUTE_AREAS, values) if n)}</span>'


def skills_text(skills):
    """Skills in Spanish alphabetical order; a choice («X o Y») goes last, as in the book."""
    return ', '.join(html.escape(s) for s in sorted(skills, key=lambda s: (' o ' in s, sort_key(s))))


def check_path(entry, where, points=None, count=4):
    """A Path's Skills (names known, how many) and Attribute points ([Mental, Físico, Social], and their total)."""
    known = set(CREATION.get('skills') or [])
    names = entry.get('skills') or []
    if len(names) != count:
        errors.append(f'{where}: {len(names)} Path Skills (must be {count})')
    for name in names:
        for part in name.split(' o '):
            if part not in known:
                errors.append(f'{where}: «{part}» is not a Skill in character_creation.yml')
    for key, total in (points or {}).items():
        values = entry.get(key) or []
        if len(values) != 3 or not all(isinstance(v, int) for v in values) or sum(values) != total:
            errors.append(f'{where}: «{key}» must be three numbers [Mental, Físico, Social] adding up to {total}')


def check_creation():
    for field in ('compacta', 'intro', 'skills', 'steps', 'roles', 'own_role', 'contacts', 'contact_tags', 'edge_groups',
                  'traits'):
        if not CREATION.get(field):
            errors.append(f'character_creation.yml: no «{field}»')
    for st in CREATION.get('steps') or []:
        for field in ('id', 'title', 'compacta', 'points'):
            if not st.get(field):
                errors.append(f'character_creation.yml: step «{st.get("title", "?")}» has no «{field}»')
        for part in st.get('parts') or []:
            for field in ('id', 'title', 'points'):
                if not part.get(field):
                    errors.append(f'character_creation.yml: a part of step «{st.get("title", "?")}» has no «{field}»')
        for entry in [st, *(st.get('parts') or [])]:
            for ins in entry.get('insert') or []:
                if ins not in CREATION_INSERTS:
                    errors.append(f'character_creation.yml: «{entry.get("title", "?")}» inserts «{ins}» (one of {", ".join(CREATION_INSERTS)})')
            for pt in entry.get('points') or []:
                if isinstance(pt, dict) and (not pt.get('text') or not (pt.get('compacta') or pt.get('core'))):
                    errors.append(f'character_creation.yml: «{entry.get("title", "?")}» has a point without text or reference')
    for r in CREATION.get('roles') or []:
        for field in ('name', 'who', 'compacta', 'skills', 'attributes'):
            if not r.get(field):
                errors.append(f'character_creation.yml: role «{r.get("name", "?")}» has no «{field}»')
        check_path(r, f'character_creation.yml: role «{r.get("name", "?")}»', {'attributes': 4}, count=3)
    for g in CREATION.get('edge_groups') or []:
        for field in ('id', 'title', 'compacta', 'intro', 'edges'):
            if not g.get(field):
                errors.append(f'character_creation.yml: group «{g.get("title", "?")}» has no «{field}»')
        for e in g.get('edges') or []:
            for field in ('name', 'cost', 'compacta', 'effect'):
                if not e.get(field):
                    errors.append(f'character_creation.yml: Baza «{e.get("name", "?")}» has no «{field}»')
    for t in CREATION.get('traits') or []:
        for field in ('label', 'text', 'compacta'):
            if not t.get(field):
                errors.append(f'character_creation.yml: trait «{t.get("label", "?")}» has no «{field}»')
    check_flowchart()
    spells_by_name = spell_index()
    for lin in LINEAGES['lineages']:
        if not has_creation(lin):
            continue
        n = lin['name']
        check_path(lin['lineage_path'], f'lineages.yml: «{n}», lineage_path', {'major': 10, 'minor': 4})
        tor = lin['torments']
        if not tor.get('compacta') or not tor.get('list') or not all(t.get('name') and t.get('text') for t in tor['list']):
            errors.append(f'lineages.yml: «{n}», torments need compacta and a list of name and text')
        for f in lin['families']:
            w = f'lineages.yml: «{n}», family «{f["name"]}»'
            check_path(f, w, {'major': 10, 'minor': 4})
            if len(f['motifs']) != 3:
                errors.append(f'{w}: {len(f["motifs"])} motifs (must be 3)')
            for sp in f['secret_spells']:
                if sp not in spells_by_name:
                    errors.append(f'{w}: secret spell «{sp}» is not in spells.yml')


def check_flowchart():
    fc = CREATION.get('flowchart')
    if not fc:
        errors.append('character_creation.yml: no «flowchart»')
        return
    ids = {st.get('id') for st in CREATION.get('steps') or []}
    boxes = [fc.get('start') or {}] + list(fc.get('rest') or [])
    if not fc.get('question') or len(fc.get('branches') or []) != 2:
        errors.append('character_creation.yml: the flowchart needs a question and two branches')
    for br in fc.get('branches') or []:
        if not br.get('answer') or not br.get('boxes'):
            errors.append('character_creation.yml: a flowchart branch needs answer and boxes')
        boxes += [dict(b, needs_label=True) for b in br.get('boxes') or []]
    for b in boxes:
        w = f'character_creation.yml: flowchart box «{b.get("step")}»'
        if b.get('step') not in ids:
            errors.append(f'{w}: not a step id')
        if b.get('needs_label') and not b.get('label'):
            errors.append(f'{w}: a box in a branch needs a label')
        note = b.get('note')
        if not isinstance(note, list) or not note or not all(
                isinstance(it, str) or (isinstance(it, dict) and it.get('text') and it.get('to')) for it in note):
            errors.append(f'{w}: note must be a list of strings or {{text, to}}')


def flowchart_targets():
    """The page ids the flowchart links to: the steps and the «to» of the note items."""
    fc = CREATION['flowchart']
    boxes = [fc['start'], *fc['rest'], *(b for br in fc['branches'] for b in br['boxes'])]
    return {b.get('to') or b['step'] for b in boxes} | {it['to'] for b in boxes for it in b['note'] if isinstance(it, dict)}


def flowchart_html():
    """The steps as a chart (boxes and arrows drawn in CSS), with the fork for the Senda Mayor. Each box links to its
    step, and a note item with «to» to that part of the page."""
    nl = '\n'
    fc = CREATION['flowchart']
    number = {st['id']: (n, st['title']) for n, st in enumerate(CREATION['steps'], 1)}

    def item(it):
        if isinstance(it, str):
            return render(it, where='flowchart')
        return f'<a href="#{it["to"]}">{render(it["text"], where="flowchart")}</a>'

    def box(b):
        n, title = number[b['step']]
        return (f'<div class="flow-box"><strong><a href="#{b.get("to") or b["step"]}">{n}. {html.escape(b.get("label") or title)}</a></strong>'
                f'<small>{" · ".join(item(it) for it in b["note"])}</small></div>')

    arrow = '<div class="flow-arrow" aria-hidden="true"></div>'
    branches = []
    for br in fc['branches']:
        inner = f'\n{arrow}\n'.join(box(b) for b in br['boxes'])
        branches.append(f'<div class="flow-branch">\n<div class="flow-arrow flow-answer"><span>{html.escape(br["answer"])}</span></div>\n'
                        f'{inner}\n<div class="flow-stem" aria-hidden="true"></div>\n</div>')
    rest = f'\n{arrow}\n'.join(box(b) for b in fc['rest'])
    return f'''<figure class="flow">
{box(fc["start"])}
<div class="flow-stem flow-stem-short" aria-hidden="true"></div>
<div class="flow-question"><span>{html.escape(fc["question"])}</span></div>
<div class="flow-stem flow-stem-short" aria-hidden="true"></div>
<div class="flow-fork">
{nl.join(branches)}
</div>
{arrow}
{rest}
</figure>'''


def point_item(pt, base, where):
    if isinstance(pt, str):
        return f'<li>{render(pt, base, where)}</li>'
    return f'<li>{render(pt["text"], base, where)} <span class="page">(pág. {page_ref(pt, where)})</span></li>'


def creation_inserts(lin, base):
    """The HTML of each insert for one Lineage's page."""
    nl = '\n'
    where = lin['name']
    path = lin['lineage_path']
    spells_by_name = spell_index()

    def lineage_path(which):
        key, label = ('major', 'Mayor') if which == 'major' else ('minor', 'Menor')
        return (f'<h4 id="senda-de-linaje">Senda de Linaje de los {html.escape(lin["name"])} '
                f'<span class="page">(pág. {page_ref(path, f"{where}: lineage_path")})</span></h4>\n<ul class="facts">'
                f'<li><strong>Habilidades de Senda:</strong> {skills_text(path["skills"])} (elige tres)</li>'
                f'<li><strong>Atributos de Senda {label}:</strong> {attributes_text(path[key])}</li></ul>')

    def torments():
        tor = lin['torments']
        w = f'{where}: torments'
        rows = nl.join(f'<tr><th scope="row">{html.escape(t["name"])}</th><td>{render(t["text"], base, w)}</td></tr>'
                       for t in sorted(tor['list'], key=lambda t: sort_key(t['name'])))
        return f'''<h4 id="tormentos">Tormentos de Linaje <span class="page">(pág. {page_ref(tor, w)})</span></h4>
<div class="table-wrap"><table class="cards">
<colgroup><col class="c-name"><col></colgroup>
<thead><tr><th>Tormento</th><th>Qué te empuja a hacer</th></tr></thead>
<tbody>
{rows}
</tbody>
</table></div>'''

    def families(which):
        key, label = ('major', 'Senda Mayor') if which == 'major' else ('minor', 'Senda Menor')
        rows = []
        for f in sorted(lin['families'], key=lambda f: sort_key(f['name'])):
            w = f['name']
            secret = '<br>'.join(f'<a href="{base}hechizos/{slug(sp)}.html">{html.escape(sp)}</a>' for sp in f['secret_spells'])
            rows.append(f'<tr id="{slug(f["name"])}"{fam_attrs(f)}><th scope="row">{html.escape(f["name"])}</th>'
                        f'<td data-label="Habilidades">{skills_text(f["skills"])}</td>'
                        f'<td data-label="Atributos ({label})">{attributes_html(f[key])}</td>'
                        f'<td data-label="Hechizos secretos">{secret}</td>'
                        f'<td class="num" data-label="Pág.">{page_ref(f, w)}</td></tr>')
        return f'''<div class="table-wrap"><table class="cards">
<colgroup><col class="c-name"><col><col class="c-attrs"><col class="c-secret"><col class="c-page"></colgroup>
<thead><tr><th>Familia</th><th>Habilidades de Senda (elige tres)</th><th>Atributos ({label})</th><th>Hechizos secretos</th><th>Pág.</th></tr></thead>
<tbody>
{nl.join(rows)}
</tbody>
</table></div>'''

    def roles():
        rows = []
        for r in sorted(CREATION['roles'], key=lambda r: sort_key(r['name'])):
            w = f'role {r["name"]}'
            rows.append(f'<tr id="{slug(r["name"])}"><th scope="row">{html.escape(r["name"])}<br><small>{render(r["who"], base, w)}</small></th>'
                        f'<td data-label="Habilidades">{skills_text(r["skills"])}</td>'
                        f'<td data-label="Atributos">{attributes_text(r["attributes"])}</td>'
                        f'<td class="num" data-label="Pág.">{page_ref(r, w)}</td></tr>')
        own = CREATION['own_role']
        return f'''<div class="table-wrap"><table class="cards">
<colgroup><col class="c-name"><col><col class="c-role-attrs"><col class="c-page"></colgroup>
<thead><tr><th>Rol</th><th>Habilidades de Senda</th><th>Atributos de Senda</th><th>Pág.</th></tr></thead>
<tbody>
{nl.join(rows)}
</tbody>
</table></div>
<p>{render(own["text"], base, "own_role")} <span class="page">(pág. {page_ref(own, "own_role")})</span></p>'''

    def contacts():
        tags = nl.join(f'<li><em>{html.escape(t["name"])}</em>: {render(t["text"], base, "contact_tags")}</li>'
                       for t in sorted(CREATION['contact_tags'], key=lambda t: sort_key(t['name'])))
        page = page_ref(CREATION['contacts'], 'contacts')
        return (f'<h4 id="etiquetas-de-contacto">Etiquetas de contacto sugeridas <span class="page">(pág. {page})</span></h4>\n'
                f'<ul class="tags">\n{tags}\n</ul>')

    def edges():
        out = []
        for g in CREATION['edge_groups']:
            rows = []
            for e in sorted(g['edges'], key=lambda e: sort_key(e['name'])):
                w = f'Baza {e["name"]}'
                req = f'<br><small>Requisito: {render(e["requires"], base, w)}</small>' if e.get('requires') else ''
                rows.append(f'<tr id="{slug(e["name"])}"><th scope="row">{html.escape(e["name"])}{req}</th>'
                            f'<td class="num" data-label="Puntos">{html.escape(str(e["cost"]))}</td>'
                            f'<td data-label="Efecto">{render(e["effect"], base, w)}</td>'
                            f'<td class="num" data-label="Pág.">{page_ref(e, w)}</td></tr>')
            out.append(f'''<h4 id="{g["id"]}">{html.escape(g["title"])} <span class="page">(pág. {page_ref(g, g["title"])})</span></h4>
<p>{render(g["intro"], base, g["title"])}</p>
<div class="table-wrap"><table class="cards">
<colgroup><col class="c-name"><col class="c-cost"><col><col class="c-page"></colgroup>
<thead><tr><th>Baza</th><th>Puntos</th><th>Efecto</th><th>Pág.</th></tr></thead>
<tbody>
{nl.join(rows)}
</tbody>
</table></div>''')
        return nl.join(out)

    def inheritance():
        return f'<h4 id="herencia-y-condena">Herencia y Condena de cada Senda Mayor</h4>\n{families_table(lin, base, ids=False, fam=True)}'

    def spells():
        out = []
        # Hechiceros: each Family teaches three of the Lineage's Practices (Invocaciones)
        teachers = {}
        for f in lin['families']:
            for pr in f.get('practices', []):
                teachers.setdefault(pr, []).append(f)
        for p in lin['practices']:
            practice = next((x for x in SPELLS['practices'] if x['name'] == p['name']), None)
            if practice is None:
                continue   # lineages() reports it
            rows = nl.join(spell_row(s, base, f'{s["name"]} ({practice["name"]})')
                           for s in sorted(practice['spells'], key=lambda s: sort_key(s['name'])))
            taught = ''
            taught_by = sorted(teachers.get(p['name'], []), key=lambda f: sort_key(f['name']))
            names = [f['name'] for f in taught_by]
            if names:
                listed = ', '.join(names[:-1]) + ' y ' + names[-1] if len(names) > 1 else names[0]
                taught = f'\n<p><small>Familias que la enseñan: {html.escape(listed)}.</small></p>'
            block = f'''<h4 id="{slug(p["name"])}">Hechizos: {practice_link(p["name"], base, where)} <span class="page">(pág. {page_ref(practice, p["name"])})</span></h4>{taught}
<div class="table-wrap"><table class="cards">
{SPELLS_HEAD}
<tbody>
{rows}
</tbody>
</table></div>'''
            # an Invocación only some Families teach goes with them in the Family picker
            out.append(f'<div{fam_attrs(*taught_by)}>\n{block}\n</div>' if taught_by else block)
        secret = {}
        for f in lin['families']:
            for sp in f['secret_spells']:
                secret.setdefault(sp, []).append(f)
        rows = []
        for sp in sorted(secret, key=sort_key):
            if sp in spells_by_name:
                s, practice = spells_by_name[sp]
                fams = sorted(secret[sp], key=lambda f: sort_key(f['name']))
                rows.append(spell_row(s, base, f'{sp} (secret spell)', attrs=fam_attrs(*fams),
                                      note=html.escape(', '.join(f['name'] for f in fams))))
        out.append(f'''<h4 id="hechizos-secretos">Hechizos secretos de las Familias</h4>
<div class="table-wrap"><table class="cards">
{SPELLS_HEAD}
<tbody>
{nl.join(rows)}
</tbody>
</table></div>''')
        return nl.join(out)

    def motifs():
        rows = []
        for f in sorted(lin['families'], key=lambda f: sort_key(f['name'])):
            w = f'{f["name"]}: motifs'
            items = ''.join(f'<li>{render(m, base, w)}</li>' for m in f['motifs'])
            rows.append(f'<tr{fam_attrs(f)}><th scope="row">{html.escape(f["name"])}</th>'
                        f'<td data-label="Motivos"><ul class="motifs">{items}</ul></td>'
                        f'<td class="num" data-label="Pág.">{page_ref(f, w)}</td></tr>')
        return f'''<h4 id="motivos">Motivos</h4>
<div class="table-wrap"><table class="cards">
<colgroup><col class="c-name"><col><col class="c-page"></colgroup>
<thead><tr><th>Familia</th><th>Motivos (elige uno)</th><th>Pág.</th></tr></thead>
<tbody>
{nl.join(rows)}
</tbody>
</table></div>'''

    def traits():
        items = nl.join(f'<li><strong>{html.escape(t["label"])}:</strong> {render(t["text"], base, t["label"])} '
                        f'<span class="page">(pág. {page_ref(t, "trait " + t["label"])})</span></li>'
                        for t in CREATION['traits'])
        return f'<h4 id="rasgos-iniciales">Rasgos iniciales</h4>\n<ul class="facts">\n{items}\n</ul>'

    return {'lineage_path_major': lambda: lineage_path('major'), 'lineage_path_minor': lambda: lineage_path('minor'),
            'families_major': lambda: families('major'), 'families_minor': lambda: families('minor'),
            'torments': torments, 'roles': roles,
            'contacts': contacts, 'edges': edges, 'inheritance': inheritance, 'spells': spells, 'motifs': motifs,
            'traits': traits}


# Inserts that change with the Lineage: the id of the section that holds one block per Lineage. The common inserts
# that have no id of their own get a wrapper section (roles, bazas), so the flowchart can link to them.
LINEAGE_INSERTS = {'lineage_path_major': 'senda-de-linaje-mayor', 'lineage_path_minor': 'senda-de-linaje-menor',
                   'torments': 'tormentos', 'families_major': 'familias-mayor', 'families_minor': 'familias-menor',
                   'inheritance': 'herencia-y-condena', 'spells': 'hechizos', 'motifs': 'motivos'}
COMMON_WRAPPERS = {'roles': 'roles', 'edges': 'bazas'}
ID_ATTR = re.compile(r'(?<![\w-])id="([^"]+)"')


def creation():
    """creacion.html: the steps of character creation with every Lineage's options; static/creacion.js shows the
    chosen Lineage's (?linaje=<file>) and, if a Family is chosen too (&familia=<slug>), only that Family's rows
    (elements with class fam and data-fam). Without JavaScript all are shown, each under its Lineage's name."""
    check_creation()
    nl = '\n'
    lineages = [lin for lin in LINEAGES['lineages'] if has_creation(lin)]
    if not lineages:
        errors.append('character_creation.yml: no Lineage has its creation options in lineages.yml')
        return {}
    inserts = {lin['file']: creation_inserts(lin, '') for lin in lineages}
    common = inserts[lineages[0]['file']]
    none = '<p class="lin-none">Elige un <a href="#elige">Linaje</a> para ver aquí sus opciones.</p>'

    def per_lineage(ins):
        blocks = []
        for lin in lineages:
            f = lin['file']
            # the links go to the section; ids inside a block would repeat (one block per Lineage, Mayor and Menor)
            inner = re.sub(r' (?<![\w-])id="[^"]+"', '', inserts[f][ins]())
            blocks.append(f'<div class="lin" data-lin="{f}">\n<p class="lin-label">{html.escape(lin["title"])}</p>\n'
                          f'{inner}\n</div>')
        return f'<section id="{LINEAGE_INSERTS[ins]}" class="per-lineage">\n{none}\n{nl.join(blocks)}\n</section>'

    picker = ''.join(f'<a href="?linaje={lin["file"]}" data-lin-choice="{lin["file"]}">{html.escape(lin["name"])}</a>'
                     for lin in lineages)
    families = {lin['file']: sorted(lin['families'], key=lambda f: sort_key(f['name'])) for lin in lineages}
    all_slugs = [slug(f['name']) for fs in families.values() for f in fs]
    for dup in sorted({x for x in all_slugs if all_slugs.count(x) > 1}):
        errors.append(f'lineages.yml: two Families share the address name «{dup}» (the Family picker needs it unique)')
    fam_picker = nl.join(
        f'<div class="lin" data-lin="{file}"><div class="fam-row"><span>Familia:</span>'
        f'<a href="?linaje={file}" data-fam-choice="">Todas</a>'
        + ''.join(f'<a href="?linaje={file}&amp;familia={slug(f["name"])}" data-fam-choice="{slug(f["name"])}">'
                  f'{html.escape(f["name"])}</a>' for f in fs)
        + '</div></div>' for file, fs in families.items())
    # each Lineage's Family descriptions: all with «Todas», the chosen Family's otherwise (they are .fam)
    fam_cards = nl.join(
        f'<div class="lin" data-lin="{file}">\n'
        + nl.join(f'<p{fam_attrs(f)}><a href="linajes/{file}.html#{slug(f["name"])}">{html.escape(f["name"])}</a>: '
                  f'{render(f["who"], where=f["name"])} <span class="page">(pág. {page_ref(f, f["name"])})</span></p>'
                  for f in fs)
        + '\n</div>' for file, fs in families.items())
    intros = nl.join(f'<div class="lin" data-lin="{lin["file"]}"><p><a href="linajes/{lin["file"]}.html">'
                     f'{html.escape(lin["title"])}</a>: {render(lin["shorthand"], where=lin["name"])}</p></div>'
                     for lin in lineages)
    parts = ['<div class="creation">',
             '<h2>Creación de personaje</h2>',
             f'<p>{render(CREATION["intro"], where="character_creation.yml")} '
             f'<span class="page">(pág. {page_ref(CREATION, "character_creation.yml")})</span></p>',
             '<p>Elige tu Linaje para ver sus opciones en cada paso.</p>',
             f'<div class="lin-picker picker" id="elige" role="group" aria-label="Linaje"><span>Linaje:</span>{picker}</div>',
             f'<div class="lin-intro">\n{intros}\n</div>',
             f'<div class="fam-picker picker" role="group" aria-label="Familia">\n{fam_picker}\n</div>',
             f'<div class="fam-intro">\n{fam_cards}\n</div>',
             '<h3 id="pasos">Los pasos</h3>',
             flowchart_html()]
    def insert_html(ins):
        if ins in LINEAGE_INSERTS:
            return per_lineage(ins)
        if ins in COMMON_WRAPPERS:
            return f'<section id="{COMMON_WRAPPERS[ins]}">\n{common[ins]()}\n</section>'
        return common[ins]()

    for n, st in enumerate(CREATION['steps'], 1):
        w = f'step {st["title"]}'
        points = nl.join(point_item(pt, '', w) for pt in st['points'])
        parts.append(f'<h3 id="{st["id"]}">{n}. {html.escape(st["title"])} <span class="page">(pág. {page_ref(st, w)})</span></h3>\n'
                     f'<ul class="rules">\n{points}\n</ul>')
        parts.extend(insert_html(ins) for ins in st.get('insert') or [])
        for part in st.get('parts') or []:
            pw = f'part {part["title"]}'
            page = f' <span class="page">(pág. {page_ref(part, pw)})</span>' if part.get('compacta') or part.get('core') else ''
            points = nl.join(point_item(pt, '', pw) for pt in part['points'])
            parts.append(f'<h4 class="part" id="{part["id"]}">{html.escape(part["title"])}{page}</h4>\n'
                         f'<ul class="rules">\n{points}\n</ul>')
            # the inserts' own headings go one level down under a part's
            parts.extend(re.sub(r'<(/?)h4\b', r'<\1h5', insert_html(ins)) for ins in part.get('insert') or [])
    parts.append('</div>')
    body = nl.join(parts)
    ids = set(ID_ATTR.findall(body))
    for target in sorted(flowchart_targets() - ids):
        errors.append(f'character_creation.yml: the flowchart links to «#{target}», not an id on creacion.html')
    show = ',\n'.join(f'html[data-lin="{lin["file"]}"] .lin[data-lin="{lin["file"]}"]' for lin in lineages)
    hide_fam = ',\n'.join(f'html[data-fam="{x}"] .fam:not([data-fam~="{x}"])' for x in all_slugs)
    data = html.escape(json.dumps({file: [slug(f['name']) for f in fs] for file, fs in families.items()},
                                  ensure_ascii=False), quote=True)
    head = (f'<style>\n{show} {{ display: block; }}\n{hide_fam} {{ display: none; }}\n</style>\n'
            f'<script src="creacion.js?v={static_version("creacion.js")}" data-families="{data}"></script>')
    files = {'creacion.html': layout('Creación de personaje', body, 'chargen', head=head)}
    # the former per-Lineage pages (online on 2026-12-05) send to the single page
    for lin in lineages:
        target = f'../creacion.html?linaje={lin["file"]}'
        files[f'creacion/{lin["file"]}.html'] = f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={target}">
<link rel="canonical" href="{target}">
<title>Creación de personaje · {html.escape(SITE["title"])}</title>
</head>
<body>
<p>Esta página está ahora en <a href="{target}">Creación de personaje</a>.</p>
</body>
</html>
'''
    return files


# Each section id: (function returning its data, or None if there is none yet; function returning {file: html}).
BUILDERS = {
    'lineages': (lambda: LINEAGES, lineages),
    'chargen': (lambda: CREATION, creation),
    'status_effects': (lambda: STATUS, status_effects),
    'area_effects': (lambda: AREAS, area_effects),
    'tricks': (lambda: TRICKS, tricks),
    'dread_powers': (lambda: DREAD, dread_powers),
    'spells': (lambda: SPELLS, spells),
}


def main():
    files = dict(home())
    for ident, (data, build) in BUILDERS.items():
        if data() is not None:
            files.update(build())
    for name, content in files.items():
        dup = sorted({i for i in ID_ATTR.findall(content) if ID_ATTR.findall(content).count(i) > 1})
        if dup:
            errors.append(f'{name}: duplicate ids {", ".join(dup)}')
    if errors:
        for e in dict.fromkeys(errors):
            print('ERROR', e, file=sys.stderr)
        sys.exit(1)
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir()
    for name, content in files.items():
        target = OUTPUT / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding='utf-8')
    for asset in (ROOT / 'static').iterdir():
        shutil.copy2(asset, OUTPUT / asset.name)
    (OUTPUT / '.nojekyll').write_text('')
    print(f'{len(files)} pages → {OUTPUT.relative_to(ROOT)}/')


if __name__ == '__main__':
    main()
