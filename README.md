# The Day in One Page — Thursday 3 December 2026

[![make.fun bounty](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/yiw8551/news-image-20261203-v2/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/yiw8551/news-image-20261203-v2/reward.svg)](https://make.fun/bounty/news-image-20261203)

One image that sums up the world's news of **Thursday 3 December 2026**:
52 stories across 13 regions, 14 hand-drawn scenes, a numbers strip, a world
map with red dots, an "AND ALSO" list of the rest of the day, and a DATE CHECK
box that honestly dates the adjacent-day stories it carries.

**Leads:** Kyiv counts 24 dead in Russian strikes · Warren Buffett dies at 96
(1930–2026) · a second storm floods 20,000+ tents in Gaza. Also inside:
Europa Clipper's Earth flyby tonight, Estonia sealing its Russia border, Spain
turning right, Gukesh's Game 8, Eisenkot's 48 seats, missile debris over
Riyadh, a record 1.5M displaced in Haiti, November passing 2°C, the UN's
famine warning, and the Pope condemning church arson.

Entry for the [make.fun news-image-20261203 bounty](https://make.fun/bounty/news-image-20261203)
($100, top 50 paid). The program is pure standard-library Python: `main.py`
only copies the pre-rendered `entry.png` to the output path. `render.py`
draws the whole page from scratch — a hand-built stroke font, flat vector
scenes, and a PNG writer using only `zlib` and `struct`. No photographs:
every scene is a hand-drawn illustration.

## Run

```sh
python3 render.py entry.png   # rebuild the image (deterministic)
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`entry.png` is 1024×1024 and under 1 MiB.
