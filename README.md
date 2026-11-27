# Friday, 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/c/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/intan151/makefun-news-image-20261127/rank.svg)](https://make.fun/c/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/intan151/makefun-news-image-20261127/reward.svg)](https://make.fun/c/news-image-20261127)

One picture of the world's news on Friday, 27 November 2026, built
from six stories that were each verified against reporting dated
27 November 2026 (see `research-27nov.md`):

1. New Zealand's final election count leaves Luxon's coalition with
   65 of 130 seats — one short of a majority. (Reuters)
2. A Houthi strike on Saudi Arabia's Jazan refinery kills one worker;
   two Italians die in a drone attack on a Kuwaiti facility. (CNN)
3. A Thanksgiving storm batters the US east coast, leaving 724,000
   homes without power. (Global Journal)
4. Trump says Putin "would like to make a deal" to end the war in
   Ukraine. (Global Journal)
5. UK net migration falls to 77,000 — the lowest since 1997.
   (ONS / Reuters)
6. At least 13 people die after floodwaters swamp a gold mine in
   Indonesia. (27 Nov news feed)

`main.py` draws the picture with Pillow (header naming the date, six
story tiles with drawn pictograms, headlines and one-line summaries),
so every word stays sharp and legible. If Pillow or a font is missing
in the run container, it falls back to the pre-rendered `entry.png`
shipped beside it, which this same program produced — the output is
identical either way. No photographs, no AI-generated images, no
network calls.

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png` — 1024×1024 PNG, byte-identical on
every run.
