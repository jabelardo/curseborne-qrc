# AGENTS.md – guide for AI agents working in this repository

Jose (owner, Spanish translator of *Curseborne*) writes to you in English. **Only Curseborne-specific things are in
Spanish** (Jose, 2026-12-05): the summaries, Curseborne's terms and tags, the site's visible text and its page
addresses (`estados.html`). Everything else is English: folder and file names, code identifiers, comments, data keys,
CSS names, README, CHANGELOG and this file.

## What this is

A static quick-reference site for the *Curseborne* rules in Spanish, published with GitHub Pages from `docs/`. It
follows the structure of the English fan site *Curseborne Rules Summary* (spandexandy.net/curseborne), a local copy of
which is in `original/` (git-ignored: **never commit or publish it**).

## Rules (from Jose)

1. **The content comes from our own Spanish books, not from the English site.** Each entry is a summary written from
   the Spanish text of the book its page points to (`../curseborne-es/books/compacta/capitulos/*.typ` or
   `../curseborne-es/books/core/capitulos/*.typ`), with that book's terms and the glossary's decisions
   (`../curseborne-es/translation/glossary/curseborne_glossary.tsv`: «herida» lowercase, «+1 a la dificultad»…). The
   English site only shows which entries exist, which fields they have and how short the summaries are. Never
   translate its wording.
2. **References go to the Edición Compacta in preference to the Core** (Jose, 2026-12-05), never to the English
   books. Give each entry a `compacta` reference (a label such as `A-CMP-xxxx`, or `text:phrase@label`) when the
   Compacta has the rule, and a `core` one (`cN-ES-xxxxx`) when the Compacta lacks it (the status effects carry both);
   the page shown is the Compacta's, or the Core's marked «LR». Compacta-only entries (e.g. the status effects Hueso
   Roto and Empalado) are included. Run `tools/pages.py` after adding references.
3. **Random Liminality is left out** for now (its tables only exist on the English site's server).
4. Every summary is text written by Claude: list new or changed ones in `CHANGELOG.md` so Jose can review them.
5. Lists keep Spanish alphabetical order. Exception: a Trick with `under` (the grapple Tricks) follows the Trick
   it depends on.
6. `docs/` is generated: edit `data/`, `static/` or `tools/`, then run `python3 tools/build.py`.
7. Don't create the GitHub repository (Jose does it) and commit or push only when he asks.

## Adding a section

Follow the English site's section, find each entry in the Core ES `.typ` (its heading labels give the `compacta` and `core` references), write
`data/<section>.yml`, add a builder to `BUILDERS` in `build.py`, run `pages.py` and `build.py`, and look
at the pages (desktop and phone width) before saying it's done. Pilot first, approved by Jose, then the rest.
