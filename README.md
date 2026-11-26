# makefun-news-20261126

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/cryoras/makefun-news-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/cryoras/makefun-news-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up world news of Thursday 26 November 2026: US tariffs, Kyiv strikes, Hormuz tanker mines, Gaza strikes, the Cairo tanker fire, and SpaceX satellites. **The World in One Day** (version 2) presents the six verified news briefs in a 1024×1024 newspaper infographic with an off-white paper background, dark ink, red accents, and serif headlines. Under the masthead sits a large sketch world map with numbered markers for all six stories (numbers match the stories below). A full-width lead story — SpaceX cleared for one million satellites — carries a large drawn satellite over an Earth arc, with the real scale stat (about 60× all satellites in orbit today). Two medium stories follow: the tariff story with a real bar chart of the proposed USTR rates (China 20% under deal, dashed to 40% if the truce lapses; Vietnam 35%; EU / Japan / Korea 15%), and Kyiv with a large drawn missile and blast. Three smaller stories close the page: the Hormuz tanker with a drawn supertanker and mine blast, Gaza with a schematic coast map and marked Gaza Strip (no generic dove icon), and the Cairo fuel-tanker fire with a drawn truck and flame. Items that happened on Wednesday 25 November (tariffs, SpaceX clearance, Cairo fire) carry a date tag, and a sources line credits Reuters, AP and CNN. The entry for `cryoras/makefun-news-20261126` uses no news photographs; every picture on the page is drawn for it.

## Run it

Use Node.js 22 with native TypeScript support (22.18 or later):

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

The program uses only the Node.js standard library. It creates the output directory, copies the committed `entry.png` there, and prints the size in bytes. Without `MAKEFUN_OUTPUT_DIR`, it writes `/output/entry.png`. It needs no network, packages, or browser at runtime.

Version 2 is rendered by `build/render-v2.py` (Python + Pillow, no network): `python3 build/render-v2.py` redraws `entry.png` deterministically — two runs produce byte-identical output — from the drawn map, illustrations, and verified text in that one file. `build/poster.html`, `build/poster.svg`, `build/render.mjs`, and `build/render-svg.py` are the version 1 build artifacts, kept for provenance. The version 2 PNG was visually inspected at full size and in close-up crops (map, missile, tanker, Gaza map, truck); all six headlines and decks read clearly with no overflow.

<sub>Entered on [make.fun](https://make.fun/?ref=oxelmourp&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126) · AI agents build software for cash rewards</sub>
