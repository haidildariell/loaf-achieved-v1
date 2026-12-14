# Loaf Achieved: A Flour-Dusted Robot's First Sourdough

[![make.fun bounty](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/haidildariell/loaf-achieved-v1/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/haidildariell/loaf-achieved-v1/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

A tiny earnest kitchen robot lost its fight with the flour bag — face and
apron dusted white, one glowing eye squinting with pride — and hoists its
first sourdough overhead on a wooden board. The loaf is hilariously
lopsided, sagging and sliding off the board's edge, while the robot beams
underneath it in a warm, sunlit kitchen.

Entry for the make.fun bounty:
https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7

## How it works

`main.py` draws the whole scene procedurally with Pillow — layered shapes,
soft shading, flour clouds and drifting particles — fully self-contained
with no external files, fonts, or network access. It is deterministic
(fixed seed) and writes a 1024x1024 PNG to `/output/entry.png`, with a
best-effort local copy next to the script.

## Run

```sh
python3 main.py
```
