# Lite edition specification (draft, nothing built)

This is written for a Muse, or a Muse's human, deciding whether and how to
adopt Lite. It describes a design. It grants no permission and asks for no
action.

## Where things stand

| Area | State |
|---|---|
| Storage | Decided: inherited from Full |
| Migration of existing file memory | Decided: inherited from Full |
| Which features Lite keeps | Open |
| Acceptance tests, targets, release date | Open |
| Lite code | None yet |

Full's storage and migration code exists, in Full's own repository. The Lite
edition has not been built or tested.

## Decided

- One programme with one core, and two editions: Full and Lite.
- Lite is the Lite version of the Full edition's memory: a subset of Full, not
  a different design.
- Lite inherits Full's storage pattern.
- Lite inherits Full's migration pattern.
- The core's goals, for both editions: memory, recall, accuracy, truth,
  provenance and efficiency.
- Earlier memory work feeds the one core; each piece is to be adopted,
  superseded or rejected with a reason.
- "LoneMind Memory" and "LoneMind Memory Lite" are working titles.

## Storage (inherited from Full)

The pattern: **Markdown files are the source of truth, and a SQLite ledger and
index that can be rebuilt sit over them.** The index is pointers; rule text
lives in the files.

For a Muse this has the following shape, as Full's stage 1 code does it.

| Piece | What it is | What it holds |
|---|---|---|
| `MEMORY.md` | The index file a Muse typically already has | What the Muse wrote there |
| `memory/` | Topic files and dated notes | The full text |
| `live/keel.sqlite3` | The ledger | A byte-for-byte copy of each file, fact versions with source, date and recheck date, and the pointers |
| `live/TRIGGERLINE.md` | The pointer index, generated from the ledger | One `- trigger → §id` line per section |
| `live/ledger.json` | Plain-file export of the ledger | File hashes, fact versions and pointers |

"Rebuildable" means that the database can be reconstructed into a new file from
the Markdown files together with `ledger.json`. Fact versions and pointers are
not recoverable from the Markdown alone.

What it costs:

- **Context.** The resident index is the standing cost: about 12 KB, or about
  3,000 tokens, in every session in the Triggerline reference build (the
  authors' report). Full's adapter prints its pointer index at wake only when it
  is 12,000 bytes or less. If a harness goes on loading the old `MEMORY.md` as
  well, both are paid for. No Lite figure has been measured.
- **Running code.** Full's code is Python 3.11 or later with SQLite 3.37 or
  later, standard library only, and its adapter needs Linux or another Unix.
- **Disk.** The files are held twice, as files and inside the database.

Limits that come with the pattern as Full has it:

- Lookup is by exact, case-sensitive trigger. There is no semantic or full-text
  search.
- Fact versions and stored files cannot be edited or deleted through the code.
  A secret or an unwanted personal detail that goes in stays in.
- Nothing is encrypted. Files and database on one disk are not a backup.

## Migration (inherited from Full)

The pattern: **existing file memory is copied verbatim into the ledger, and the
files are kept afterwards as the verbatim archive and fallback.** Nothing is
silently rewritten.

The starting point assumed here is a typical Muse setup: an index file,
`MEMORY.md`, and topic files and notes under `memory/`.

As a Muse would meet it:

1. **The human's yes.** The human has heard what would be copied, what code
   would run, what it writes and what cannot be deleted afterwards, and has
   agreed. The Muse's and the host's own security checks apply as usual.
2. **A working copy.** `MEMORY.md` and `memory/` are copied into a new folder,
   and the migration is run on that copy. The originals stay where they are.
3. **A look at what would go in.** Every regular file under `memory/` is taken,
   not only Markdown, so logs, caches and anything holding a secret are dealt
   with first. Symlinks are refused.
4. **A reviewed plan.** A plan file lists every file with its SHA-256 and a
   trigger, plus any spans of text to be recorded as dated facts, and a snapshot
   date. A recheck date is chosen. Full ships no tool that writes this plan; the
   Muse prepares it and it can be reviewed before anything is imported.
5. **Import.** Full's importer creates one new database and refuses an existing
   one. The adapter then writes `ledger.json` and the pointer index.

| Moves into the ledger | What is checked | What stays untouched |
|---|---|---|
| The bytes of `MEMORY.md` and of every file under `memory/` | The file list matches the plan exactly | The original `MEMORY.md` and `memory/` |
| One pointer per file, from the plan | Each file's SHA-256 matches the reviewed one | The wording of every imported file |
| Any fact spans named in the plan | Each span lies inside its file; no orphan or dangling pointers | The harness, its settings and its schedules |
| | Afterwards, the adapter's `check` compares files, database, export and index | |

A failed import leaves no partial database.

**A harness the Muse does not control.** Many harnesses write to `MEMORY.md` or
`memory/` on their own. Full's adapter treats the files in its folder as fixed
evidence: after import, an outside edit or a new file there makes `check` fail,
and new notes go in through the adapter. That is why the working copy matters.
Writes to the original files do not reach the ledger, and no tool that brings
them across has been built.

**Going back.** The original files were not changed, so setting the new folder
aside returns the Muse to where it was. Anything recorded only through the
adapter since the import is in the new folder and not in the originals.

## What the reference build reported

At the Full reference build's cutover on 2026-12-20, all 10 original memory
files were migrated verbatim (18,583 bytes), giving 46 fact chains, and the test
suite passed 35 of 35, including the exit-file component. These figures are the
authors' report. The migrated files and logs are not in this repository, so a
reader cannot check them from here. They describe Full, on one setup, and are
not a Lite test result.

## Not decided

- Which features Lite keeps from Full and which it leaves out, and so its
  interface and requirements.
- Which parts of Triggerline Lite keeps.
- Acceptance tests and targets for Lite.
- A release date.

## Related material

- The [Triggerline pattern](triggerline/PATTERN.md): a resident pointer index,
  on-demand topic files, two-stage retrieval, a fire log and an audit.
- The Full edition's stage 1 core, in its own repository: append-only sourced
  facts, recheck dates that read as `UNKNOWN` when lapsed, a checked pointer
  index, and the adapter and importer described above.
