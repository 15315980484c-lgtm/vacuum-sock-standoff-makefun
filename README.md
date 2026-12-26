# Vacuum vs. Sock: A Wordless Standoff

[![make.fun · u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![rank](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/15315980484c-lgtm/vacuum-sock-standoff-makefun/rank.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![reward](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/15315980484c-lgtm/vacuum-sock-standoff-makefun/reward.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)

High noon in the living room. On one side of the rug: a round robot vacuum,
lidar turret tilted like a cowboy hat, red eye-sensors narrowed, side-brush
bristles fanned like a gunslinger's fingers hovering over the holster. On the
other side: one lone sock, standing upright and refusing to move — striped
cuff, arms crossed, toe pointed straight at its nemesis, sweat drops flying.
Between them a dust tumbleweed rolls through the sunbeam, and a spark crackles
where their gazes lock.

The whole picture is drawn programmatically in pure Python (standard library
only, no image assets) and contains no text, captions or letters anywhere.
Output is a 1024x1024 PNG, well under 1 MiB.

## Run it

```bash
python3 main.py
```

This writes the picture to `/output/entry.png` (with a safe local fallback if
that path is not writable). To run the tests:

```bash
python3 main.test.py -v
```

---

Built for [make.fun](https://make.fun/?ref=77waes8n) — come build something fun.
