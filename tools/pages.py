#!/usr/bin/env python3
"""Find the page of every book reference in data/*.yml and save them to data/pages.json.

References are the values of the `compacta` keys (Edición Compacta) and `core` keys (Core rulebook). Each is a label
of that book (e.g. A-CMP-0212, c4-ES-03551: a named destination in its PDF), «text:phrase», a phrase found on
exactly one page of that PDF, or «text:phrase@label», the first page with the phrase from that label's page on (for
phrases that also appear earlier in the book, such as the Tricks the Compacta's appendix collects). The number saved
is the printed page number (the PDF's page label), the one a reader of the book sees.

Needs PyYAML and PyMuPDF (pymupdf). The curseborne-es environment has both:

    ../curseborne-es/.venv/bin/python tools/pages.py [--compacta PDF] [--core PDF]
"""
import argparse
import json
import re
import sys
from pathlib import Path

import pymupdf
import yaml

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT.parent / 'curseborne-es' / 'dist'
BOOKS = {   # data key → default PDF
    'compacta': DIST / 'Curseborne_Edicion_Compacta_ES.pdf',
    'core': DIST / 'Curseborne_Libro_de_Reglas_ES.pdf',
}
OUTPUT = ROOT / 'data' / 'pages.json'


def collect_refs(obj, found):
    """Collect every value of a book key (`compacta`, `core`), at any depth, into found[book]."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key in BOOKS and isinstance(value, str):
                found[key].add(value)
            else:
                collect_refs(value, found)
    elif isinstance(obj, list):
        for value in obj:
            collect_refs(value, found)
    return found


def resolve(pdf, refs, errors):
    """Printed page of each reference in one book's PDF."""
    book = pymupdf.open(pdf)
    names = book.resolve_names()

    def printed(index):
        return int(book[index].get_label() or index + 1)

    texts = None
    pages = {}
    for ref in sorted(refs):
        if ref.startswith('text:'):
            phrase, _, after = ref[len('text:'):].partition('@')
            phrase = re.sub(r'\s+', ' ', phrase).strip()
            if texts is None:
                texts = [re.sub(r'\s+', ' ', p.get_text()) for p in book]
            if after:
                if after not in names:
                    errors.append(f'{pdf.name}: {ref}: no such destination «{after}»')
                    continue
                hits = [i for i in range(names[after]['page'], len(texts)) if phrase in texts[i]][:1]
                if not hits:
                    errors.append(f'{pdf.name}: {ref}: not found from page {printed(names[after]["page"])} on')
                    continue
            else:
                hits = [i for i, t in enumerate(texts) if phrase in t]
                if len(hits) != 1:
                    errors.append(f'{pdf.name}: {ref}: found on {len(hits)} pages {[printed(i) for i in hits][:10]}, must be one')
                    continue
            pages[ref] = printed(hits[0])
        elif ref in names:
            pages[ref] = printed(names[ref]['page'])
        else:
            errors.append(f'{pdf.name}: {ref}: no such destination (does the label exist in the book\'s .typ?)')
    return pages


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    for book, pdf in BOOKS.items():
        ap.add_argument(f'--{book}', type=Path, default=pdf, help=f'PDF of that book (default {pdf})')
    args = ap.parse_args()

    refs = {book: set() for book in BOOKS}
    for path in sorted((ROOT / 'data').glob('*.yml')):
        collect_refs(yaml.safe_load(path.read_text(encoding='utf-8')), refs)

    errors = []
    pages = {book: resolve(getattr(args, book), refs[book], errors) for book in BOOKS if refs[book]}
    for e in errors:
        print('ERROR', e, file=sys.stderr)
    if errors:
        sys.exit(1)
    previous = json.loads(OUTPUT.read_text(encoding='utf-8')) if OUTPUT.exists() else {}
    OUTPUT.write_text(json.dumps(pages, ensure_ascii=False, indent=1, sort_keys=True) + '\n', encoding='utf-8')
    for book, found in pages.items():
        changed = sum(1 for k in found if previous.get(book, {}).get(k) != found[k])
        print(f'{book}: {len(found)} references, {changed} new or changed')
    print(f'→ {OUTPUT.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
