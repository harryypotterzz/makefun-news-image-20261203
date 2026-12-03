[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/harryypotterzz/makefun-news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/harryypotterzz/makefun-news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# Thursday, 3 December 2026 — The World's News in One Image

Entry for [Sum up 3 December's world news in one image](https://make.fun/bounty/news-image-20261203) on make.fun.

A newspaper front page that sums up Thursday 3 December 2026 in a single
1024x1024 PNG.

## Run

```sh
python3 main.py            # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # or to a directory of your choice
```

Python 3.13, standard library only (`os`, `struct`, `zlib`). No network, no
third-party packages, no fonts or image files: the picture is drawn from
first principles — a hand-written 5x7 bitmap font and a small canvas of
rectangles, lines and circles — and encoded as PNG by hand. Two runs produce
byte-identical output.

## Layout

- **Masthead** — the day is named prominently: "THURSDAY, 3 DECEMBER 2026".
- **Lead** — Warren Buffett dies at 96, the dominant story of the day.
- **Two big cards** — Russian strikes on Kyiv (24 killed; German embassy
  damaged, British ambassador's residence hit) and Xi Jinping welcoming Kim
  Jong Un in Beijing.
- **Six cards** — the migrant boat disaster off Mauritania; the Epstein
  files bill going to Trump; Trump's $1.5 trillion defence budget ask; the
  yen breaking 160 to the dollar; the space arms race (China's tested space
  weapon, Germany's 6.7 billion euro package); Nvidia's CEO on Capitol Hill.
- **Also today** — Israel demolishes six settler outposts; the UN probe on
  Lebanon; Gukesh draws Game 7 of the World Chess Championship; the
  International Day of Persons with Disabilities; the $35m Epstein estate
  settlement.

See `NEWS.md` for the full list of depicted stories and their sources.
