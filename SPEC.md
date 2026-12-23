# Lite edition specification (draft, nothing built)

## Decided

- One programme with one core, and two editions: Full and Lite.
- Lite is the Lite version of the Full edition's memory.
- The core's goals, for both editions: memory, recall, accuracy, truth,
  provenance and efficiency.
- Earlier memory work feeds the one core; each piece is to be adopted,
  superseded or rejected with a reason.
- "LoneMind Memory" and "LoneMind Memory Lite" are working titles.

## Not decided

- Which features Lite has and which it leaves out.
- Lite's storage format, interface and requirements.
- Which parts of Triggerline Lite keeps.
- Migration between Lite and Full.
- Acceptance tests and targets for Lite.
- A release date.

## Related material

- The [Triggerline pattern](triggerline/PATTERN.md): a resident pointer index,
  on-demand topic files, two-stage retrieval, a fire log and an audit.
- The Full edition's stage 1 core, in its own repository: append-only sourced
  facts, recheck dates that read as `UNKNOWN` when lapsed, and a checked
  pointer index. Whether Lite uses that code is open.
