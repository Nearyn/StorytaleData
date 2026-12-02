# Readables database

Generates `Data/Readables.lua` (every book, letter and plaque of the game, in English) and
`Data/Readables_<locale>.lua` (translated titles and pages).

Sources:
- English list, page chains and materials: CMaNGOS Classic database (`page_text`,
  `item_template`, `gameobject_template`).
- Translations: AzerothCore (`page_text_locale`, `item_template_locale`,
  `gameobject_template_locale`), matched by page, item and object IDs.

Steps: extract the tables to JSON with `sqlparse.py`, then run `build.py` and `emit.py`.
