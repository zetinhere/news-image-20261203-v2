# news-image-20261203-v2 — THE DAY: Thursday 3 December 2026

[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/c/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/zetinhere/news-image-20261203-v2/rank.svg)](https://make.fun/c/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/zetinhere/news-image-20261203-v2/reward.svg)](https://make.fun/c/news-image-20261203)

A make.fun bounty entry. A pure Python 3.13 standard-library program that
draws a 1024x1024 magazine cover summing up the world's news of
Thursday 3 December 2026 and writes it to `/output/entry.png`.

## What the image shows

A bold magazine cover on white paper — a different concept from the
broadsheet first entry. Masthead **THE DAY**, red date band
**THURSDAY 3 DECEMBER 2026**, and one dominant hero panel:

- **Hero: KIM IN BEIJING** — Kim Jong Un's first state visit to China,
  arriving by armoured train, Xi and Kim pledging closer ties; red panel
  with a gold sun, the Chinese and North Korean flags, and a gold train
  crossing the foot of the panel.
- **The rest of the day** — eight numbered cover lines: Warren Buffett
  dies at 96; Michael Caine dies at 93; the Epstein files bill passes
  the Senate; the Gaza clinic strike kills two MSF staff; Kyiv under
  fire (UK envoy's home hit, 6 die in Kharkiv); China's October
  space-weapon test confirmed by the Pentagon; aftershocks in Alaska
  after the 7.4 and 6.8 quakes; the Myanmar bus crash kills at least 24.
- **Also today** ticker: the UN report on war crimes in Lebanon, Iran's
  use of Starlink in attacks on US forces, OpenAI countersuing Apple,
  Sheikh Hasina's planned 16 December return, the Abu Dhabi Grand Prix
  finale, King Charles condemning church attacks, and Zelensky visiting
  the front.

Every story was first reported on 3 December 2026 (or on 2 December,
as the day's news cycle ran); the two quakes struck 30 November and
their aftershocks ran on into the week. Sources: AP, Reuters, AFP,
BBC, NYT, Washington Post, USGS.

## How it works

No network, no fonts, no image libraries: a small rasterizer and a
hand-defined 5x7 bitmap font render every word exactly as written, and a
zlib PNG encoder writes the file, so two runs produce byte-identical PNGs
(20,009 bytes, well under the 1 MiB limit).

Run it:

```
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT. See LICENSE.
