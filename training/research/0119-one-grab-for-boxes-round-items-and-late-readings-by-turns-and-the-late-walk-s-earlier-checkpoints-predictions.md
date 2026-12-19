# 0119 · One grab for boxes, round items and late readings, by turns; and the late walk's earlier checkpoints; predictions

18 December 2026, 14:32 UTC. Instance 64350780, session 2026-12-d. Written after the waves of 0116 and 0117 were read
at 14:31 UTC (their results are the next two notes) and before any run or test below. The GPU had been idle since
14:05 UTC.

## Why

- **Three grabs where the robot needs one.** `grab_site_blind_reach_late_d` (kept, 0118) holds boxes with readings
  0.1 s late. `grab_round_blind_reach_real_d` picks up 89% of round items on off-model robots and still holds 83% of
  the boxes; it has never met readings more than one step late. Boxes and capsules cannot share a run (Newton wants
  the same shapes in every world), so one network can only meet both in turns.
- **The late walks pass 584 and 606 of 736 with readings five steps late (walk C: 264) and lose 85 and 109 of walk
  C's 493 slow commands on the model robot.** 0117's rule does not keep them. Training on alone costs slow commands
  (0108: 47 in 1,000 updates), so an earlier checkpoint may have most of the gain and less of the cost.

## What is new

`Scorbi-Grab-Round-Blind-Reach-Late`: the round task on off-model robots with readings 0 to 5 steps late.

## Tests (no training)

| Network | Test |
|---|---|
| `grab_site_blind_reach_late_d` (kept) | the round items on off-model robots, as the task has them and every robot five steps late |
| `grab_round_blind_reach_real_d` | the round items and the boxes, every robot five steps late |
| `walk_late_a`, `walk_late_b` at 100, 200, 300, 500 and 750 updates | `site_crawl2` on the model robot (walk C: 493 of 512); the tolerance test with every robot on time and five steps late |

## Runs

| Run | Task | From | Updates, seed |
|---|---|---|---|
| `grab_round_blind_reach_late_d` | `Scorbi-Grab-Round-Blind-Reach-Late` | `grab_site_blind_reach_late_d` at 1,000 | 1,000, seed 1 |
| `grab_site_blind_reach_late_dr` | `Scorbi-Grab-Site-Blind-Reach-Late` (boxes): the turn back | `grab_round_blind_reach_late_d` at 1,000 | 500, seed 1 |
| `grab_site_blind_reach_late_d2` | `Scorbi-Grab-Site-Blind-Reach-Late`: the control | `grab_site_blind_reach_late_d` at 1,000 | 1,000, seed 1 |

Each is tested on the boxes (off-model robots: every robot on time, five steps late, and the tolerance reach test
of 0113) and on the round items (off-model robots as the task has them, with 64 tries recorded, and five steps late).

## Predictions

Off-model robots throughout. "Tol" is the tolerance reach test of 0113 on the boxes.

| Prediction | How sure |
|---|---|
| The kept late grab, untrained for them, picks up 74 to 84% of the round items (`reach_real_d`: 79%). | 65% |
| `grab_round_blind_reach_real_d` holds under 60% of the round items to the end at five steps late (80% as its task has them). | 55% |
| `grab_round_blind_reach_late_d` picks up 85% or more of the round items. | 60% |
| It holds 75% or more of them to the end at five steps late. | 50% |
| It holds 80% or more of the boxes in tol (the round grabs of 0116: 83 and 85%). | 55% |
| After the turn back, `late_dr` holds 87% or more of the boxes in tol (`reach_late_d`: 90%). | 50% |
| After the turn back it still picks up 83% or more of the round items. | 45% |
| The control holds within 3 points of `reach_late_d`'s 90% in tol. | 60% |
| `walk_late_a` and `_b` both pass 450 or more of 736 at five steps late by 200 updates. | 50% |
| Both pass 470 or more of 512 in `site_crawl2` at 100 updates. | 50% |
| There is one checkpoint number of the five at which both seeds pass 414 or more at five steps late and 463 or more in `site_crawl2` (0117's rule). | 35% |

**What would count as wrong.** If the turn back takes the round items under 75% picked up, turns do not keep both,
and the robot needs two grab networks chosen by what the detector says the item is, or a task with a box and a
capsule in every world. If no checkpoint of the late walks keeps the slow commands, lateness and the crawl pull
against each other in this task, and the next thing to try is the task with more slow commands in it.

**Keeper rules, before the read.**
- `late_dr` replaces `grab_site_blind_reach_late_d` as the one kept blind grab only if, on the boxes, it holds
  within 3 points of it in tol and within 4 points at five steps late, and it picks up 85% or more of the round
  items. One run: it would be kept as "one run, not repeated" until a second seed.
- If it does not, and `grab_round_blind_reach_late_d` picks up 85% or more of the round items and holds 75% or more
  at five steps late, that one is kept as the grab for round items, beside the box grab.
- A late walk's checkpoint is kept beside walk C only by 0117's rule met in both seeds at the same checkpoint
  number. The five are compared on the same test robots, so a checkpoint picked this way is picked on its test: it
  would need a tolerance test on other seeds before the built robot uses it.
