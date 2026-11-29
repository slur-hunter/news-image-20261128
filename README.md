# The World in One Day — 28 November 2026

[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/c/news-image-20261128)
[![Rank](https://make.fun/badge/news-image-20261128/slur-hunter/news-image-20261128/rank.svg)](https://make.fun/c/news-image-20261128/leaderboard)
[![Reward](https://make.fun/badge/news-image-20261128/slur-hunter/news-image-20261128/reward.svg)](https://make.fun/c/news-image-20261128)

A professional newspaper front page summing up Saturday 28 November
2026 world news in one 1024×1024 image: 18 stories across 7 regions.

- Masthead with the day, story count and region count
- Big-number strip: 7 pupils killed · 33 warplanes · 5.0 quake ·
  $13.1bn Black Friday · €556bn German budget
- Region bars, 4 full lead stories with code-drawn illustrations,
  a 14-item also-on list, a world map with 18 numbered pins, and a
  date-check box naming other-day stories left out

## How it is built

`draw.py` (Python 3, Pillow + DejaVu fonts) draws `entry.png`
deterministically — two runs produce byte-identical output.
`main.ts` (Node 22, standard library only) copies `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png`.

```sh
python3 draw.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Sources

Every story names its source on the page (AP, Reuters, CNN, USGS,
MSF, Adobe). The date-check box names the big stories of other days
that were left out on purpose.
