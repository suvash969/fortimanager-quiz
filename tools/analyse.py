#!/usr/bin/env python3
"""Read a results code from the app (FMGQ1:...) and print where you are strong or weak.

  python tools/analyse.py            # then paste the code and press Ctrl-Z + Enter (Windows) / Ctrl-D
  python tools/analyse.py code.txt   # or read it from a file
"""
import base64, json, os, sys
from collections import defaultdict

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bank = {b["id"]: b for b in json.load(open(os.path.join(root, "questions", "bank.json"), encoding="utf-8"))}

raw = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else sys.stdin.read()
raw = raw.strip()
if not raw.startswith("FMGQ1:"): sys.exit("That is not a results code (it should start with FMGQ1:)")
data = json.loads(base64.b64decode(raw[6:]).decode("utf-8"))
rows = data["answers"]  # [id, ok(0/1), picked[], ms, guess(0/1), setId, ts]

def pct(a, b): return f"{100 * a // b:3d}%" if b else "  - "
def block(title, key):
    g = defaultdict(lambda: [0, 0, 0, 0])
    for qid, ok, picked, ms, guess, sid, ts in rows:
        b = bank.get(qid)
        if not b: continue
        k = key(b); g[k][0] += 1; g[k][1] += ok; g[k][2] += ms; g[k][3] += guess
    print(f"\n{title}\n  {'':10} {'done':>5} {'right':>6} {'avg s':>6} {'guessed':>8}")
    for k in sorted(g, key=lambda x: (pct(g[x][1], g[x][0]), str(x))):
        n, r, ms, gs = g[k]
        print(f"  {str(k):10} {n:5d} {pct(r, n):>6} {ms // n // 1000:6d} {gs:8d}")

n = len(rows); r = sum(x[1] for x in rows)
print(f"{n} answers, {r} right ({pct(r, n).strip()}), {sum(x[4] for x in rows)} marked as guesses")
print("sets:", sorted({x[5] for x in rows}), "| sessions:", len(data.get("sessions", [])))
block("By chapter (worst first)", lambda b: "ch " + b["c"])
block("By difficulty", lambda b: "level " + str(b["d"]))
block("By topic tag (worst first)", lambda b: b["tag"])

wrong = [x for x in rows if not x[1]]
lucky = [x for x in rows if x[1] and x[4]]
print(f"\nGot wrong ({len(wrong)}):")
for qid, ok, picked, ms, guess, sid, ts in wrong:
    b = bank[qid]
    print(f"  {qid} [{b['tag']}, L{b['d']}] {b['q'][:90]}")
print(f"\nRight but guessed ({len(lucky)}): " + ", ".join(x[0] for x in lucky))
print("\nIds to carry into tomorrow's set (--prefer):", ",".join(x[0] for x in wrong + lucky))
