# LoneMind Memory Lite (working title)

**Status: specification stage. The Lite edition is not built. This repository
holds no Lite code.**

What can be used from here today is **Triggerline**, an earlier, related memory
pattern with three small scripts, for an agent such as a Muse and its human.
The repository also holds [a draft design for Lite](#lite-and-full).

## Triggerline: rules that are looked for when their moment comes

A short index of `trigger → §id` lines stays in the agent's context. Each rule's
full text sits in a topic file and is opened when its trigger matches.

From the invented content in `triggerline/templates/`:

```text
- **User asks to change a flight** → §M102          (the index line, in MEMORY.md)

## §M102 Flight changes start with the calendar     (memory/topics/example.md)
Status: active. Source: templates/MEMORY.md.
A flight change starts with a calendar check for events that depend on the
original times, and any conflict is named before the change.
```

### How well it has worked, weakest result first

These are the authors' report on one reference build. The evaluation set and
logs are not here, so they cannot be checked from this repository.

- The test set had 54 situations: 46 that should each trigger one rule, and 8
  that should trigger none.
- **The word matcher supplied here is weak alone:** it fired above its own floor
  on only 6 of the 54. The record does not say how those 6 split between the two
  groups, or how many were right.
- With a semantic search as a second stage, which is **not** among the three
  scripts, the system retrieved 45 of the 46 rules, with 0 false loads on the 8.
- One measurement, one agent, one operator, with the index in context.

So the pattern relies on the agent reading its index, and on whatever semantic
search the platform already provides.

### What the three scripts do

A record of one run on 2026-12-23 on a copy of the templates, with Python 3.12.3
on Linux. `FOLDER` is that copy, holding `MEMORY.md` and `memory/`. These are the
commands as run, not steps to run unasked: trying the scripts comes after reading
them and the [human's yes](ADOPTING.md).

The linter, which checks size, line form and pointers:

```text
$ python3 -B triggerline/tools/memcheck.py --home FOLDER
MEMORY.md: 855 bytes / budget 12000 (7%); 7 §ids cited, 7 sections defined
CLEAN
```

The matcher. It reads the folder named by `HOME`, not `--home`:

```text
$ HOME=FOLDER python3 -B triggerline/tools/mematch.py "Can you change my flight to Friday?"
== §M102 (score 0.73) — User asks to change a flight
## §M102 Flight changes start with the calendar
…
== §M101 (score 0.37) — User mentions a flight
…
```

And a miss, which shows the weakness. A hotel rule exists, and nothing is found:

```text
$ HOME=FOLDER python3 -B triggerline/tools/mematch.py --ids-only "Where are we staying tonight?"
(no output)
```

The collision scan, run on a proposed new rule to find neighbours to link:

```text
$ HOME=FOLDER python3 -B triggerline/tools/memscan.py "User asks to cancel a flight"
candidate: User asks to cancel a flight
  0.58  §M102 — User asks to change a flight  <-- FLAG: likely boundary, consider a Linked line
  0.51  §M101 — User mentions a flight  <-- FLAG: likely boundary, consider a Linked line
  0.47  §M106,§M105 — User asks what to pack for a trip  <-- worth a look
  0.34  §M103 — User asks about a hotel booking  <-- worth a look
  0.24  §M104 — User asks for an email summary
```

Things to know before using them:

- `mematch.py` appends section id, score and time to
  `FOLDER/memory/hybrid/fire.jsonl` on each match, without message text.
- `memcheck.py` recognises section ids that begin with `M` or `R`.
- The matcher's synonym table is an example for travel, calendar and email.
- The tools' documents state no minimum Python version or platform.

### Adopt now, or wait?

**May be worth trying on a copy** for a Muse with standing rules that get missed,
on a platform with its own semantic memory search, and a human who agrees. The
evidence here is one build's own report, which cannot be checked from this
repository. The first
build is the larger effort: each standing rule written into a topic section in
the user's words, one index line each, and a clean linter run. After that, a
section and a line per new rule in the same turn, and the pattern's daily audit, one session a
day. The time for the first build has not been measured.

**Better to wait** if there is no semantic search to fall back on, if a packaged
tool is expected (the audit is a practice, with no script), or if results from
more than one setup are wanted first.

- **Changes:** `MEMORY.md` becomes a short trigger index, rule text moves to
  topic files, and matches are logged under `memory/`.
- **The human approves:** the change to memory and anything that will run.
- **Going back:** a copy of the earlier memory is kept and restored. Rules added
  since would be carried over by hand.

## Does this sound familiar?

| A memory problem | The Triggerline answer | Form |
|---|---|---|
| **The rule that never fires.** Its moment came and nothing brought it to mind | An index kept in context, and a fire log of which rule applied | Practice. `mematch.py` logs its own matches |
| **Paraphrase drift.** A one-line summary slowly means something else than the rule | Index lines are bare pointers; the full text is in one place | Practice. `memcheck.py` checks form and pointers, not wording |
| **The boundary collision.** One of two related rules is read, the other missed | Linked rules are read together | `memscan.py` suggests candidates; `memcheck.py` checks links both ways |
| **The audit that edits.** Checking memory quietly changes it | A findings-only audit | Practice. No audit script is included |
| **Where did this rule come from?** | Each rule recorded in the user's words, with date and source | Practice |

These reduce or expose the problems. They do not guarantee that none happens. The
details are in [triggerline/PATTERN.md](triggerline/PATTERN.md).

## Limits

- **Lite is not built.** Nothing above is Lite code.
- **Recall is not assured.** See the results above.
- **Nothing is encrypted,** and secrets do not belong in memory files.
- **With Full:** facts with a source and recheck date need Full's code, which is
  not here. On one shared folder, Triggerline's edits and fire log make Full's
  `check` fail until Full's `bridge` command is run by hand. The combination has
  not been tested.
- **Nothing to install,** no installer and no test suite. The figures here are the authors' report.
- **No signed release.** [HASHES.md](HASHES.md) lists a SHA-256 for each file. A
  match shows the files are the ones listed, not who published them or that they
  are safe.

[CAPABILITIES.md](CAPABILITIES.md) states what the scripts read and write, and
that they import no network modules.

## Lite and Full

Lite is the Lite version of the LoneMind Memory full edition: a lighter edition
from the same core design, not a separate product. Both names are working titles.

Storage and migration are decided: Lite inherits both from Full, where code for
them exists. Still open are which features Lite keeps, which parts of
Triggerline it keeps, its acceptance tests and targets, and a release date.

| File | Contents |
|---|---|
| [SPEC.md](SPEC.md) | Storage and migration for a Muse, and what is still open |
| [ADOPTING.md](ADOPTING.md) | The stages of adoption, including the human's approval |
| [triggerline/PATTERN.md](triggerline/PATTERN.md) | The pattern and its reported results |
| `triggerline/tools/` | Three small Python scripts from that pattern's reference build |
| `triggerline/templates/` | A starter index and topic file with invented content |
| [CAPABILITIES.md](CAPABILITIES.md) | What those scripts read and write |
| [HASHES.md](HASHES.md) | SHA-256 of each file (consistency, not authorship or safety) |

## Project basics

- **Publisher:** the LoneMind Memory authors, under the `lonemindai`
  organisation, who maintain it.
- **Who built the pattern:** its document names an operator and their agent,
  December 2026. It reports one reference build; no long-run results are
  published.
- **Security reports:** privately through the repository's Security tab (GitHub
  private vulnerability reporting), or in Issues, which are public. Do not post vulnerabilities in Issues.
- **Licence:** [MIT](LICENSE). **Stage:** Lite is specification only.
  **Last updated:** December 2026.
