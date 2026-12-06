# Changelog

## Unreleased

- **Efectos de área:** a new page, `areas.html`, after «Efectos de estado» in the menu, with the 22 area effects of
  the Compacta's «Áreas y efectos de área» (Core checked as a secondary source). Like «Efectos de estado»: an intro,
  quick links and one table per Complication (Menor · Moderada · Mayor) in alphabetical order, with «Qué hace» (a
  short intro, the actions the Complication applies to, and who is exempt), «Si no se paga» (with the alternate
  influence or investigation consequence) and the page. En llamas sits under Menor, where it starts. Each intro
  summarises the sentence that opens the entry in the Core (the Compacta cut it). Data in `data/area_effects.yml`.
- **Efectos de estado:** every summary starts with a short intro before a colon («Infección mística o biológica: …»),
  which the Foundry compendium uses as the tooltip; `build.py` refuses a status or area summary without one. New
  intros for Agarrado, Empalado, Favor Inesperado, Fuera de Combate, Hueso Roto, Inmovilizado and Inspirado;
  Abatido, Ardiendo, Ralentizado, Revitalizado, Sangrando and Sereno had theirs before a semicolon.
- **Efectos de estado, rules that were missing** (the summaries become the Foundry descriptions): Agarrado's
  *Inmovilizar* frees the grappler and leaves the opponent [[Inmovilizado]], and *Lanzar persona* throws in any
  direction; Toxina de Acción Rápida says how poison is given (an attack, or food or drink with a Latrocinio action
  opposed to the target's to notice); Privado's consequence is the Guía Narrativo's choice; Hueso Roto lists its
  consequence as the book does («sufre 1 herida, grita de dolor y obtiene Agonía, o abandona…»), instead of joining
  the herida and Agonía into one option.
- **Written by Claude** (to review): the area effects' intro and 22 summaries; the menu entry «Efectos de área»; the
  label «Excepto» and the subheads «En influencia» and «En investigación»; the 13 status intros and the four
  status changes above.
- **Compacta and Core differ** (both follow their English book): the Core's intro has two more paragraphs (an Area
  can have several area effects at once; some are temporary, or can be added or removed by magic), and each Core
  entry opens with a description of the Area. Neither book says which actions Sobreestimulante's Complication
  applies to, nor Sumergida's: the summaries say what the books say. The Core said «daño» without a number in five
  consequences and «no compren» in Inundación's: fixed in Core v1.6.

- **Fresh styles after each change:** pages ask for `style.css` and `creacion.js` with a version tag
  (`style.css?v=…`, a hash of the file) that changes when the file does, so browsers don't keep showing the previous
  stylesheet for the 10 minutes GitHub Pages lets them cache it.

- **Linajes:** a row of buttons at the top of `linajes.html` and of each Lineage's page, like the Lineage row of
  «Creación de personaje»: «Todos» goes to `linajes.html`, each Lineage to its page, and the current page's button is
  marked. It sticks under the menu while the page scrolls; on a narrow screen it scrolls sideways and shows the
  current button. They are plain links, so they work without JavaScript.
- **Written by Claude** (to review): the button «Todos».

- **Menu:** the menu row stays at the top of the screen while the page scrolls (the site title above it scrolls
  away). It is one row; on a narrow screen it scrolls sideways and shows the current page's link. The rows that stick
  on «Creación de personaje» now stick under it, and jumps to a table or a row land below it.

- **Efectos de estado:** quick links under the intro to the three tables (Combate · Social · Generales), like the
  ones on Trucos.
- **Hechizos:** the Practices are grouped by Lineage, in the order of the Linajes page (Muertos, Hambrientos,
  Proscritos, Primordiales, Hechiceros), each Lineage's Practices in alphabetical order under its heading. The quick
  links are one line per Lineage with its Practices. The Practices keep their addresses (`hechizos.html#caos`), and
  each Lineage has one too (`hechizos.html#proscritos`). The builder refuses a Practice whose Lineage is not in
  `lineages.yml`.
  The line «Práctica de los …» under each Practice is gone (the Lineage heading says it).
