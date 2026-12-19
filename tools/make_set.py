#!/usr/bin/env python3
"""Build a daily set from the bank and register it in sets/index.json.

Examples
  python tools/make_set.py --id day-01 --title "Day 1: level check" --n 60 --mix 1:12,2:30,3:18
  python tools/make_set.py --id day-02 --title "Day 2" --n 60 --chapters 03,04 --prefer 04-05,04-06 --tags status,install
Questions already used in an earlier set are skipped unless --repeat is given.
"""
import argparse, json, os, random, sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bank = json.load(open(os.path.join(root, "questions", "bank.json"), encoding="utf-8"))
byid = {b["id"]: b for b in bank}
idx_path = os.path.join(root, "sets", "index.json")
index = json.load(open(idx_path, encoding="utf-8")) if os.path.exists(idx_path) else []

ap = argparse.ArgumentParser()
ap.add_argument("--id", required=True)
ap.add_argument("--title", required=True)
ap.add_argument("--note", default="")
ap.add_argument("--n", type=int, default=60)
ap.add_argument("--mix", default="1:20,2:50,3:30", help="difficulty:percent, e.g. 1:20,2:50,3:30")
ap.add_argument("--chapters", default="")
ap.add_argument("--subject", choices=["fmg","fg","ps","fsw","fap","faz","az"], help="limit to one subject: fmg, fg, ps, fsw (FortiSwitch), fap (FortiAP), faz (FortiAnalyzer) or az (Azure)")
ap.add_argument("--tags", default="", help="tags to favour")
ap.add_argument("--prefer", default="", help="ids that must be in the set (e.g. questions answered wrongly)")
ap.add_argument("--repeat", action="store_true")
ap.add_argument("--seed", type=int, default=1)
a = ap.parse_args()
rnd = random.Random(a.seed)

used = set()
for s in index:
    if s["id"] == a.id: continue
    used |= set(json.load(open(os.path.join(root, s["file"]), encoding="utf-8"))["ids"])
chap = set(filter(None, a.chapters.split(",")))
tags = set(filter(None, a.tags.split(",")))
prefer = [i for i in a.prefer.split(",") if i]
for i in prefer:
    if i not in byid: sys.exit(f"unknown id {i}")

pool = [b for b in bank if (not a.subject or ({"g": "fg", "p": "ps", "s": "fsw", "a": "fap", "l": "faz", "z": "az"}.get(b["c"][0], "fmg") == a.subject)) and (not chap or b["c"] in chap) and (a.repeat or b["id"] not in used) and b["id"] not in prefer]
rnd.shuffle(pool)
pool.sort(key=lambda b: 0 if b["tag"] in tags else 1)  # stable: favoured tags first

mix = {int(k): int(v) for k, v in (p.split(":") for p in a.mix.split(","))}
tot = sum(mix.values())
chosen = list(prefer)
quota = {d: round((a.n - len(prefer)) * v / tot) for d, v in mix.items()}

def take(d, k):
    # round-robin over chapters so every chapter in scope is represented
    cands = [b for b in pool if b["d"] == d and b["id"] not in chosen]
    per = {}
    for b in cands: per.setdefault(b["c"], []).append(b)
    out, keys = [], sorted(per)
    while len(out) < k and any(per.values()):
        for c in keys:
            if per[c] and len(out) < k: out.append(per[c].pop(0)["id"])
    return out

for d in (3, 2, 1):
    chosen += take(d, quota.get(d, 0))
# top up from anything left if a difficulty ran short
for b in pool:
    if len(chosen) >= a.n: break
    if b["id"] not in chosen: chosen.append(b["id"])
chosen = chosen[: a.n]
rnd.shuffle(chosen)

out = {"id": a.id, "title": a.title, "note": a.note, "ids": chosen}
os.makedirs(os.path.join(root, "sets"), exist_ok=True)
json.dump(out, open(os.path.join(root, "sets", a.id + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
index = [s for s in index if s["id"] != a.id]
index.append({"id": a.id, "title": a.title, "file": f"sets/{a.id}.json", "count": len(chosen)})
json.dump(index, open(idx_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

cnt_d, cnt_c = {}, {}
for i in chosen:
    cnt_d[byid[i]["d"]] = cnt_d.get(byid[i]["d"], 0) + 1
    cnt_c[byid[i]["c"]] = cnt_c.get(byid[i]["c"], 0) + 1
print(f"set {a.id}: {len(chosen)} questions | difficulty {dict(sorted(cnt_d.items()))} | chapters {dict(sorted(cnt_c.items()))}")
print(f"unused questions left in bank: {len([b for b in bank if b['id'] not in used and b['id'] not in chosen])}")
