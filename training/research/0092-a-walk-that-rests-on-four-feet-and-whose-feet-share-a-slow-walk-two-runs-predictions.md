# 0092 · A walk that rests on four feet, and whose feet share a slow walk; two runs; predictions

11 December 2026, 07:35 UTC. Instance 64350780. GPU hours of session 2026-12-b: 21.5 of 42.

## Why

0091: the kept walk (`rough_keep_plain_a` at 4,000) stands on three feet in 32 tries of 32 and limps at a slow walk
(feet down 40, 50, 72 and 85% of the time at 0.18 m/s). The owner saw both on the website and said to train the
walk. The website's stand at rest (0091, approved by the owner at about 07:10 UTC and with the website to ship) covers
the first on a flat floor; on the 8 mm threshold it leaves a foot hovering in 15 stops of 60, and it does nothing for
the second.

## What is new

- `feet_down_at_rest`: told to stand, 1 a second times the share of the four feet pressing on the floor.
- `stance_at_rest`: told to stand, 0.5 a second with the leg joints at the stance, less in a straight line with their
  mean distance, 0 at 0.5 rad. (The kept walk rests 0.28 rad away on average.)
- `uneven_feet`: told to move, a cost of 2 a second times the spread (standard deviation) of the four feet's shares
  of the floor, each a running mean over about 2 s. At the slow walk above that is about 0.18, so 0.36 a second
  against 1.5 for tracking; a clean trot leaves a ripple of about 0.03.
- Tasks `Scorbi-Velocity-Rough-Rest` (the first two; told to stand 20% of the time, not 10%) and `-Rest-Even` (all
  three). Nothing else differs from `Scorbi-Velocity-Rough`. Both trained 5 updates with 512 robots.

## Runs: from the kept walk at 4,000, 1,500 updates, seed 1, house and flat tests as every walk

- **W1. `rough_rest_even_a`**: `-Rest-Even`. Started now.
- **W2. `rough_rest_a`**: `-Rest`, to tell what the rest rewards do alone. Starts when `sit_tidy_a`'s lane is free.

Read from `eval/1500_flat` as 0091 read `4000_flat`: each foot's share of the last 10 s on the floor, by command.

| Prediction | How sure |
|---|---|
| W1 told to stand on the flat floor: all four feet down in 29 tries of 32 or more (now 0). | 65% |
| W2 the same. | 70% |
| W1 at 0.18 m/s forward: the feet's shares within 0.20 of each other (now 0.45 apart). | 45% |
| W2 at 0.18 m/s: still 0.30 or more apart (the rest rewards do not mend the limp). | 65% |
| W1 passes every command of the flat test that the kept walk passes at 4,000. | 55% |
| W1 on the house ground: within 3 points of the kept walk's share of tiles walked. | 55% |

**What would count as wrong.** Even shares and a worse walk: `uneven_feet` can be had by feet that never leave the
floor, as `foot_drag` was had by parking (0010); the test's foot-drag and tracking readings will say. Four feet at
rest and falls on a shove at rest: the stance braces worse than the tripod (0015 looked at this for `fidget`).

**What a kept walk from here costs.** Every carry has the walk frozen inside it and is to be trained again on the
new one (about 1,000 updates each, with its grab's held states), and the website runs its full test again.
