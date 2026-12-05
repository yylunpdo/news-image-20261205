# news-image-20261205 — The World Today: Saturday 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/yylunpdo/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/yylunpdo/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

One image that sums up the world's news of Saturday 5 December 2026,
drawn entirely by `main.py` (Python 3.13, standard library only — no
Pillow, no assets, no network).

## The image

A huge military jet flies low over Havana at sunset, coming straight
toward the viewer, while crowds on the Malecon look up with raised arms.
Cuba condemned the airspace violation after military jets flew over
Havana — the day's lead story, in bold Caribbean colours (turquoise
sea and sky, sunset orange).

Below the scene, a ticker carries the day's other eleven stories:

1. **Cuba jet over Havana** — Cuba condemns airspace violation
2. **RBI +50bps to 6%** — India's central bank raises rates
3. **4 cheetah cubs in Kuno** — four cubs born in Kuno National Park
4. **Sarov fire kills 5** — fire in Sarov, Russia, kills five
5. **Kyiv strikes: 25 dead** — strikes on Kyiv kill 25
6. **Bolton jailed 6 months** — John Bolton jailed for six months
7. **Papua toll 62** — death toll in Papua reaches 62
8. **AI principles unveiled** — new AI principles announced
9. **Gukesh draws game 9** — Gukesh draws game 9 of his match
10. **Kim ends China visit** — Kim Jong Un wraps up his China visit
11. **UN appeals $2.8B** — UN appeals for $2.8 billion in aid
12. **El Nino into 2027** — El Nino expected to last into 2027

## How to run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` — a 1024x1024 PNG, under 1 MiB. The program is
fully deterministic: two runs write byte-identical files.

## How it is drawn

`main.py` contains its own tiny graphics stack: an RGB canvas with
rectangles, lines, discs, ellipses and scanline polygon fills; a hand-made
5x7 bitmap font; and a PNG encoder built on `zlib` (filter none, fixed
compression level). Nothing is read from disk and nothing is random, so the
output bytes never change between runs.
