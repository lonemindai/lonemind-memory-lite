#!/usr/bin/env python3
"""mematch.py — trigger matcher for a Triggerline memory index.

Derives its table only from the MEMORY.md index lines and the section texts
in memory/topics and memory/sops.

Usage:
  python3 mematch.py "message text"          -> matched rules + section texts
  python3 mematch.py --ids-only "text"       -> just the matched section ids
Each match is appended to memory/hybrid/fire.jsonl (ids + score only).
"""
import json
import math
import os
import re
import sys
from datetime import datetime

HOME = os.path.expanduser("~")
INDEX = os.path.join(HOME, "MEMORY.md")
TOPIC_DIRS = [os.path.join(HOME, "memory", "topics"), os.path.join(HOME, "memory", "sops")]
FIRE_LOG = os.path.join(HOME, "memory", "hybrid", "fire.jsonl")

STOP = set(
    "a an the is are was were be been to of for on in at by with or and not no it its this that "
    "when what which who how why do does did can could should would may might must shall will "
    "i you he she we they me him her us them my your his their our one two any all".split()
)

# EXAMPLE synonym groups for a starter travel/calendar/email memory.
# A real build would use vocabulary from its own index and topic files.
GROUPS = [
    {"procedure", "policy", "guideline", "standard", "rule", "rules"},
    {"trip", "travel", "flight", "hotel", "itinerary"},
    {"calendar", "schedule", "meeting", "appointment", "reminder"},
    {"email", "mail", "inbox", "message", "reply", "forward"},
    {"memory", "remember", "forget", "recall"},
    {"account", "login", "password", "code", "verification"},
    {"cost", "price", "budget", "purchase", "payment"},
    {"publish", "post", "release", "share"},
    {"document", "note", "file", "record"},
]
def stem(w):
    for suf in ("ing", "edly", "ed", "es", "s"):
        if len(w) > len(suf) + 2 and w.endswith(suf):
            return w[: -len(suf)]
    if len(w) > 4 and w.endswith("e"):
        return w[:-1]
    return w


# Expansion is keyed on STEMMED forms, matching how tokens are compared.
EXPAND = {}
for g in GROUPS:
    sg = {stem(w) for w in g}
    for w in sg:
        EXPAND.setdefault(w, set()).update(sg - {w})


def tokens(text):
    raw = re.findall(r"[a-z0-9][a-z0-9\-]*", text.lower())
    out = []
    for w in raw:
        if w in STOP or len(w) < 2:
            continue
        out.append(stem(w))
    return out


def load_index():
    """Parse MEMORY.md lines: - **trigger** -> section-id"""
    entries = []
    for line in open(INDEX, errors="replace"):
        m = re.match(r"\s*-\s*\*\*(.+?)\*\*\s*→\s*(.+)$", line)
        if not m:
            continue
        trigger, rest = m.group(1), m.group(2)
        ids = re.findall(r"§[A-Z]?\d[\w\-]*", rest)
        if not ids:
            continue
        entries.append(
            {
                "trigger": trigger,
                "rule": rest.strip(),
                "ids": ids,
                "ttoks": tokens(trigger),
                "rtoks": tokens(rest),
            }
        )
    return entries


def idf(entries):
    df = {}
    for e in entries:
        for t in set(e["ttoks"]):
            df[t] = df.get(t, 0) + 1
    n = max(len(entries), 1)
    return {t: math.log((n + 1) / (c + 0.5)) + 0.5 for t, c in df.items()}


def score_entry(msg_toks, msg_set, e, weights):
    tt = e["ttoks"]
    if not tt:
        return 0.0
    hit = 0.0
    total = 0.0
    for t in tt:
        w = weights.get(t, 1.0)
        total += w
        if t in msg_set:
            hit += w
        else:
            syn = EXPAND.get(t, set())
            if syn & msg_set:
                hit += 0.6 * w
    # small contribution from the rest of the index line itself
    rt = set(e["rtoks"])
    bonus = 0.15 * sum(weights.get(t, 0.5) for t in rt & msg_set) / max(len(rt), 1)
    return hit / total + bonus


def load_sections():
    """Map section id -> text, from topic/sop files (header carries the id)."""
    sections = {}
    for d in TOPIC_DIRS:
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".md"):
                continue
            lines = open(os.path.join(d, fn), errors="replace").read().splitlines()
            cur_id, cur = None, []
            for ln in lines:
                hm = re.match(r"#{1,4}\s", ln)
                if hm:
                    if cur_id:
                        sections[cur_id] = "\n".join(cur).strip()
                    ids = re.findall(r"§[A-Z]?\d[\w\-]*", ln)
                    cur_id, cur = (ids[0], [ln]) if ids else (None, [])
                elif cur_id:
                    cur.append(ln)
            if cur_id:
                sections[cur_id] = "\n".join(cur).strip()
    return sections


def main():
    args = sys.argv[1:]
    ids_only = "--ids-only" in args
    args = [a for a in args if a != "--ids-only"]
    text = " ".join(args)
    if not text:
        print("usage: mematch.py [--ids-only] \"text\"")
        return 2
    entries = load_index()
    weights = idf(entries)
    mt = tokens(text)
    ms = set(mt)
    scored = []
    for e in entries:
        s = score_entry(mt, ms, e, weights)
        if s >= 0.34:
            scored.append((s, e))
    scored.sort(key=lambda x: -x[0])
    scored = scored[:5]
    if not scored:
        if not ids_only:
            print("no match")
        return 0
    os.makedirs(os.path.dirname(FIRE_LOG), exist_ok=True)
    ts = datetime.now().astimezone().isoformat(timespec="seconds")
    sections = {} if ids_only else load_sections()
    for s, e in scored:
        for sid in e["ids"]:
            with open(FIRE_LOG, "a") as f:
                f.write(json.dumps({"ts": ts, "rule": sid, "score": round(s, 3), "via": "mematch"}) + "\n")
            if ids_only:
                print(sid)
            else:
                print(f"== {sid} (score {s:.2f}) — {e['trigger']}")
                body = sections.get(sid)
                if body:
                    print(body[:1800])
                else:
                    print("(section text not found; rule line: " + e["rule"][:300] + ")")
                print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
