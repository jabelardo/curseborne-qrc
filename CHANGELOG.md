# Changelog

## Unreleased

- Section **Linajes** (`linajes.html`): the five Lineages of the Compacta's ch. 2, as on the English site. The index
  has one row per Lineage: what they are, their Condena and their Practices, linked to `hechizos.html`. Each Lineage
  has its own page (`linajes/<file>.html`) with three parts:
  - **Reglas:** the book's «Sistemas» subsections, then «Condena». The English site gives the Condena for only three
    Lineages.
  - **Familias:** a table of what resolves the Condena with each Major Path (Pulsión, Hambre, Exilio, Impulso or
    Sacrificio) and its Herencia, with a first row for the Lineage itself as Senda Mayor. The Hechiceros' table also
    lists each Family's Practices.
  - **Trasfondo:** short background notes from the Compacta and the Core («LR»).
  Each Lineage's Senda, Hechizos Secretos, Motivos and Tormentos are left for «Creación de personaje», as on the
  English site. The welcome text now says the site has «un mínimo de ambientación».
- Checked against the Core (ch. 2 and the Family pages). The rules agree except for the following, where the site
  follows the Compacta:
  - **Hambrientos:** the Complicación by Entramado was «8-20 Mayor» in the Core (as in the English Core) and «8-10» in
    the Compacta; Entramado goes from 1 to 10, so Jose had the Core fixed (core-v1.5). Hambre Maldita's last sentence (the victim always gains a negative status effect) is only in the
    Compacta.
  - **Proscritos:** the Guardianes de la Vid Rota give sanctuary to «una persona, un grupo de personas o un animal»
    in the Compacta, but to «una persona o animal» in the Core.
  - **Primordiales:**
    - Transforming without crying out takes «una acción de Aguante o de Resolución, o 1 dado de maldición
      adicional» in the Compacta; the Core allows only the die.
    - The narrative-resolution box lets a Primordial's Criatura have its own impulse in the Compacta; the Core ties
      the impulse to the Family.
  - **Hechiceros:** the Core adds a sentence to the Liberados' Herencia (witnesses forget you) and a limiting example
    to the Archivistas'.
  - **Family urges:** the Family pages give the «Pulsión/Hambre/Exilio/Impulso/Sacrificio de Familia» line only in the
    Compacta; the Core lists them in the Condena section.
- **Written by Claude** (to review): every text in `data/lineages.yml`, which includes the index introduction, each
  Lineage's description, Condena line and Practice themes, the rules, the Families' descriptions, urges and
  inheritances, and the background notes.

- Section **Hechizos** (`hechizos.html`): the Compacta's 95 Fundamental spells (ch. 5, «Prácticas de Linaje») in
  their 19 Practices, as on the English site: one table per Practice (cost, attunements, effect, page) and one page
  per spell (`hechizos/<slug>.html`) with its advances, each with the Entramado it requires. The page also explains
  Practices, casting and how to read a spell. Rituals are left out, as on the English site.
- Checked against the Core (ch. 6): the same 95 spells, costs, attunements and advances. The differences found were
  fixed in the books (compacta-v1.5, core-v1.4) and the site follows them: Infundir Terror and Saboteador Social
  without «Ruina» and Olor a Peligro with «Hambriento» in the Compacta, Voz Arcóntica with «Hambriento» in both, and
  Grifo de Poder's advance «Lap it Up», now «Relamerse» in both (Jose; it was «A Lengüetazos» in the Compacta and
  «Disfrutar» in the Core).
- **Written by Claude** (to review): the summaries and advance effects, and the page texts (introduction, casting,
  how to read a spell) in `data/spells.yml`.

- Section **Poderes Temibles** (`poderes-temibles.html`): the Compacta's 47 Dread Powers (ch. 6), 17 Acciones and
  30 Reacciones. The English site has 45: this adds Nepente and Morfina. Each row shows the book's Requisito and
  Heridas lines under the name and its Tipo line in a column; Morfina's Tipo is shortened to fit. The page also
  explains the fields and summarises the box «Poderes Temibles como dados de maldición». Checked against the Core
  (ch. 8): same rules for the 45 powers both books have; every entry carries its Core reference too.
- **Written by Claude** (to review): the effects, page and group introductions, field explanation and box summary
  in `data/dread_powers.yml`.
- The Core is always checked as a secondary source (Jose, `AGENTS.md` rule 3). **Trucos** checked against it: every
  Trick the Core has now carries its Core reference (66 of 72 entries; the Core lacks the weapon tags of Romper
  Hueso, Electrocutar, Fragmentar, Ensartar, Confundir and Tambalear). The Core agrees with the Compacta's ch. 4
  where the appendix shortens a rule, so Asistir, Onda expansiva, Complicar, Resistir and Distracción take the
  missing details from it. Distracción applies to all the target's attacks, as in ch. 4 and the Core (Jose: the
  English Compact's appendix limit to ranged and Atletismo attacks is an erratum; fixed in compacta-v1.4).
- **Aullido Terrible** follows the corrected books (compacta-v1.4, core-v1.3): Terrors, Nightmares and Shattered
  Spaces inflict Mareado *or* Aterrorizado, as in the English, not both.
- **Written by Claude** (to review): the changed summaries of Asistir, Complicar, Onda expansiva, Distracción and
  Resistir in `data/tricks.yml`.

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
