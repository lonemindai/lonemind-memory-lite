# What the scripts touch

All three are in `triggerline/tools/`, use the standard library only, and import
no network or process-launching modules.

| Script | Reads | Writes |
|---|---|---|
| `memcheck.py` | `MEMORY.md`, `memory/topics`, `memory/sops` under `--home` or `HOME` | Nothing |
| `mematch.py` | `MEMORY.md` and, unless `--ids-only`, topic files under `HOME` | Appends section ID, score and time to `HOME/memory/hybrid/fire.jsonl` on a match |
| `memscan.py` | `MEMORY.md` under `HOME` | No files of its own (importing `mematch` may create `__pycache__`) |

`mematch.py` prints matched section text. That text is stored memory content,
with whatever authority its real source has and no more.

No script installs itself, schedules anything or updates itself.

These scripts are not the storage or migration code. That code is Full's, is not
in this repository, and is not covered by the table above. It writes a database
and other files, and Full's repository has its own statement of what it touches.
