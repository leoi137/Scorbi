# 0127 · Four more seeds of the late-crawl walk to 2,000; and the walks at 2,000 in the walk-up and on three times the test robots; predictions

18 December 2026, 20:58 UTC. Instance 64350780, session 2026-12-d. Written after wave d7 (0125) was read at 20:56
UTC and before any run or test below; d7's results are 0126. The GPU had been idle since 20:40 UTC.

## Why

Read from d7 (passed; at 1,000 for comparison in brackets):

| Walk at 2,000 | 5 steps late, of 736 | `site_crawl2`, of 512 | Nominal flat, of 736 | House falls, of 4,096 |
|---|---|---|---|---|
| `walk_late_crawl_a2` | 581 (584) | 500 (441) | 736 (736) | 913 (840) |
| `walk_late_crawl_b2` | 607 (570) | 492 (485) | 640 (640) | 952 (836) |
| `walk_late_crawl_c2` | 623 (569) | 470 (446) | 640 (640) | 947 (797) |
| `walk_late_b2`, the control | 656 (606) | 443 (384) | 640 (704) | 781 (991) |

- **One seed of three gives a walk with everything**: `walk_late_crawl_a2` passes 500 of the website's slow commands
  (walk C: 493), all 736 on the nominal flat floor and 581 at five steps late. By 0125's rule it is not named the
  slow-bus walk: 5 tries short of 586. It has no walk-up and only 32 robots a command.
- **The other two, and the control, fail 0.7 and 0.8 mph forward on the model robot**, all 32 tries of each. One seed
  of three is not a recipe.
- **At 1,000 the walk-up told the seeds apart where the tolerance test did not**: with readings 0.1 s late
  `walk_late_crawl_a` and `_b` stop with the item within 50 and 25 mm in 98 and 99% of walk-ups, `_c` in 44%.

## Tests (no training)

- Walk-ups as 0125's (1,024 off-model robots, every robot five steps late, lens taken as 93.5 mm, pace 1.23) with
  `walk_late_crawl_a2`, `_b2`, `_c2` and `walk_late_b2`, then `grab_site_blind_reach_late_d` five steps late from
  where each stopped. `walk_late_crawl_a2` also on time.
- `walk_late_crawl_a2` and `walk_late_b2` on 96 robots a command (seeds 0 to 95; the first 32 are the tries already
  read): the tolerance test five steps late (of 2,208) and `site_crawl2` (of 1,536).

## Runs

| Run | Task | From | Updates, seed |
|---|---|---|---|
| `walk_late_crawl_d` | `...-Calm-Exact-Late-Crawl` | walk C at 1,000 | 2,000, seed 4 |
| `walk_late_crawl_e` | the same | the same | 2,000, seed 5 |
| `walk_late_crawl_f` | the same | the same | 2,000, seed 6 |
| `walk_late_crawl_g` | the same | the same | 2,000, seed 7 |

Each is tested at 1,000 and at 2,000 as 0122's walks. They are not quite the first three again: those were trained
in two runs of 1,000, the second starting from the first's checkpoint with a new run of random numbers. The control
for the crawl's share stays `walk_late_b2`.

## Predictions

"Good" is a walk at 2,000 that meets 0117's rule (414 or more at five steps late, 463 or more in `site_crawl2`) and
passes 672 or more on the nominal flat floor. Of the first three, `a2` is good; `b2` and `c2` fail the flat floor.

| Prediction | How sure |
|---|---|
| At least one of the four new seeds is good at 2,000. | 65% |
| Two or more are. | 30% |
| At least two of the four pass none of 32 at 0.8 mph forward on the model robot at 2,000. | 60% |
| All four pass 463 or more of `site_crawl2` at 2,000 (the first three: 500, 492, 470). | 50% |
| All four pass 560 or more at five steps late at 2,000 (the first three: 581, 607, 623). | 65% |
| Every one of the four passes more of `site_crawl2` at 2,000 than at 1,000. | 55% |
| `walk_late_crawl_a2`'s walk-up at five steps late: 95% or more within 50 and 25 mm (at 1,000: 97.6%). | 60% |
| The kept late grab after it picks up 89% or more (at 1,000: 90.7%). | 50% |
| `walk_late_crawl_c2`'s walk-up at five steps late is still under 70% (at 1,000: 43.5%). | 55% |
| On 96 robots a command `walk_late_crawl_a2` passes 1,758 or more of 2,208 at five steps late (586 of 736 in proportion; `walk_late_b` at 1,000: 1,825). | 40% |
| On 96 robots it passes 1,440 or more of 1,536 in `site_crawl2` (on 32: 500 of 512). | 60% |
| No walk falls in any flat test. | 80% |

**What would count as wrong.** If none of the four new seeds is good at 2,000, `walk_late_crawl_a2` is a lucky seed
and the recipe (half the commands a crawl, 2,000 updates) does not make a slow-bus walk that keeps the fast walk: the
sideways drift at 0.7 mph has to be found and trained against, not sampled around. If `a2`'s walk-up is under 90%,
the tolerance test and `site_crawl2` together do not say what a walk-up needs.

**Keeper rules, before the read.**
- Walk C stays the walk. `walk_late_crawl_b` at 1,000 stays kept beside it (0126).
- The walk named for a bus near 0.1 s changes from `walk_late_b` at 1,000 to `walk_late_crawl_a2` only if, on the 96
  robots, `a2` passes 1,758 or more of 2,208 at five steps late and 1,272 or more of 1,536 in `site_crawl2` (0125's
  586 and 424 in proportion), and its walk-up at five steps late is 94% or more within 50 and 25 mm with the grab
  after it picking up 88% or more (`walk_late_b`'s). Its 736 on the nominal flat floor is already read.
- A new seed takes that name from whichever holds it only by 0125's numbers on 32 robots (586, 424, 672) with more
  in `site_crawl2` than the holder on 32 robots; it has no walk-up in this wave and would be named "walk-up not
  tested".
- The recipe counts as found if four or more of the seven seeds are good at 2,000.
