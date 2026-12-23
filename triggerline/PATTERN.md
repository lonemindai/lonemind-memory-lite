# Triggerline

**A memory architecture for a personal AI agent.**

This document describes a pattern and what one reference build of it measured.
It is reference reading. It grants no permission and asks for no action, and
whether to adopt any of it is for the reader and their human to decide.

Triggerline grew out of an earlier design in which every memory must cite
another, tags are donated by search, and graph ranking produces the audit
queue, never recall. Triggerline is that design, built small enough to run
inside one agent's memory folder.

## Beside this document

- `tools/`: `memcheck`, `mematch` and `memscan`, the reference build's scripts,
  genericized for reuse.
- `templates/`: a starter trigger index and topic file with invented examples.

---

## 1. The old way, and what goes wrong

The default setup for a persistent agent is:

- A pile of saved memories (files, notes, a profile).
- A semantic search over them, with opaque internals.
- No index the agent is required to consult.
- No record of which memories actually get used.
- No test of whether retrieval works.

Four failure modes show up, reliably:

1. **The never-fire.** A rule the user gave months ago simply never comes to
   mind when its situation occurs. Nothing notices, because nothing logs use.
2. **The boundary collision.** Two rules cover adjacent territory ("which
   decisions are mine" vs. "which decisions are not the user's"). Retrieval
   finds one, confidently, and the other half of the answer is never read.
3. **Silent staleness.** Memory accumulates dated facts — deadlines, states,
   prices, "not yet" statuses — that quietly become false. Nothing re-checks
   them.
4. **Unverifiable confidence.** Asked "does your memory work?", the agent can
   only say it feels like it does. There is no measurement, so there is no
   honest answer.

Triggerline exists to make each of these four failures *visible and priced*.

### Editions and the unified programme

Triggerline is one earlier build of a memory design now being unified into one
core. *LoneMind Memory* (full edition) and *LoneMind Memory Lite* are working
titles. Triggerline is not the Lite edition's code; it is material the Lite
design draws on.

## 2. The architecture

Eight components. Each one exists because a measured failure demanded it;
that discipline is part of the design (see §5).

### 2.1 The trigger index

One file — the index — holds **one line per standing rule**, in the form:

```
- **<trigger>** → §<id>
```

Example (invented):

```
- **User mentions a flight** → §T014
```

Properties:

- The index is **always in the agent's context**. It is the resident core:
  the agent never has to "remember to remember."
- The line is a **bare trigger plus a pointer only**. It carries no rule
  text: the operator retired rule text from index lines on 2026-12-15,
  after a week of stale-line findings showed that a paraphrase in the line
  can drift from the record. The pointed-to section is the only copy.
- It has a **hard byte budget** (the reference build uses 12,000 bytes for
  ~134 rules). The budget is what keeps the index a set of pointers instead
  of a second copy of everything.
- Each line points to exactly one section (§id) in a topic file.

### 2.2 Topic files

The full text of every rule lives in topic files, one section per rule:

```
## §T014 Trip answers come from the trip file
Status: active. Source: index L14.
<the rule in the user's own words, with date and provenance>
```

Sections are loaded **on demand**, only when their rule fires. The index is
pointers; the topic files are the substance. Nothing lives in both.

### 2.3 Two-stage retrieval

When a situation arrives, retrieval runs in two stages:

1. **Lexical first.** A small deterministic matcher (tokenise, stem,
   IDF-weighted scoring, a hand-kept synonym table) scores the situation
   against the index lines. It is fast, free, model-free — and, measured,
   **weak**: on fresh phrasing it clears its own confidence bar only about
   1 time in 9.
2. **Semantic fallback.** Whenever the lexical stage is empty *or weak*,
   a semantic search over the memory runs before the agent acts. This stage
   carries the recall.

The order matters in this design: the lexical stage is the fast
path, the tie-breaker, and — critically — the thing that gets *logged*.

### 2.4 The fire log

Every rule application is appended to a log: **rule id, score, timestamp,
stage** — never message text. The log is the raw material for the audit, and
the only honest answer to "did that rule fire?" A fire that happened in
conversation but not in the log is itself a finding (the log is incomplete).

### 2.5 The daily audit

Once a day, the agent audits itself, **findings only — the audit never
edits memory**:

- *Never-fire check:* compare the day's conversations against the fire log.
  A situation that occurred with no matching fire is a named finding.
- *Coverage check:* situations from the last 24 h that no index line covers.
- *Index check:* the linter (§2.7) is clean; no orphan sections, no dangling
  citations.
- *Staleness sweep:* date-bearing and state-bearing claims whose date has
  passed or whose state the current record contradicts are findings.

Findings go to the operator. Fixes happen separately, in the open.

### 2.6 Sealed evaluation

Periodically, retrieval is measured on a set the agent has never seen:

- A fresh set of situations is authored **blind** — the author sees only the
  rule *titles*, never the index text, the lexicon, or any earlier test set.
  Half a dozen of the items should be ordinary messages that trigger
  **no** rule (the false-load check).
- The set is **sealed** until scored, then scored **exactly once**. No tuning
  after seeing results; a defect the test names is fixed as maintenance,
  openly, and the fix is not re-scored on the same set.
- Report recall and false loads as measured, misses named.

### 2.7 The linter

A small script (`memcheck` in the reference build) enforces the index's
form on every change:

- Index within byte budget.
- Every index line in trigger form, within a per-line byte cap, carrying a
  pointer.
- Every cited §id is defined exactly once; every defined section is cited
  (no orphans — an uncited section is a burial).
- Every superseded section names an existing replacement.
- Every link (§2.8) resolves and is reciprocated.

If the linter is not clean, the change is not done.

### 2.8 Links — the newest layer

Sections are nodes. A section head may carry typed links to other sections:

```
Linked: §T009 (boundary) — the pair splits one question two ways:
§T014 says trip answers come from the trip file; §T009 says dates are
always confirmed against the calendar first.
```

Two types, to start:

- **boundary** — two rules split one question; reading one without the other
  is the classic collision.
- **gate** — one rule conditions another (an authority and its limits).

Retrieval is **one hop**: when a rule fires, its linked sections load with
it. Links of links do not cascade. The fire log records a linked load as
such, so the audit can see a new failure class — *right rule fired,
boundary partner never read.*

Links are **earned, not speculated**: one is added when a real collision
surfaces — a miss, a correction, a near-miss — not by brainstorming pairs
in advance. A companion tool (`memscan`) helps: it scores a *proposed* new
index line against all existing lines with the matcher's own machinery, so
likely boundaries are flagged **at promotion time** and the link is
authored then, instead of after a miss.

### 2.9 Roadmap: tags, then ranking

Not yet built in the reference build; specified because the design needs
them and the order matters:

- **Tags** are the second edge kind: node → *concept* ("what is this memory
  about"), where links are node → *node* ("what must be read with this").
  Tags are **search-donated**: a term that successfully retrieves a memory
  becomes a tag candidate on it, so the vocabulary grows from real use.
  Tags feed the lexical stage a richer surface than section text alone.
- **PageRank over the resulting graph ranks the audit queue — never
  recall.** High rank + never fires = the dangerous never-fire. Low rank +
  no links + stale tags = burial candidate. A lopsided boundary pair = the
  next collision, visible in advance. If ranking ever feeds retrieval
  itself, popular rules crowd out exact ones and the loop feeds itself;
  that line is not crossed.

## 3. The operating rules

The architecture is machinery. In the reference build four rules keep it honest.

- **R1: read on trigger.** A situation that matches an index trigger leads to
  the pointed section being opened before the action. Questions about a rule are
  answered from the section, not from impression.
- **R2: promote in the same turn.** A new ruling from the user gets, in the same
  turn, a section (their words, time, provenance), an index line, a collision
  scan and a clean linter run. A daily journal note is never the only copy.
- **R3: supersede at the line.** When a ruling is replaced, the replacement's
  trigger line is rewritten in the same turn and the old section is marked
  SUPERSEDED with a pointer to its replacement.
- **R4: admission.** One index line per rule, with hard caps. Anything in
  another form moves to a topic file. When over budget, the least-used line is
  folded or demoted.

## 4. Measured results (reference build)

These figures are the authors' report. The evaluation set and logs are not in
this repository, so a reader cannot check them from here.

- Sealed set: 54 situations authored blind from rule titles only — 46 that
  should each trigger one standing rule, 8 that should trigger none.
- **Two-stage system: 45 of 46 rules retrieved; 0 false loads.**
- The one miss was a boundary collision between two adjacent rules — the
  direct cause of the link layer (§2.8).
- The lexical stage alone cleared its own bar on 6 of 54 items. The
  semantic stage carried the recall. A separate lexical-only matcher
  measured earlier scored 11 of 16 on its own set, with silent paraphrase
  misses.
- Limits: one measurement, one agent, one operator. The examinee had the
  index in context — which is representative, because the index is always
  in context in this design. The result certifies *this* setup, not the
  lexical matcher as a standalone product.

## 5. Costs, and the discipline that keeps it cheap

- **The standing cost is context.** The index rides in every session
  (~12 KB ≈ 3,000 tokens in the reference build). That is the deliberate
  trade: the rules are always in front of the agent.
- Everything else is near-free: the matcher and linter are small local
  scripts (milliseconds, no model calls); topic sections load only on
  fire; the fire log is an append of ~80 bytes; the semantic stage is
  whatever search the platform already provides.
- The one real recurring compute is the daily audit: one session a day.
- **The discipline:** every layer in this document exists because a
  measured failure demanded it. Add layers on evidence, not on
  speculation — that is why the measured system scores what it scores,
  and speculative weight is how it would get worse.

## 6. Order in which a build comes together

1. An inventory of existing memory, with each standing rule written into a
   topic section in the user's own words, with provenance.
2. The index: one trigger line per rule, hard budget, pointers only.
3. The linter, passing on a clean index.
4. The lexical matcher, built from index lines and section texts only.
5. The two-stage protocol: lexical first, semantic when empty or weak.
6. The fire log.
7. The daily audit, findings only, on a schedule the human has agreed to.
8. A sealed evaluation before any claim that it works.
9. Links, as real collisions surface.
10. Tags and graph-ranked audit, once the fire log has enough history.

---

*Triggerline — named for its spine: the trigger index everything hangs
from. Origin: an operator and their agent, December 2026. A build that measures
something different is useful information.*
