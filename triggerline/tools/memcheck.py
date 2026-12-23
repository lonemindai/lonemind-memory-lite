#!/usr/bin/env python3
"""memcheck: lint a Triggerline memory index (MEMORY.md) against its files.

Meant for use after each promotion or supersession (rule R2). Exit 0 = clean.
Checks:
  1. MEMORY.md byte size <= BUDGET (12,000 bytes; wc -c).
  2. Every bullet line under a '## ' section is <= 300 bytes and contains '→' and a § pointer
     (or a memory/ or ~/ path pointer).
  3. Every §id in the index exists as a '## §id' heading in exactly one file under ~/memory/.
  4. Every '## §id' section in ~/memory/topics and ~/memory/sops is cited by the index
     (no orphans: a section nobody can reach from the index is a burial).
  5. Every section marked SUPERSEDED names a replacement §id that exists.
  6. topics/_inbox.md (unmigrated live lines from the install) is empty or absent.
  7. Every 'Linked: §id (boundary|gate)' line in a section resolves to a defined section,
     and is reciprocated: the target section links back with the same type.
Usage: python3 memcheck.py [--home DIR]
"""
import os, re, sys

BUDGET = 12000
LINE_MAX = 300
home = os.path.expanduser("~")
if "--home" in sys.argv:
    home = sys.argv[sys.argv.index("--home") + 1]
idx_path = os.path.join(home, "MEMORY.md")
mem = os.path.join(home, "memory")
errs, warns = [], []

raw = open(idx_path, "rb").read()
size = len(raw)
if size > BUDGET:
    errs.append(f"MEMORY.md is {size} bytes > budget {BUDGET}")
idx = raw.decode("utf-8").split("\n")

cited = {}
in_section = False
for n, line in enumerate(idx, 1):
    if line.startswith("## "):
        in_section = not line.startswith("## Rules")
        continue
    for sid in re.findall(r"§([MR][0-9A-Za-z-]+)", line):
        cited.setdefault(sid, []).append(n)
    if in_section and line.startswith("- "):
        b = len(line.encode("utf-8"))
        if b > LINE_MAX:
            errs.append(f"index L{n}: {b} bytes > {LINE_MAX}")
        if "→" not in line:
            errs.append(f"index L{n}: no '→' (not trigger form)")
        if "§" not in line and "~/" not in line and "memory/" not in line:
            errs.append(f"index L{n}: no pointer (§id or ~/path)")

defined = {}
supers = []
for root in ("topics", "sops"):
    d = os.path.join(mem, root)
    if not os.path.isdir(d):
        continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".md"):
            continue
        rel = f"{root}/{fn}"
        text = open(os.path.join(d, fn), encoding="utf-8").read()
        for sid in re.findall(r"^## §([MR][0-9A-Za-z-]+)", text, re.M):
            defined.setdefault(sid, []).append(rel)
        for m in re.finditer(r"SUPERSEDED[^\n]*?by §([MR][0-9A-Za-z-]+)", text):
            supers.append((rel, m.group(1)))

for rel, target in supers:
    if target not in defined:
        errs.append(f"{rel}: SUPERSEDED points to missing §{target}")
for sid, where in defined.items():
    if len(where) > 1:
        errs.append(f"§{sid} defined in more than one place: {where}")
for sid, lines in cited.items():
    if sid not in defined:
        errs.append(f"index cites §{sid} (L{lines}) but no file defines it")
for sid, where in defined.items():
    if sid not in cited:
        errs.append(f"orphan: §{sid} in {where[0]} is not cited by the index")

# check 7: typed section links resolve and reciprocate
links = {}
for root in ("topics", "sops"):
    d = os.path.join(mem, root)
    if not os.path.isdir(d):
        continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".md"):
            continue
        text = open(os.path.join(d, fn), encoding="utf-8").read()
        cur = None
        for line in text.split("\n"):
            h = re.match(r"^## §([MR][0-9A-Za-z-]+)", line)
            if h:
                cur = h.group(1)
            lm = re.match(r"^Linked: §([MR][0-9A-Za-z-]+) \((boundary|gate)\)", line)
            if lm and cur:
                links.setdefault(cur, []).append((lm.group(1), lm.group(2)))
for src, outs in links.items():
    for tgt, typ in outs:
        if tgt not in defined:
            errs.append(f"§{src} links to missing §{tgt}")
        elif (src, typ) not in links.get(tgt, []):
            errs.append(f"link §{src} -> §{tgt} ({typ}) is not reciprocated")

inbox = os.path.join(mem, "topics", "_inbox.md")
if os.path.exists(inbox) and re.search(r"^- ", open(inbox, encoding="utf-8").read(), re.M):
    warns.append("topics/_inbox.md still holds unmigrated lines: promote them (R2) and empty it")

print(f"MEMORY.md: {size} bytes / budget {BUDGET} ({100*size//BUDGET}%); "
      f"{len(cited)} §ids cited, {len(defined)} sections defined")
for w in warns:
    print("WARN", w)
for e in errs:
    print("FAIL", e)
print("CLEAN" if not errs else f"{len(errs)} problem(s)")
sys.exit(1 if errs else 0)