- **Written by Claude** (to review): the Lineage headings on Hechizos, «Prácticas de los Muertos» and so on.

- **Creación de personaje:** the picker area is two separate parts: the Lineage buttons with the Lineage's
  description under them, then the Family buttons with the Family descriptions under them. With «Todas» every
  Family of the chosen Lineage is described, one line each; choosing a Family leaves only its line. Each row of
  buttons sticks to the top on its own (the Family row right under the Lineage row) and gets a thin line under it
  only while it sticks. The Family row and descriptions appear once a Lineage is chosen; without JavaScript they are
  left out, since the step 3 tables list the same Families.

- **Creación de personaje:** steps 2 and 3 are split by Senda. «2. Linaje» keeps what applies either way (decide which
  Path is the Senda Mayor, Attributes at 1), then «Linaje: Senda Mayor» (6 Skill points, at least 1 in each, 10
  Attribute points, the Lineage's Mayor Attributes), «Linaje: Senda Menor» (3 and 4, its Menor Attributes) and
  «Tormento de Linaje» (the same either way). «3. Familia» likewise: «Familia: Senda Mayor» and «Familia: Senda
  Menor», each with a Families table showing only its own Attributes column. The chart's branch boxes link to these
  sections, and their notes to the split tables. The steps' data gain `parts`.
- **Written by Claude** (to review): the split points in `data/character_creation.yml` (from the former ones) and the
  new lines «La Herencia y la Condena del Linaje son las tuyas (paso 6).» and «… de la Familia …».

- **Creación de personaje:** a second row of buttons under the Lineage picker lists the chosen Lineage's Families,
  plus «Todas». Choosing a Family leaves only its rows in the Familias, Herencia y Condena (with the Lineage's row,
  since either can be the Senda Mayor) and Motivos tables, only its secret spells and, for the Hechiceros, only its
  three Invocaciones; the Family's one-line description shows under the Lineage's, linked to its row on the Lineage
  page. The choice is in the address (`creacion.html?linaje=muertos&familia=furias`); each Lineage remembers its last
  Family, and a Family of another Lineage in the address is ignored. On phones each row scrolls sideways to show the
  chosen button. The builder refuses two Families with the same address name.
- **Written by Claude** (to review): the label «Familia:» and the button «Todas».

- **Creación de personaje** is now one page (`creacion.html`) instead of five that repeated the same steps, Roles,
  contact tags, Bazas and starting traits: a Lineage picker (sticky at the top) shows that Lineage's options in each
  step (Senda de Linaje, Tormentos, Familias, Herencia y Condena, Hechizos, Motivos). The choice is in the address
  (`creacion.html?linaje=muertos`, which the Lineage pages link to) and is remembered between visits; before any
  choice, the five Lineages are listed under the picker. Without JavaScript the page shows every Lineage's options,
  each under its name. The former pages `creacion/<file>.html` redirect to the new address. Every box of the chart
  links to its step, and its notes to the tables they talk about (Senda de Linaje, Tormentos, Familias, Roles,
  contact tags, Bazas, Herencia y Condena, Hechizos, Motivos, starting traits). The builder now refuses duplicate ids
  on any page and chart links to ids the page lacks.
- **Written by Claude** (to review): «Elige un Linaje para ver aquí sus opciones.» and the redirect pages' sentence
  «Esta página está ahora en Creación de personaje.»

- **Creación de personaje:** the index has a chart of the steps («Los pasos»), like the English site's flowchart
  but drawn for our seven steps and in Spanish: Concepto, the fork «¿Cuál es tu Senda Mayor?» (Linaje or Familia,
  each with its Skill and Attribute points), Rol, Intereses personales, Habilidades especiales and Vínculos del
  Círculo. It is HTML boxes with CSS arrows, so it follows the site's colours and stays readable on phones; its
  labels are in `data/character_creation.yml` («flowchart»), and the builder checks its step ids.
- **Written by Claude** (to review): the chart's question, branch labels and box notes.

- Section **Creación de personaje** (`creacion.html`), first the Muertos as the pilot (approved by Jose), then the
  other four Lineages: the index lists the five Lineages, and each Lineage gets a page (`creacion/<file>.html`) that
  walks through the steps with its options, as on the English site. The steps are the seven groups of the Compacta's summary page (Concepto, Linaje, Familia, Rol,
  Intereses personales, Habilidades especiales, Vínculos del Círculo), not the English site's eleven. Each page has:
  - the Senda de Linaje (Path Skills and Attributes for Mayor and Menor) and the Lineage's Torments;
  - a table of the Families: Path Skills, Attributes for Mayor and Menor, and secret spells;
  - the 14 Roles, the suggested contact tags and the Bazas, in their four groups;
  - the Herencia and Condena of each Senda Mayor (the Lineage page's table), the spells of the Lineage's Practices
    and the Families' secret spells (from `spells.yml`), the Motivos of each Family;
  - the starting traits: Defensa, Integridad, Entramado, curse dice, Heridas and Iniciativa.
  The Lineage page links to it. The builder checks Skill names and Attribute totals (10 Mayor, 4 Menor and Rol).
  On the Hechiceros' page each Invocación says which Families teach it.
- Checked against the Core (ch. 5, ch. 2 and the Family pages). The site follows the Compacta where they differ:
  - **Contact tags:** the Compacta suggests 15; the Core 11 (no Fantasmal, Liminal, Rival or Sanador).
  - **Legado:** an Equipo is «casi siempre» 1 and an Artefacto always 3 in the Compacta (as the English Compact);
    in the Core an Equipo can be 1 or 2 and an Artefacto is «casi siempre» 3.
  - **Sombras:** the Motivo for Terreno Embrujado lowers only the dice held (Compacta, as the English Compact); in the
    Core it lowers held or bled dice, like the other Families' spell Motivos.
  - **Tormento de Linaje:** the Compacta gives the temporary curse dice as an option (a box); the Core as the rule.
  - **Desconexión No Muerta** (Hambrientos' Torment): in the Compacta (as in the English Compact) it is +1 to the
    difficulty of Empatía or influence actions on a character toward whom you are neutral (0); in the Core (as in the
    English Core) it works when you succumb, and makes you cold, dismissive and rude, mostly with mortals who look
    to you for empathy. The other Torments, the Senda de Linaje of every Lineage and every Family's Skills,
    Attributes and secret spells are the same in both books (checked with a script); Ascetas' and Liberados' Motivos
    differ only in wording (the Core lists more examples for the Liberados).
  - The Compacta's family lines «Pulsión de Familia: …» are not in the Core (already noted for Linajes).
  - Three Core-only details are on the pages with their «LR» page: with the Senda Mayor each of its three Skills gets
    at least 1 point; the Role's 3 Skill points can go anywhere among its Skills, even 0 in one; other spells with
    the *Compartida* attunement are learnt after creation.
- **Heridas** are the 7 boxes (dots) of the sheet, not the levels (Jose): the starting traits give the 7 boxes and how
  the levels split them, without a level count, so the Core's step 5 («3 Niveles de Herida compuestos por 7 heridas»)
  needs no change.
- **Written by Claude** (to review): every text in `data/character_creation.yml` (introduction, steps, Roles'
  descriptions, contact tags, Bazas, starting traits), the five Lineages' Torments and Motivos in
  `data/lineages.yml`, and the line «Familias que la enseñan: …» on the Hechiceros' page. Each Lineage's
  «families_intro» now points to «Creación de personaje» instead of the book (the Primordiales' wild-form shifts
  are still in the book: they are chosen on entering wild form, not at creation).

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
