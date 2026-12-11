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

## Results, 11 December 09:40 UTC: both walks are worse than the one they started from, and neither rests on four feet

W1 `2026-12-11_07-31-36_rough_rest_even_a` and W2 `2026-12-11_07-37-36_rough_rest_a`, each at 1,500 updates, against
the kept walk at 4,000. Flat test, 32 tries a command, 23 commands:

| | Kept walk | W1 (rest and even) | W2 (rest) |
|---|---|---|---|
| Flat test passed | 736 of 736 | 640 | 610 |
| Told to stand: tries with all four feet down | 0 of 32 | **0 of 32** | **0 of 32** |
| Rest pose, rear right leg (hip lift, knee; the stance is 0.71, 2.38) | 1.32, 2.50 | 1.07, 2.34 | 0.91, 2.37 |
| Forward 0.8 mph (0.36 m/s): got | 0.33 m/s | 0.23, fails 32 of 32 | **0.00**, stands on four feet |
| Backward 0.7 mph: got | 0.27 m/s | 0.16, fails | 0.02, fails |
| Forward 0.7 mph: got | 0.31 | 0.25 | 0.26 |
| Fast curve: passed | 32 | 32 (0.23 m/s) | 2 (stands) |
| Feet's shares at 0.06 m/s, furthest apart | 0.45 | 0.46 | 0.60 |
| at 0.12 m/s | 0.21 | 0.10 | 0.27 |
| at 0.7 mph | 0.06 | 0.02 | 0.05 |
| House ground: falls of 4,096 in 20 s, mean speed told 0.18 | 846, 0.161 m/s | 999, 0.145 | 1,110, 0.157 |

| Prediction | How sure | Result |
|---|---|---|
| W1 told to stand: four feet down in 29 of 32 or more. | 65% | **Wrong.** 0 of 32. |
| W2 the same. | 70% | **Wrong.** 0 of 32. |
| W1 at 0.18 m/s: shares within 0.20. | 45% | The test has no 0.18 m/s command (0091 misnamed its slow row, which is 0.06 m/s). At 0.06: **wrong**, 0.46. At 0.12: 0.10, from 0.21. |
| W2 at the slow walk: still 0.30 or more apart. | 65% | **Right.** 0.60. |
| W1 passes every command the kept walk passes. | 55% | **Wrong.** It lost 0.8 mph forward and 0.7 mph backward. |
| W1 on the house ground within 3 points. | 55% | **Wrong.** 999 falls against 846 (24.4% of robots against 20.7%). |

- **The rest reward was taken and bought nothing a test can see.** `feet_down_at_rest` counts a foot pressing with
  0.3 N; the fourth foot came down to where it touches in training's contacts (rear right hip lift 1.32 to 1.07 and
  0.91) and carries nothing. In the test it is off the floor all the time.
- **Both forgot the fast walk in 1,500 updates**; the kept run itself, trained on to 6,000, kept 0.27 to 0.31 m/s of
  0.36. W2 answers 0.8 mph by standing still on four feet: told to stand twice as often and paid for it, standing
  became what it does when a command is hard. The one place W2 does stand on four feet is where it should walk.
- **`uneven_feet` evens the middle speeds and not the slow one** (0.12 m/s: 0.21 to 0.10; 0.06 m/s: unchanged). A
  command under 0.1 m/s is a few percent of what training hands out.
- Corrected in 0091's table: the row called "Forward 0.18 m/s" is the test's `forward_slow`, 0.06 m/s.

Neither is kept. The website's stand at rest (live since 07:38 UTC) is what puts four feet down. Next: 0094.
