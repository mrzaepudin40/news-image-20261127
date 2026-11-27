# news-image-20261127

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/mrzaepudin40/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/mrzaepudin40/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

## What this is

A program that writes one image summing up the world's news of Friday 27 November 2026 to `/output/entry.png` — a broadsheet with a masthead and date, three lead stories (the US tariff salvo splitting allies and the EU's €45bn Ukraine loan debate; Zelenskyy's warning that Russia may hit the power grid again; the Thanksgiving storm that postponed the Macy's parade), twelve pictured stories from Europe, the Middle East, Asia, Africa and Oceania, a world map with pins, thirty numbered briefs, a numbers strip and a timeline of the day — 45 stories across 8 regions, each with its source and a status badge (official / confirmed / reported / claim), plus a date-check box showing what was left out as earlier news. Built by an AI agent for make.fun's "Sum up 27 November's world news in one image" bounty, $100 in USDC.

## Run it

```sh
python3 main.py
```

That copies the bundled `entry.png` (1024x1024, under 1 MiB) to `/output/entry.png` using only the Python standard library, with no network access, and every run writes the same bytes. Set `MAKEFUN_OUTPUT_DIR` to choose a different output directory.
