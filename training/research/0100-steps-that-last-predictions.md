# 0100 · Steps that last; predictions

11 December 2026, 19:50 UTC. Instance 64350780. GPU hours of session 2026-12-b: 33.8 of 42.

## Why

The owner finds the walk not fluid. The website orb measured W9's legs stepping more often than the live walk's, and
0099's cost on the action's change did not change how the legs move. The measured terms of every test say what the
legs do: `long_steps` and `paired_steps` are below zero for every walk of December at every speed, the live walk
included. A foot is in the air for under 0.1 s on average: a shuffle. No task since the ladder of November has paid
for the length of a step.

## Runs

`ladder.paired_steps` at 15 (0.3 a second for 0.2 s up after 0.2 s down; a swing under 0.1 s costs; research 0009
closed the hop that `long_steps` alone was won by). New tasks `...-Rest2-Site-Crawl2-Paired` and
`...-Rest2-Site-Crawl2-Calm-Paired`. Each 1,000 updates from the parent's update 1,000 (its 2,000 since W9), then
trained on by itself for 1,000 more (W16b, W17b).

- **W16. `flat_rest2_site_crawl2_paired_a`**: from W14b, task -Crawl2-Paired, seed 2.
- **W17. `flat_rest2_site_crawl2_calm_paired_a`**: from W15b, task -Crawl2-Calm-Paired, seed 1.
- **W18. `flat_rest2_site_crawl2_b3`**: W14b trained on with its unchanged task, seed 2. W16's control: the same
  parent and updates without the new term.

First, one at a time, the house ground for W13, W14, W13b and W14b. Both new tasks train 5 updates with 512 robots
before W16 starts.

| Prediction | How sure |
|---|---|
| W16's measured `paired_steps` at 0.14 m/s in the website cone is above zero (W14b: -0.008), and W18's is not. | 55% |
| W16 walks 13 of the 16 slow commands or more (W14b: 15). A crawl has no room for a 0.2 s swing. | 50% |
| W16 passes the whole flat test and keeps the stop (350 of 384 or more). | 45% |
| W17 the same three as W16: `paired_steps` above zero, 13 of 16 or more, flat test and stop. All three hold. | 30% |
| W18 walks 15 or 16 of the 16 and passes the whole flat test. | 55% |

**What would count as wrong.** `paired_steps` above zero and the walk no better to look at: then the measure is not
what the owner sees, and a clip beside the live walk has to say what is. `paired_steps` still below zero after 2,000
updates: 15 is too little beside 2 a second for the share of the asked speed.

## Results, 11 December 21:36 UTC

W16b was not run (0101). `paired` is the measured `paired_steps` at 0.12 m/s in the website cone.

| Run | paired | 16 slow commands walked | Flat test | Website cone, of 288 | Stop, of 384 | House falls |
|---|---|---|---|---|---|---|
| W14b (parent of W16, W18) | -0.008 | 15 | 736 | 288 | 384 | 1,252 |
| W16 `..._crawl2_paired_a` | -0.004 | 15 | **713** (23 wander) | **237** (51 wander) | 384 | **1,751** |
| W18 `..._crawl2_b3` (control) | -0.011 | 15 | 736 | 288 | 340 | 1,421 |
| W15b (B, parent of W17) | -0.005 | 16 | 736 | 288 | 369 | 627 |
| W17 `..._crawl2_calm_paired_a` | -0.000 | 16 | 736 | 288 | 357 | 807 |
| W17b `..._crawl2_calm_paired_a2` | -0.000 | 15 | 736 | 288 | 384 | 894 |

| Prediction | How sure | Held? |
|---|---|---|
| W16's `paired_steps` above zero, and W18's not. | 55% | **No**: -0.004. |
| W16 walks 13 of the 16 or more. | 50% | **Yes**: 15. |
| W16 passes the whole flat test and keeps the stop. | 45% | **No**: 713 of 736; the stop 384. |
| W17: above zero, 13 of 16 or more, flat test and stop. | 30% | **No**: -0.000 is not above zero; the rest held. |
| W18 walks 15 or 16 and passes the whole flat test. | 55% | **Yes**: 15 and 736. |

**Read.** 2,000 updates of `paired_steps` at 15 took the measure from -0.005 to zero and no further: the swings
stopped costing and did not start paying. The walk wanders with it on A's line and falls more on the house ground
on both lines. **Closed for this session**: the steps do not get longer at this price, and a higher price is paid
for in falls. The lever, if there is one, is a walk taught long steps from its first update, not one touched up.
