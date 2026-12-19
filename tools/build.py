#!/usr/bin/env python3
"""Validate every questions/*.json pack and merge them into questions/bank.json.

Pack row format (compact):
  [id, difficulty(1-3), tag, question, options[], answer_indexes[], explanation, page]
The chapter is the part of the id before the dash ("02-14" -> FortiManager chapter "02";
"g11-05" -> FortiGate chapter "g11", "p03-02" -> PowerShell chapter "p03", "s02-01" -> FortiSwitch, "a02-01" -> FortiAP, "l02-01" -> FortiAnalyzer, "z02-01" -> Azure).
More than one answer index means a "choose N" question.
"""
import glob, json, os, sys, re

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
qdir = os.path.join(root, "questions")
bank, seen, errors = [], set(), []

for path in sorted(glob.glob(os.path.join(qdir, "*.json"))):
    if os.path.basename(path) == "bank.json":
        continue
    rows = json.load(open(path, encoding="utf-8"))
    for r in rows:
        if len(r) != 8:
            errors.append(f"{path}: row has {len(r)} fields: {str(r)[:60]}"); continue
        qid, d, tag, q, opts, ans, exp, page = r
        if not re.fullmatch(r"[gpsalz]?\d{2}-\d{2,3}", qid): errors.append(f"{qid}: bad id")
        if qid in seen: errors.append(f"{qid}: duplicate id")
        seen.add(qid)
        if d not in (1, 2, 3): errors.append(f"{qid}: bad difficulty")
        if not (2 <= len(opts) <= 6): errors.append(f"{qid}: option count {len(opts)}")
        if len(set(opts)) != len(opts): errors.append(f"{qid}: duplicate options")
        if not ans or any((not isinstance(a, int)) or a < 0 or a >= len(opts) for a in ans):
            errors.append(f"{qid}: bad answer index {ans}")
        if len(set(ans)) != len(ans) or len(ans) >= len(opts): errors.append(f"{qid}: answer set invalid")
        if not q.strip() or not exp.strip(): errors.append(f"{qid}: empty text")
        bank.append({"id": qid, "c": qid.split("-")[0], "d": d, "tag": tag, "q": q,
                     "o": opts, "a": ans, "e": exp, "p": page})

if errors:
    print("ERRORS:"); [print(" -", e) for e in errors]; sys.exit(1)

json.dump(bank, open(os.path.join(qdir, "bank.json"), "w", encoding="utf-8"),
          ensure_ascii=False, separators=(",", ":"))
by_c, by_d = {}, {}
for b in bank:
    by_c[b["c"]] = by_c.get(b["c"], 0) + 1
    by_d[b["d"]] = by_d.get(b["d"], 0) + 1
print(f"OK {len(bank)} questions | by chapter {dict(sorted(by_c.items()))} | by difficulty {dict(sorted(by_d.items()))}")
print("multi-select:", sum(1 for b in bank if len(b['a']) > 1))
