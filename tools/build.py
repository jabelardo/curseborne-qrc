#!/usr/bin/env python3
"""Build the static site in docs/ from data/*.yml, data/pages.json and static/.

    python3 tools/build.py

Needs only PyYAML. docs/ is deleted and written from scratch: don't edit it by hand. If any data is incomplete (a
missing field, book reference, page, or status effect that a [[link]] points to), nothing is written and the problems are listed.
The data and the visible strings are Spanish; everything else is English.
"""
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
OUTPUT = ROOT / 'docs'
STATUS_GROUPS = ['Combate', 'Social', 'General']   # the Core's tags; General = no tag
GROUP_TITLES = {'General': 'Generales'}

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
TRICKS = load('tricks.yml')
DREAD = load('dread_powers.yml')
SPELLS = load('spells.yml')
LINEAGES = load('lineages.yml')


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


def layout(title, body, current='', base=''):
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
<link rel="stylesheet" href="{base}style.css">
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
        for t in e.get('types') or []:
            if t not in STATUS_GROUPS:
                errors.append(f'status_effects.yml: «{e["name"]}» has type «{t}» (must be one of {", ".join(STATUS_GROUPS)})')
    page = page_ref(STATUS, 'status_effects.yml')
    parts = ['<h2>Efectos de estado</h2>',
             f'<p>{render(STATUS["intro"], where="status_effects.yml")} <span class="page">(pág. {page})</span></p>']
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
        parts.append(f'''<h3>{GROUP_TITLES.get(group, group)}</h3>
<div class="table-wrap"><table class="cards">
<colgroup><col class="c-name"><col><col><col class="c-page"></colgroup>
<thead><tr><th>Efecto</th><th>Qué hace</th><th>Resolución</th><th>Pág.</th></tr></thead>
<tbody>
{nl.join(rows)}
</tbody>
</table></div>''')
    return {'estados.html': layout('Efectos de estado', nl.join(parts), 'status_effects')}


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
    practices = sorted(SPELLS['practices'], key=lambda p: sort_key(p['name']))
    toc = ' · '.join(f'<a href="#{slug(p["name"])}">{html.escape(p["name"])}</a>' for p in practices)
    casting, fields = SPELLS['casting'], SPELLS['fields']
    parts = ['<h2>Hechizos</h2>',
             f'<p>{render(SPELLS["intro"], where="spells.yml")} <span class="page">(pág. {page_ref(SPELLS, "spells.yml")})</span></p>',
             f'<p>{render(casting["text"], where="spells.yml")} <span class="page">(pág. {page_ref(casting, "spells.yml casting")})</span></p>',
             f'<p>{render(fields["text"], where="spells.yml")} <span class="page">(pág. {page_ref(fields, "spells.yml fields")})</span></p>',
             f'<p class="toc">{toc}</p>']
    files, used = {}, set()
    for p in practices:
        rows = []
        for s in sorted(p['spells'], key=lambda s: sort_key(s['name'])):
            ident = slug(s['name'])
            if ident in used:
                errors.append(f'spells.yml: «{s["name"]}» appears twice')
            used.add(ident)
            where = f'{s["name"]} ({p["name"]})'
            rows.append(f'<tr id="{ident}"><th scope="row"><a href="hechizos/{ident}.html">{html.escape(s["name"])}</a></th>'
                        f'<td data-label="Coste">{html.escape(short_cost(s["cost"]))}</td>'
                        f'<td data-label="Sintonías">{html.escape(s["attunements"])}</td>'
                        f'<td data-label="Efecto">{render(s["summary"], where=where)}</td>'
                        f'<td class="num" data-label="Pág.">{page_ref(s, where)}</td></tr>')
            files[f'hechizos/{ident}.html'] = spell_page(s, p)
        parts.append(f'''<h3 id="{slug(p["name"])}">{html.escape(p["name"])} <span class="page">(pág. {page_ref(p, p["name"])})</span></h3>
<p>Práctica de los {html.escape(p["lineage"])}.</p>
<div class="table-wrap"><table class="cards">
<colgroup><col class="c-name"><col class="c-spell-cost"><col class="c-att"><col><col class="c-page"></colgroup>
<thead><tr><th>Hechizo</th><th>Coste</th><th>Sintonías</th><th>Efecto</th><th>Pág.</th></tr></thead>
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


def lineage_page(lin):
    """linajes/<file>.html: a Lineage's rules, Families and background."""
    nl = '\n'
    base = '../'
    where = lin['name']
    practices = ' · '.join(f'{practice_link(p["name"], base, where)} ({html.escape(p["theme"])})'
                           for p in lin.get('practices') or [])
    parts = [f'<h2>{html.escape(lin["title"])}</h2>',
             f'<p>{render(lin["shorthand"], base, where)} <span class="page">(pág. {page_ref(lin, where)})</span></p>']
    if practices:
        parts.append(f'<ul class="facts"><li><strong>Prácticas:</strong> {practices}</li></ul>')
    parts.append('<p class="toc"><a href="#reglas">Reglas</a> · <a href="#familias">Familias</a> · '
                 '<a href="#trasfondo">Trasfondo</a></p>')
    parts.append('<h3 id="reglas">Reglas</h3>')
    for r in lin['rules']:
        w = f'{where}: {r["title"]}'
        points = nl.join(f'<li>{render(p, base, w)}</li>' for p in r['points'])
        parts.append(f'<h4 id="{slug(r["title"])}">{html.escape(r["title"])} '
                     f'<span class="page">(pág. {page_ref(r, w)})</span></h4>\n<ul class="rules">\n{points}\n</ul>')
    with_practices = any(f.get('practices') for f in lin['families'])
    label = html.escape(lin['urge_label'])

    def row(ident, name, note, entry, w):
        cells = [f'<th scope="row">{name}<br><small>{note}</small></th>',
                 f'<td data-label="{label}">{render(entry["urge"], base, w)}</td>',
                 f'<td data-label="Herencia">{render(entry["inheritance"], base, w)}</td>']
        if with_practices:
            cells.append(f'<td data-label="Prácticas">'
                         f'{"<br>".join(practice_link(p, base, w) for p in entry.get("practices") or [])}</td>')
        cells.append(f'<td class="num" data-label="Pág.">{page_ref(entry, w)}</td>')
        id_attr = f' id="{ident}"' if ident else ''
        return f'<tr{id_attr}>{"".join(cells)}</tr>'

    rows = [row('', 'Linaje', 'Si tu Senda Mayor es el Linaje', lin['lineage_path'], f'{where}: lineage_path')]
    for f in sorted(lin['families'], key=lambda f: sort_key(f['name'])):
        rows.append(row(slug(f['name']), html.escape(f['name']), render(f['who'], base, f['name']), f, f['name']))
    practices_col = '<col class="c-family-practices">' if with_practices else ''
    practices_head = '<th>Prácticas</th>' if with_practices else ''
    parts.append(f'''<h3 id="familias">Familias</h3>
<p>{render(lin["families_intro"], base, where)}</p>
<div class="table-wrap"><table class="cards">
<colgroup><col class="c-name"><col><col>{practices_col}<col class="c-page"></colgroup>
<thead><tr><th>Familia</th><th>{label}</th><th>Herencia</th>{practices_head}<th>Pág.</th></tr></thead>
<tbody>
{nl.join(rows)}
</tbody>
</table></div>''')
    lore = nl.join(f'<li>{render(b["text"], base, where)} <span class="page">(pág. {page_ref(b, f"{where}: lore")})</span></li>'
                   for b in lin['lore'])
    parts.append(f'<h3 id="trasfondo">Trasfondo</h3>\n<ul class="lore">\n{lore}\n</ul>')
    parts.append(f'<p><a href="{base}linajes.html">← Todos los Linajes</a></p>')
    return layout(lin['title'], nl.join(parts), 'lineages', base)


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
    body = f'''<h2>Linajes</h2>
<p>{render(LINEAGES["intro"], where="lineages.yml")} <span class="page">(pág. {page_ref(LINEAGES, "lineages.yml")})</span></p>
<div class="table-wrap"><table class="cards">
<colgroup><col class="c-name"><col><col><col class="c-practices"><col class="c-page"></colgroup>
<thead><tr><th>Linaje</th><th>Qué son</th><th>Condena</th><th>Prácticas</th><th>Pág.</th></tr></thead>
<tbody>
{nl.join(rows)}
</tbody>
</table></div>'''
    files['linajes.html'] = layout('Linajes', body, 'lineages')
    return files


# Each section id: (function returning its data, or None if there is none yet; function returning {file: html}).
BUILDERS = {
    'lineages': (lambda: LINEAGES, lineages),
    'status_effects': (lambda: STATUS, status_effects),
    'tricks': (lambda: TRICKS, tricks),
    'dread_powers': (lambda: DREAD, dread_powers),
    'spells': (lambda: SPELLS, spells),
}


def main():
    files = dict(home())
    for ident, (data, build) in BUILDERS.items():
        if data() is not None:
            files.update(build())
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
