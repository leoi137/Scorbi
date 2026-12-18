# 0125 · The late-crawl walks in the walk-up, on three times the test robots, and trained on to 2,000; predictions

18 December 2026, 19:14 UTC. Instance 64350780, session 2026-12-d. Written after wave d6 (0122) was read at 19:05
UTC and before any run or test below; d6's results are 0124. The GPU had been idle since 18:01 UTC.

## Why

Read from d6 (passed; walk C / `walk_late_a` / `walk_late_b` for comparison):

| Walk at 1,000 | 5 steps late, of 736 | `site_crawl2`, of 512 | Crawl at 5 steps late, of 512 | Nominal flat, of 736 |
|---|---|---|---|---|
| walk C / `late_a` / `late_b` | 264 / 584 / 606 | 493 / 408 / 384 | 157 / 368 / 374 | 736 / 672 / 704 |
| `walk_late_crawl_a` | 584 | 441 | 404 | 736 |
| `walk_late_crawl_b` | 570 | 485 | 419 | 640 |
| `walk_late_crawl_c` | 569 | 446 | 434 | 640 |

- **One seed of three meets 0117's rule (b), and it was picked on its own test.** 0119 said such a pick needs a
  tolerance test on other seeds.
- **Seeds b and c pass none of 32 at 0.7 and 0.8 mph forward on the model robot.** Seed a keeps all 736.
- **The walk-up is what a slow bus is for.** With readings 0.1 s late `walk_late_b` stops with the item within 50 and
  25 mm in 94% of walk-ups (walk C: 48%), and the kept late grab then picks up 88%. The walk-up's blind end is
  steered by crawl commands, which the late-crawl walks follow better.
- **In the late walks the crawl fell until 500 updates and came part of the way back by 1,000, while the passes at
  five steps late still rose** (0123). The same may hold past 1,000.

## Tests (no training)

- Walk-ups as 0122's (1,024 off-model robots, every robot five steps late, lens taken as 93.5 mm) with
  `walk_late_crawl_a`, `_b` and `_c` at 1,000, the pace taken as 1.23 and as 1.0; then `grab_site_blind_reach_late_d`
  five steps late from where each stopped.
- `walk_late_b`, `walk_late_crawl_a` and `_b` at 1,000 on 96 robots a command (seeds 0 to 95; the first 32 are the
  tries already read): the tolerance test five steps late (of 2,208) and `site_crawl2` (of 1,536).
- The eight networks of the export, exported again with `export.py` of `92fa682` (a grab's `policy.json` no longer
  carries the walk's command limits). No prediction.

## Runs

| Run | Task | From | Updates, seed |
|---|---|---|---|
| `walk_late_crawl_a2` | `...-Calm-Exact-Late-Crawl` | `walk_late_crawl_a` at 1,000 | 1,000, seed 1 |
| `walk_late_crawl_b2` | the same | `walk_late_crawl_b` at 1,000 | 1,000, seed 2 |
| `walk_late_crawl_c2` | the same | `walk_late_crawl_c` at 1,000 | 1,000, seed 3 |
| `walk_late_b2` (control for the crawl's share) | `...-Calm-Exact-Late` | `walk_late_b` at 1,000 | 1,000, seed 2 |

Each is the walk at 2,000 updates since walk C; each is compared with itself at 1,000. Tested as 0122's walks.

## Predictions

| Prediction | How sure |
|---|---|
| Each of the three late-crawl walks stops with the item within 50 and 25 mm in 90% or more of walk-ups at five steps late, with one of the two paces (`walk_late_b`: 94%). | 55% |
| At least one reaches 95%. | 35% |
| After the best of those walk-ups the kept late grab picks up 88% or more (after `walk_late_b`: 88.0%). | 40% |
| After every one of the six the grab falls in 5% of tries or more (after walk C on time: 3%; after `walk_late_b`: 7 to 11%). | 60% |
| On 96 robots a command `walk_late_crawl_b` still meets 0117's rule in proportion: 1,242 or more of 2,208 at five steps late and 1,389 or more of 1,536 in `site_crawl2`. | 60% |
| On 96 robots `walk_late_crawl_a` passes under 1,389 in `site_crawl2`. | 75% |
| `walk_late_crawl_a2` and `_b2` both pass 590 or more at five steps late (at 1,000: 584 and 570). | 45% |
| All three late-crawl walks pass at least as many of `site_crawl2` at 2,000 as at 1,000 (441, 485, 446). | 30% |
| `walk_late_crawl_b2` still passes none of 32 at 0.8 mph forward on the model robot. | 65% |
| `walk_late_crawl_a2` keeps all 736 on the nominal flat floor. | 50% |
| The control `walk_late_b2` passes under 424 of `site_crawl2`. | 65% |
| No walk falls in any flat test. | 80% |

**What would count as wrong.** If the late-crawl walks' walk-ups are no better than `walk_late_b`'s 94% and the grab
after them no better than 88%, the crawl commands they win back do not matter for fetching, and the crawl's share is
a matter for the remote only. If all three lose slow commands between 1,000 and 2,000, the recipe has a best length
near 1,000 and training on is not the way to the rest.

**Keeper rules, before the read.**
- Walk C stays the walk.
- `walk_late_crawl_b` at 1,000 is kept beside walk C, as the walk that met 0117's rule, only if it meets it in
  proportion on the 96 robots. If it does not, nothing of 0122 is kept.
- The walk named for a bus near 0.1 s changes from `walk_late_b` at 1,000 only to a walk (any of the seven: three
  at 1,000, four at 2,000) that passes 586 or more at five steps late, 424 or more in `site_crawl2`, and 672 or more
  on the nominal flat floor, all on the 32 robots as before. Of those that do, the one with the most in
  `site_crawl2`. The walks at 2,000 have no walk-up in this wave: one chosen from them is named "walk-up not tested".
