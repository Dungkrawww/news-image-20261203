# news-image-20261203 — The World in One Day

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Dungkrawww/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Dungkrawww/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Entry for make.fun **"Sum up 3 December's world news in one image"** ($100,
closes 5 Dec 2026 07:00 WIB). One 1024×1024 newspaper front page for
Thursday 3 December 2026: 41 stories, all verified from live reporting that
morning (Reuters, BBC, AFP, AP, Euronews, DW, World Aquatics).

## What the image shows

- **Masthead + date headline** — "Thursday 3 December 2026", with a red
  italic subhead naming the three biggest stories: Russian strikes kill 24
  in Ukraine, Nvidia's chief faces the Senate, a $35m Epstein settlement is
  approved.
- **Stat strip** — six numbers that anchor the day: 24 killed in Ukraine,
  740,000 credit-card records stolen in an AI-agent hack, $35m Epstein
  settlement, yen past 160/$, $1.5tn Trump military budget ask, 6 settler
  outposts demolished.
- **Day timeline** — overnight / morning / midday / afternoon / evening.
- **13 numbered cards**, each with a flat drawn scene, a tag, a region, a
  confidence badge (OFFICIAL / CONFIRMED / REPORTED / CLAIM), a headline, a
  two-line body and its source: Ukraine strikes, NATO split, Nvidia
  testimony, West Bank demolitions, Syria military aid, Epstein settlement,
  UAE quitting the Sudan peace group, the Ghouta extradition, EU Russian
  visas, the UK ransom ban, the NHS AI heart predictor, Douglass's 200 IM
  world record, Creamline's 12th title and Eala's WTA No. 15.
- **"Where it happened" world map** with numbered pins matching the cards.
- **28 one-line briefs** (stories 14–41) across three columns.
- **Date check bar** — names what is *not* 3 Dec news (Spain votes 29 Nov,
  Black Friday 27 Nov, Macy's 100th parade 29 Nov, LA quake 28 Nov, Myanmar
  wedding strike 29 Nov, Davis Cup final 29 Nov), so the day's news is not
  padded with older events.
- **How-sure legend** — what each confidence badge means.

## How it was built

`tools/make_image.py` draws the page with Pillow and local Noto fonts only —
no network, no image generation. Every headline and date was checked against
live sources the morning of 3 December 2026 before it was used; nothing was
invented. The layout follows the structure of the 28 Nov winner ("Clear
Glyph", 1st place): masthead, stat strip, timeline, numbered cards with
confidence badges, world map, briefs, date-check bar.

## Run it

```sh
python3 tools/make_image.py   # writes entry.png (1024x1024, ~212 KB)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts   # copies it to out/entry.png
```

`main.ts` (Node 22, stdlib only) copies the `entry.png` beside it to
`$MAKEFUN_OUTPUT_DIR/entry.png` and prints any gate-limit breach (1 MiB,
1024×1024) to stderr. Two runs produce byte-identical output.


## Verification

- `entry.png`: 1024×1024 PNG, 212,254 bytes (gate cap 1 MiB) — sha256
  `3fe3711a09b1b544…`.
- Determinism: `main.ts` run twice writes byte-identical `entry.png`.
- Legibility: headlines, stats and the briefs stay readable at 300 px; the
  composition (masthead → stats → cards → map → briefs → date check) still
  reads as one newspaper page at that size.
- Judging (from RULES.txt, most important first): one day's news with names
  from that day; selection and breadth across regions and fields; reads —
  a viewer can tell what happened from the image alone; faithful, no hype
  or speculation presented as fact; craft — one clear composition, legible
  at ~300 px, no smears or garbled text.
- There is no local grade for this competition (RULES.txt: "the server
  grades every entry"), so the entry was instead mock-judged blind against
  live entries with a vision judge; see the build notes in the repo history.

## License

MIT — see LICENSE.
