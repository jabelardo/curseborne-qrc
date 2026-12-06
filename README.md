# Curseborne rules summary (Spanish)

An unofficial quick reference for the *Curseborne* rules in Spanish, *Resumen de reglas de Curseborne*: status
effects, area effects, Tricks, spells, Dread Powers, Lineages and character creation. It is published with GitHub Pages from
`docs/`.

Each entry is a summary written from our Spanish editions of *Curseborne*, using their terms. Page numbers refer to
the *Edición Compacta* when it has the rule; otherwise to the Core rulebook (*Libro de Reglas*), shown as «LR 201». The structure follows the English fan site
[Curseborne Rules Summary](https://spandexandy.net/curseborne/index.php); its text is not translated.

## Layout

| Path | What it is |
|---|---|
| `data/site.yml` | Title, menu, welcome text and footer. |
| `data/status_effects.yml` | Status effects. |
| `data/area_effects.yml` | Area effects, by Complication (Compacta, ch. 4, «Áreas y efectos de área»). |
| `data/tricks.yml` | Tricks, by group (from the Compacta's appendix «Trucos»). |
| `data/dread_powers.yml` | Dread Powers: Acciones and Reacciones (Compacta, ch. 6). |
| `data/spells.yml` | Spells by Practice, with their advances (Compacta, ch. 5). `hechizos.html` groups the Practices by Lineage, in `lineages.yml` order. Each spell also gets its own page, `hechizos/<slug>.html`. |
| `data/lineages.yml` | The five Lineages (Compacta, ch. 2): the index `linajes.html` and one page per Lineage, `linajes/<file>.html`, with its rules, Families and background, plus each Lineage's character creation options (Path Skills and Attributes, Torments, secret spells, Motivos). |
| `data/character_creation.yml` | Character creation (Compacta, ch. 3): the steps (Linaje and Familia split by Senda Mayor and Menor), Roles, contact tags, Bazas, starting traits and the chart of the steps. Builds `creacion.html`: the chart and the steps with the options of every Lineage whose options are in `lineages.yml`; `static/creacion.js` shows the chosen one and, if a Family is chosen too, only that Family's rows (`creacion.html?linaje=<file>&familia=<slug>`). `creacion/<file>.html` only redirect there (the former per-Lineage pages). |
| `data/pages.json` | The page of each book reference (`compacta`, `core`). Written by `tools/pages.py`. |
| `static/` | Stylesheet and `creacion.js` (the Lineage and Family pickers of «Creación de personaje»), copied as is. |
| `tools/pages.py` | Finds the page of each book reference in `data/*.yml` in that book's PDF. |
| `tools/build.py` | Builds `docs/` from `data/` and `static/`. |
| `docs/` | The built site. Don't edit it: `build.py` deletes and rewrites it. |
| `original/` | Local copy of the English site, for reference only. Git-ignored, never published. |

## Building

```sh
../curseborne-es/.venv/bin/python tools/pages.py   # when references or the books change
python3 tools/build.py
```

- `build.py` needs Python 3 with PyYAML. If a field, a reference, a page or the status effect a link points to is
  missing, it writes nothing and lists the problems.
- `pages.py` also needs PyMuPDF and the two PDFs from `../curseborne-es/dist/` (or `--compacta PDF`, `--core PDF`).
  Each entry has a `compacta` reference (a Compacta label such as `A-CMP-0212`) and/or a `core` one (a Core label
  such as `c4-ES-03551`); either can be `text:phrase`, a phrase found on exactly one page of that book, or
  `text:phrase@label`, the first page with the phrase from that label's page on (the Tricks use it: their names also
  appear in the chapters, so each search starts at its group heading in the appendix). The page shown is the
  Compacta's when there is one.

## Markup in `data/` texts

- `[[Aturdido]]` links a status effect and shows its card on hover or tap. `[[Aturdido|aturdida]]` changes the
  visible text.
- `*italics*`, `**bold**`, `[text](https://…)`.

## Publishing

GitHub Pages: *Settings → Pages → Deploy from a branch*, branch `main`, folder `/docs`.
