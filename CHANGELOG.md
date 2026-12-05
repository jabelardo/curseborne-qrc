# Changelog

## Unreleased

- Section **Trucos** (`trucos.html`): the 69 Tricks of the Compacta's appendix «Trucos» in its 12 groups (the
  English site has 8: this adds Etiquetas de Armas, Dados de Maldición, Hechizos and Adversarios, and the
  appendix's Baluarte, Avanzar, Esperar, Defensa Ágil and Aflojar el Golpe), plus three Compacta Tricks the appendix
  leaves out, from ch. 4: Espécimen Perfecto, Confundir and Tambalear. Pages point to the appendix (those three to
  ch. 4); the weapon tags of Romper Hueso, Electrocutar, Fragmentar and Ensartar come from ch. 4, since the appendix
  doesn't name them. Desarmar is one Trick, as in the book (the English site splits it in two). The grapple Tricks
  are listed under Establecer Agarre.
- `tools/pages.py`: references `text:phrase@label` (first page with the phrase from the label's page on).
- **Written by Claude** (to review): the effects, group introductions, page introduction and appendix note in
  `data/tricks.yml`.

- First version: site builder (`tools/build.py`), Core page lookup (`tools/pages.py`), our own stylesheet (dark
  theme; on phones each table row becomes a card), home page and the pilot section **Efectos de estado**: the 36
  status effects of the Edición Compacta (the Core's 34 plus Hueso Roto and Empalado), grouped as Combate, Social
  and Generales.
- Page references point to the Edición Compacta, or to the Core marked «LR» when the Compacta lacks the rule
  (`tools/pages.py` reads both PDFs). The summaries follow the Compacta's wording: Agarrado (no Defense Tricks),
  Herida Agravada («adversario»), «1 herida», «+1 a la dificultad».
- **Written by Claude** (to review): the summaries and resolutions in `data/status_effects.yml`, that page's
  introduction, and the site texts in `data/site.yml` (title, subtitle, welcome text, which explains the «LR» pages). The footer is Jose's: «Resumen
  no oficial hecho por aficionados; no sustituye al Libro de Reglas.»
