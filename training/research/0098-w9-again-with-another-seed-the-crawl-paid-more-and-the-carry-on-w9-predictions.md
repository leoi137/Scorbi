# 0098 · W9 again with another seed, the crawl paid more, and the carry on W9; predictions

11 December 2026, 15:40 UTC. Instance 64350780. GPU hours of session 2026-12-b: 29.6 of 42.

## Why

0097: W9 (`flat_rest2_site_a` at 1,500) is the first walk that rests on four feet after a stop in the website's cone,
and it passes everything else of mine. It is one seed; it stands still told 0.02 m/s and half the time told 0.03; and
if it becomes the walk, the carry needs it inside.

## Runs

- **W11. `flat_rest2_site_b`**: W9's recipe (from W4 at 1,500, 1,500 updates), seed 2.
- **W10. `flat_rest2_site_crawl_a`**: from W9 at 1,500, 1,000 updates of task
  `Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl`: `share_of_asked_speed` paid 2 a second, not 0.5. Commands at the
  0.02 m/s floor are about one in a hundred, so the pay for each has to be worth it.
- **C2. `carry_match_w9_a`**: X's task with W9 frozen inside, held states of `grab_site_b`, 1,000 updates, seed 1.

Each walk: house ground, flat test at 500, 1,000 and its last update, and in the website's cone the look, the crawl
and the stop. All trained 5 updates with 512 robots.

| Prediction | How sure |
|---|---|
| W11 stopped in the website's cone: four feet in 350 of 384 or more. | 70% |
| W11 passes the whole flat test at 1,500 and the 288 in the website's cone. | 55% |
| W10 told 0.03 m/s: 28 of 32 or more walk (W9: 17). | 50% |
| W10 told 0.02 m/s: 16 of 32 or more walk (W9: 0). | 35% |
| W10 keeps W9's stop (350 of 384 or more) and the whole flat test. | 60% |
| C2 at 10 s within 3 points of X's 87.1%; at 20 s both turns under 60%. | 65% |

**What would count as wrong.** W11 back on three feet after a stop: W9 is a lucky seed and not yet a recipe. W10
crawling and no longer resting: a walk that is paid to creep at a tenth of a mile an hour does not want to stop, and
the floor of the commands is to be left where the live walk has it.

## Added 15:45 UTC, before any result: a fourth run, queued behind W10

- **W12. `flat_rest2_site_a2`**: W9 trained on from 1,500 for 1,500 more updates of its unchanged task, seed 1. Starts by
  itself when W10's lane is done.

| Prediction | How sure |
|---|---|
| W12 at its 1,500 keeps the stop (350 of 384 or more) and the whole flat test. | 65% |
| W12 on the house ground falls more than W9's 750, by 100 or more (3,000 updates off it). | 55% |
