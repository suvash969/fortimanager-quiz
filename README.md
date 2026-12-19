# Learning Guide

A phone/desktop quiz (installable web app) for the FortiManager 7.6 Administrator course, the FortiGate 7.4 Administrator course and PowerShell for network engineers.
About 30 minutes a day, every answer explained, and a results code that tunes the next day's questions.

## Use it
1. Open the app URL in your browser. Install it: **Add to Home Screen** (iPhone Safari) or the **Install** button (Chrome/Edge).
2. Tap **Start 30-minute session**. Pick an answer, tap **Check**, read the explanation, tap **Next**.
   Tick **I'm guessing** when you are not sure (a lucky guess is still a weak spot).
3. After a session tap **Copy new results** and paste the code into the chat. It starts with `FMGQ1:`.

The **Commands** tab is a CLI cheat sheet for FortiGate, FortiManager, FortiAnalyzer, FortiSwitch and FortiAP, ordered execute, get, show, config, diagnose. Newer lists say what each command does, when to use it and how. Tap a command to copy it.

The **Notes** tab opens or downloads the FortiManager study notes PDF (`notes/`).

The **PowerShell** tab has Windows networking commands (with FortiGate SSH and REST API snippets and use cases) and an Azure networking list (`commands/powershell.json`).

Progress is stored only on your device (browser storage).

## How the question sets work
- `questions/NN.json` (FortiManager, ids like `04-12`) and `questions/fg-*.json` (FortiGate, ids like `g11-05`) `questions/ps-*.json` (PowerShell, ids like `p03-02`), `questions/fsw-*.json` (FortiSwitch, `s02-01`), `questions/fap-*.json` (FortiAP, `a02-01`) `questions/faz-*.json` (FortiAnalyzer, `l02-01`) and `questions/az-*.json` (Azure networking, `z02-01`): question packs. `tools/build.py` checks them and writes `questions/bank.json`.
- `sets/day-NN.json`: the daily sets, listed in `sets/index.json`.
- `tools/make_set.py`: builds a set from the bank (difficulty mix, chapters, favoured topics, questions to repeat).
- `tools/analyse.py`: reads a results code and shows accuracy by chapter, level and topic, the wrong answers, and the questions to repeat.

```
python tools/build.py
python tools/make_set.py --subject fg --id day-02 --title "Day 2" --n 60 --mix 1:15,2:55,3:30 --prefer 02-39,04-26
python tools/analyse.py results.txt
```

After adding questions or sets, bump `CACHE` in `sw.js` and push to `main`.

## Question format
Each row is `[id, level 1-3, topic, question, options, correct option numbers, explanation, book page]`.
More than one correct number means a "choose N" question. Options are shuffled when shown.

*Questions are written in my own words as a study aid. They are not official Fortinet exam questions.*
