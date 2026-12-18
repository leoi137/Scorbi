# 0123 · One grab by turns keeps most of both and is not kept; the control holds more boxes; no checkpoint of the late walk keeps the crawl; results

18 December 2026, 16:33 UTC. Instance 64350780, session 2026-12-d. Predictions: 0119. Code `b49ce59` in
`/workspace/Scorbi_d4`. The wave ran from 14:35 to 15:57 UTC. The late walks' checkpoints 200 to 750 in the tolerance
test failed in the first pass (`evaluate.py --as_trained` takes one checkpoint a call: the action term's delay buffer
becomes an inference tensor in the first) and were run again one call each, 16:17 to 16:29 UTC.

## The grabs

Off-model robots, 1,024 tries a cell, picked up / held to the end, in %. "Tol" is the tolerance reach test of 0113.
"Late 5" is every robot reading its joints five control steps (0.1 s) late.

| Grab | Boxes on time | Boxes late 5 | Boxes tol | Round | Round late 5 |
|---|---|---|---|---|---|
| `grab_site_blind_reach_late_d` (kept, 0118) | 93 / 89 | 95 / 90 | 94 / 90 | 81 / 77 | 72 / 65 |
| `grab_round_blind_reach_real_d` (0116) | | 77 / 58 | 91 / 83 | 89 / 80 | 64 / 50 |
| `grab_round_blind_reach_late_d` (the kept one, 1,000 on round items, late) | 87 / 80 | 87 / 75 | 87 / 80 | 86 / 78 | 83 / 73 |
| `grab_site_blind_reach_late_dr` (that one, 500 back on boxes) | 89 / 86 | 91 / 85 | 91 / 88 | 83 / 78 | 80 / 73 |
| `grab_site_blind_reach_late_d2` (control: the kept one, 1,000 more on boxes) | 96 / 93 | 93 / 88 | 95 / 92 | 83 / 77 | 78 / 67 |

- **The kept late grab picks up 81% of round items it never met**, and 72% at 0.1 s late. The round grab of 0116,
  which never met more than one step of lateness, holds 50% of round items and 58% of boxes at 0.1 s.
- **Trained on round items with late readings, it holds round items at 0.1 s as well as on time** (73 against 78),
  and gives up ten points of the boxes (80% held in tol, from 90).
- **The turn back gets most of the boxes back and keeps the round items it held**: 88% of boxes held in tol, 85% at
  0.1 s, round items 83% picked up and 78% held (73% at 0.1 s). It falls in 2 to 4% of tries. On the boxes on time
  it holds 7 points fewer than the control.
- **The control holds more boxes than the grab it started from**: 93 and 92% on time and in tol (89 and 90), 88% at
  0.1 s (90). At 0.1 s on round items it falls in 10% of tries (the kept one: 5%). One run; seeds of this grab have
  differed by 1 to 3 points (0118).
- By item, picked up, the hardest stay the ping-pong ball, the marble and the AAA: 70 to 84% across the four tested
  on round items on time here; the lip balm and the crayon 89 to 98%.

**Kept: `grab_site_blind_reach_late_d`, unchanged**, by the rules of 0119 written before the read.
- `late_dr` holds 88.4% in tol (within 3 of 90: met), 84.9% at five steps late (within 4 of 90: not met, 5.1
  under) and picks up 82.5% of the round items (85% or more: not met).
- `grab_round_blind_reach_late_d` picks up 86.0% of the round items (met) and holds 73.4% of them at five steps late
  (75% or more: not met). I read the rule's second half as of the round items; of the boxes it holds 75.0%.
- So the robot has one kept blind grab, trained on boxes, that picks up eight round items in ten. For round items
  alone `grab_round_blind_reach_real_d` is still the best on time (89%) and `grab_round_blind_reach_late_d` the best
  with a slow bus (83%); neither is kept.

## The late walks, by checkpoint

Passed, of 512 (`site_crawl2`, model robot on time) and of 736 (tolerance test). No fall in any.

| Updates | `walk_late_a` crawl | on time | 5 steps late | `walk_late_b` crawl | on time | 5 steps late |
|---|---|---|---|---|---|---|
| 100 | 463 | 690 | 381 | 416 | 674 | 387 |
| 200 | 412 | 693 | 471 | 421 | 674 | 481 |
| 300 | 395 | 686 | 528 | 410 | 699 | 518 |
| 500 | 330 | 681 | 575 | 361 | 689 | 552 |
| 750 | 352 | 674 | 579 | 352 | 689 | 579 |
| 1,000 | 408 | 657 | 584 | 384 | 674 | 606 |
| walk C | 493 | 693 | 264 | | | |

- **The crawl goes first and the lateness comes after.** By 100 updates seed 2 has lost 77 of walk C's 493 slow
  commands and gained 123 at five steps late; the rest of the gain (to 584 and 606) comes between 200 and 1,000,
  while the crawl falls further to 330 and 361 at 500 and comes part of the way back.
- **No checkpoint meets 0117's rule in both seeds, or in one.** The only cell at 463 or more in `site_crawl2` is
  seed 1 at 100 updates, which passes 381 at five steps late (the rule: 414).
- On time on off-model robots the late walks at 300 updates pass as many as walk C: 686 and 699 against 693.

**Kept: walk C, unchanged.** For a bus near 0.1 s, `walk_late_b` at 1,000 stays the walk there is.

## Predictions of 0119

| Prediction | How sure | Result |
|---|---|---|
| The kept late grab, untrained for them, picks up 74 to 84% of the round items. | 65% | **Right.** 81%. |
| `grab_round_blind_reach_real_d` holds under 60% of the round items at five steps late. | 55% | **Right.** 50%. |
| `grab_round_blind_reach_late_d` picks up 85% or more of the round items. | 60% | **Right.** 86.0%. |
| It holds 75% or more of them to the end at five steps late. | 50% | **Wrong.** 73.4%. |
| It holds 80% or more of the boxes in tol. | 55% | **Wrong.** 79.6%. |
| After the turn back, `late_dr` holds 87% or more of the boxes in tol. | 50% | **Right.** 88.4%. |
| After the turn back it still picks up 83% or more of the round items. | 45% | **Wrong.** 82.5%. |
| The control holds within 3 points of `reach_late_d`'s 90% in tol. | 60% | **Right.** 92.5%. |
| `walk_late_a` and `_b` both pass 450 or more of 736 at five steps late by 200 updates. | 50% | **Right.** 471 and 481. |
| Both pass 470 or more of 512 in `site_crawl2` at 100 updates. | 50% | **Wrong.** 463 and 416. |
| There is one checkpoint number at which both seeds meet 0117's rule. | 35% | **Wrong.** None. |

Six right, five wrong; three of the wrong ones by under two points. "What would count as wrong": the turn back does
not take the round items under 75% picked up (82.5%), so turns keep most of both. No checkpoint of the late walks
keeps the slow commands, so the next thing tried is the task with more slow commands in it: 0122.

## Not known

- Whether the control's gain on the boxes repeats: `grab_site_blind_reach_late_d3` in 0122.
- Whether a longer turn back, or two rounds of turns, would bring `late_dr` to the kept grab's boxes without losing
  the round items. Not run.
- Why the crawl is lost in the first 100 updates of training with late readings in one seed and not the other.
- `walk_late_a` on time at 750 is from the second pass; the first pass's four failed logs (`d4.walk_late_*.late0/5`)
  are kept as they are.
