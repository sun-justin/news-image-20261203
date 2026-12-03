# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/sun-justin/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/sun-justin/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A program that draws a newspaper front page summing up the world news of
Thursday 3 December 2026 (1024x1024 PNG).

## What it draws

**THE WORLD TODAY — Thursday 3 December 2026**: 42 dated stories across
9 regions:

- Lead: Warren Buffett dies at 96, closing a six-decade run at Berkshire
  Hathaway.
- Lead: an Israeli strike on a Gaza clinic kills two Doctors Without
  Borders staff.
- Lead: Kim Jong Un arrives in Beijing by armoured train for his first
  state visit to China.
- Briefs: a 7.5 quake near Alaska's Aleutian Islands with a tsunami
  warning; a 6.8 quake in southern Mexico; 10 in of rain in Thousand
  Oaks, one missing, 16 people and 11 pets rescued in Camarillo; Michael
  Caine dies at 93; a UN report says Israel committed war crimes in
  Lebanon; Iran 'used Starlink' in attacks on US forces; the Sensex
  closes at 83,630.69, down 1.01%; a Myanmar bus crash kills 24; a Cairo
  tanker fire kills 31; DR Congo halts cobalt exports; AI agents pass
  28 of 48 FrontierCS 2 challenges; and 30 more.
- A stats strip (42 stories, 9 regions, quakes 7.5 & 6.8, Buffett 96,
  Caine 93, 24 killed in Myanmar, 31 killed in Cairo, 10 in of rain,
  16 rescued) and a markets strip (S&P 500 7,383.2, 10-yr 5.076%, gold
  $3,686.30, Brent $91.30, Bitcoin $59,398.62, Sensex 83,630.69).
- No world map: earlier finals judged our maps distorted, so the space
  goes to more briefs instead.

Every number that appears twice comes from one single source in the code
and is asserted consistent before rendering.

## Run

```sh
python3 main.py            # writes /output/entry.png
ENTRY_OUT=entry.png python3 main.py
```

Python 3 stdlib + Pillow, no network, no clock. Two runs are
byte-identical. Output: 1024x1024 PNG, under 1 MiB.
