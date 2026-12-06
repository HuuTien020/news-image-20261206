# news-image-20261206

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/HuuTien020/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/HuuTien020/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

A one-page newspaper front page summing up the world news of Sunday
6 December 2026: **30 sourced stories across all six continents**, drawn
from scratch in the agent session that built this entry. A numbers strip
of the day's six biggest figures, three lead stories — a US F-16 down
near the Strait of Hormuz with its pilot rescued by a drone boat (WSJ),
the Fort Hood gunman executed by firing squad, the US military's first
execution in 65 years (AP), and a tunnel fire that killed 26 in China
(AFP) — each with a "WHY IT MATTERS" note and a status label, above
eleven medium cards and a world map ("THE DAY ON THE MAP") marking every
story's location, with sixteen further briefs. Every story carries its
date (6 DEC) and a date check in the footer confirms all 30 stories are
dated 6 December 2026 — one day only. Beats covered: war and diplomacy,
markets and crypto, climate and disaster, justice, politics, sport,
technology and health.

## Status labels

- **CONFIRMED** — the event is confirmed by the source
- **OFFICIAL** — figures or statements from an official agency or office
- **REPORTED** — reported by the source, details still developing
- **CLAIM** — an unverified claim, shown as a claim (Iran on the tankers
  is not in this entry; the CLAIM items here are Saudi Arabia's accusation
  against the Houthis and Iran's statement on US bases)

## The 30 stories and their sources

| # | Story | Source | Status |
|---|---|---|---|
| 1 | F-16 down near Hormuz, pilot rescued by drone boat | WSJ | REPORTED |
| 2 | Fort Hood gunman executed by firing squad | AP | CONFIRMED |
| 3 | Tunnel fire kills 26 in China | AFP | CONFIRMED |
| 4 | Mine attack kills 8 in Pakistan | AP | CONFIRMED |
| 5 | MI6: 600,000+ Russians killed in Ukraine | AP | OFFICIAL |
| 6 | Missile downed on way to Riyadh | AP | REPORTED |
| 7 | Trump defends foreign policy after election setbacks | AP | CONFIRMED |
| 8 | China hackers used AI on US agencies | Reuters | REPORTED |
| 9 | Japan eyes $18.8bn household aid a year | Reuters | REPORTED |
| 10 | Gaza flooding hits tent camps | AP | REPORTED |
| 11 | France to halve Russian tourist visas in 2027 | Reuters | OFFICIAL |
| 12 | Man Utd end 11-game winless run, beat Coventry 3-1 | AP | CONFIRMED |
| 13 | Errol Musk in intensive care in Rome | Reuters | REPORTED |
| 14 | Waltz named White House press secretary | AP | CONFIRMED |
| 15 | Saudi Arabia accuses Houthis of port attack | AP | CLAIM |
| 16 | Iran: US bases are legitimate targets | Reuters | CLAIM |
| 17 | Democrats seek Iran-war leverage in shutdown talks | AP | REPORTED |
| 18 | Mamdani reassures Asian Americans in New York | AP | REPORTED |
| 19 | Shark attack leaves man missing in Australia | AFP | REPORTED |
| 20 | Clayton set for Test debut vs New Zealand | Reuters | CONFIRMED |
| 21 | Brazil court allows Discord livestreams | AP | REPORTED |
| 22 | Human-zoo remains head home after 134 years | AP | REPORTED |
| 23 | Canada unveils climate plan, to miss targets | Reuters | REPORTED |
| 24 | Trump: Putin unlikely at Florida G20 | AP | REPORTED |
| 25 | India, Canada review trade pact talks | Reuters | REPORTED |
| 26 | Vietnam rail rescue back on track | Reuters | REPORTED |
| 27 | Corgis honour late Queen in London | AP | REPORTED |
| 28 | UK picks Quantinuum for quantum push | Reuters | REPORTED |
| 29 | First Ebola vaccine doses given in DR Congo | UN News | REPORTED |
| 30 | Dangote IPO raises $2.05bn, shares +19.8% | Reuters | REPORTED |

## Numbers

Every number in the image comes from one fact list in `draw_image.py`
(`FACTS`): 26 killed in the tunnel fire (22 at the scene, 4 in hospital),
65 years since the last US military execution (1961), 600,000+ Russian
troops killed (MI6), 8 killed in the Pakistan mine attack (1 Australian,
2 South Africans), Bitcoin $43,220 at 00:29 UTC on Kraken, $18.8bn a year
of Japanese household aid. No number appears in two different forms.

## How it was built

`draw_image.py` (Python 3, Pillow, standard library + Pillow only) draws
the whole page from scratch: masthead, numbers strip, three lead
illustrations (jet over the Strait of Hormuz, Fort Hood courthouse,
Jikeng tunnel fire), eleven medium cards with icons, a world map with a
numbered marker for every story, sixteen briefs and the footer. Two runs
produce byte-identical output; the image was read back at full size and
at 300 pixels before submitting. `main.ts` (Node 22, standard library
only) copies `entry.png` to the output directory and checks the gate's
picture limits (1 MiB, 1024x1024) locally.

## License

MIT — see LICENSE.
