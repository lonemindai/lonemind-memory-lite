# Triggerline tools

These are the small, local scripts used by the reference build. They expect
an agent home directory containing `MEMORY.md` and a `memory/` folder with
`topics/` and `sops/` subfolders.

These are Triggerline scripts, not Lite edition code. `memcheck.py` takes
`--home FOLDER`. `mematch.py` and `memscan.py` read the `HOME` folder.

## `memcheck.py` — the linter

Checks the index byte budget, line form and length, cited and defined
section ids, supersession targets, typed-link reciprocity, and orphaned
sections. In the reference build it runs on every memory change; a change
is not complete until it reports `CLEAN`.

## `mematch.py` — the lexical matcher

Tokenises and stems a situation, scores it against the trigger index with
IDF weighting and a small synonym table, and returns the best-matching
sections. It is stage 1 of the two-stage retrieval protocol: lexical first,
with semantic search as the fallback when this stage is empty or weak.

## `memscan.py` — the promotion-time collision scan

Scores proposed trigger text against existing index lines using the
matcher's machinery. In the reference build it runs before a new line is
promoted, so a likely boundary can receive a typed link immediately rather
than being discovered after a retrieval miss.
