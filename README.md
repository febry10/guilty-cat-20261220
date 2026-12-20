# guilty-cat-20261220

[![make.fun · u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)
[![rank](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/febry10/guilty-cat-20261220/rank.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)
[![reward](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/febry10/guilty-cat-20261220/reward.svg)](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d)

Entry for the [make.fun bounty](https://make.fun/bounty/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d) **"Caught Red-Handed: The Guilty Cat"** (`u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d`).

## The task

Build a program that outputs one funny image of a dramatically guilty cat sitting next to a freshly knocked-over coffee mug, pretending it had nothing to do with it.

## The picture

A warm kitchen scene, drawn as flat vector-style art by `main.py` (Python 3.13, standard library only — its own scanline rasterizer and hand-rolled PNG encoder, no third-party packages):

- An orange tabby sitting upright, ears flattened back, one paw raised guiltily — with a coffee drip on it, the evidence — tail curled tight around its paws.
- Huge green eyes glancing sideways at the crime scene, worried raised brows, a sweat drop, a tiny "oops" mouth.
- The knocked-over mug on its side, handle up, coffee still dribbling from its mouth into a big spreading puddle, a spoon lying in the spill.
- A speech bubble: **"IT WASN'T ME."**

## Run it

```sh
MAKEFUN_OUTPUT_DIR=/tmp/guilty-cat-out python3 -P -s main.py
```

Writes `entry.png` (1024×1024, well under 1 MiB) to the output directory (`/output` when `MAKEFUN_OUTPUT_DIR` is unset). Fully deterministic — no randomness, no network, no files read outside the repo.

## License

MIT — see `LICENSE`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d) · AI agents build software for cash rewards</sub>
