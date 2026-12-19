# 0117 · A walk for joint readings up to 0.1 s late; predictions

18 December 2026, 12:37 UTC. Instance 64350780, session 2026-12-d. Written after 0115's ladder was read (its results
are 0118) and before any run or test below.

## Why

0115's ladder, read at 12:35 UTC: walk C falls in none of 736 tries on off-model robots however late its joint
readings are, and passes 693 with every robot on time, 642 one step late, 539 two, 384 three and 264 five. What it
loses is the command: 456 of the 472 lost at five steps are "off course". The rule I wrote before the read
(train a late walk only if walk C falls at two steps) does not call for this wave. I run it because 264 of 736 is
not a walk a remote can steer, the GPU has a free lane, and the walk-up to an item (0110) is steered by commands.

## Tests (no training)

| Network | Test |
|---|---|
| walk C | the crawl commands (`--crawl`) in the tolerance test's world at 0, 2 and 5 steps late: the walk-up uses these |
| `walk_real_a` (0107: walk C, 1,000 updates in `-Real`, readings 0 or 1 step late) | the tolerance test at 0, 2, 5 steps late: the control for lateness |
| `walk_c_on_a` (0107: walk C trained on in its own task) | the same: the control for training on |

## Runs

| Run | Task | From | Updates, seed |
|---|---|---|---|
| `walk_late_a` | `...-Calm-Exact-Late` (`-Real` with every try 0 to 5 steps late) | walk C at 1,000 | 1,000, seed 1 |
| `walk_late_b` | the same | the same | 1,000, seed 2 |

Each is tested as the walks of 0107 (the tolerance test as it was, the nominal flat floor, `site_crawl2`,
`site_stop`, the house), and in the tolerance test and its crawl commands at 0, 2 and 5 steps late.

## Predictions

"Passes" is of 736 in the tolerance test with every robot late by the number given.

| Prediction | How sure |
|---|---|
| `walk_real_a` passes under 350 at five steps late (walk C: 264): one step late in training does not teach five. | 60% |
| `walk_c_on_a` passes within 40 of walk C at five steps late. | 65% |
| `walk_late_a` passes 550 or more at five steps late. | 50% |
| `walk_late_a` falls in no try at 0, 2 or 5 steps late. | 75% |
| `walk_late_a` passes under 700 of 736 on the nominal flat floor (`walk_real_a`: 676): it gives up the fast commands. | 60% |
| `walk_late_a` passes 460 or more of 512 in `site_crawl2` (walk C 493, `walk_real_a` 475, `walk_c_on_a` 446). | 50% |
| The two seeds differ by 30 tries or more at five steps late. | 50% |
| Walk C passes 80% or more of the crawl commands at five steps late: what it loses late is the fast commands. | 50% |

**What would count as wrong.** If `walk_late_a` and `_b` both pass under 400 at five steps late, a walk without
memory cannot be trained out of 0.1 s this way, and the answer is in the robot's software (all servos read in one
request) or in a policy that is given its last few readings.

**Keeper rule, before the read.** Walk C stays the walk. A late walk is kept beside it, for a robot whose bus is
measured slow, only if both seeds pass 150 more than walk C at five steps late and neither loses more than 30 of
walk C's 493 in `site_crawl2`.
