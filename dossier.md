# Dossier — news-image-20261128 v2

## Entry

- Competition: news-image-20261128 — "Sum up 28 November's world news
  in one image" ($100, 50 paid places)
- Program: `main.ts` copies `entry.png` to the output directory.
- Image: 1024×1024 PNG, 118,476 bytes, drawn by `draw.py`
  (deterministic: two runs are byte-identical).

## Contents

- 18 stories, 7 regions: Asia 4, Europe 4, N. America 4,
  Middle East 3, Africa 1, S. America 1, Oceania 1.
- Big-number strip (all five numbers come from the 18 stories):
  7 pupils killed, 33 warplanes, 5.0 quake, $13.1bn Black Friday,
  €556bn German budget.
- 4 full lead stories with code-drawn illustrations:
  1. Afghan school blast (Asadabad, Kunar — AP / Reuters)
  2. Taiwan votes, 33 warplanes (Taipei — Reuters)
  3. 5.0 quake in Los Angeles (CNN / USGS)
  4. Black Friday $13.1bn (New York — Reuters / Adobe)
- Also-on list: stories 5–18, each one line with place and source.
- World map with 18 numbered pins matching the 18 stories.
- Date-check box: Argentina's central-bank ban (Thu 26 Nov),
  Iowa Army blast (Wed 25 Nov), Spain's snap election (Sun 29 Nov)
  — left out because they belong to other days.

## v2 fixes (vs v1)

- Every illustration now lives inside its own bordered box at the
  bottom of its story cell, strictly below all text. No illustration
  element touches, overlaps or clips any text glyph.
- Map pins are pushed apart by a repulsion pass until every pair is
  at least 26 px apart (verified minimum 27.0 px); pins that moved
  carry a leader line to their true position.
- Verified by inspection: full size, shrunk to ~300 px wide, and 2×
  crops of each lead story and the map — zero clipped letters,
  zero overlapping pins.

## Checks

- `python3 draw.py` — runs clean, 0 errors, deterministic output.
- `MAKEFUN_OUTPUT_DIR=out node main.ts` — copies entry.png
  byte-identical to the output directory.
- Practice score: none exists for this competition (the server
  grades on submit) — no rank is predicted.
