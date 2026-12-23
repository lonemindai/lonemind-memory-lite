#!/usr/bin/env python3
"""memscan: promotion-time collision scan for Triggerline.

Scores candidate trigger text against every existing index line, using
mematch's own tokeniser and IDF scoring. A strong neighbour is a likely
boundary: author a Linked line at promotion time instead of discovering
the collision after a miss.

Usage: python3 memscan.py "<candidate trigger text>"
Prints the top 5 neighbours with scores. FLAG at >= 0.50 (likely boundary —
author a Linked line); 0.30-0.50 is worth a look. These thresholds are a
prompt to look, not a verdict. Read-only: writes nothing.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mematch

def main():
    if len(sys.argv) < 2:
        print("usage: memscan.py \"<candidate trigger + rule text>\"")
        return 2
    cand = sys.argv[1]
    entries = mematch.load_index()
    weights = mematch.idf(entries)
    ctoks = mematch.tokens(cand)
    cset = set(ctoks)
    scored = []
    for e in entries:
        s = mematch.score_entry(ctoks, cset, e, weights)
        scored.append((s, e))
    scored.sort(key=lambda x: -x[0])
    print(f"candidate: {cand[:100]}")
    for s, e in scored[:5]:
        if s >= 0.50:
            flag = "  <-- FLAG: likely boundary, consider a Linked line"
        elif s >= 0.30:
            flag = "  <-- worth a look"
        else:
            flag = ""
        print(f"  {s:.2f}  {','.join(e['ids'])} — {e['trigger'][:70]}{flag}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
