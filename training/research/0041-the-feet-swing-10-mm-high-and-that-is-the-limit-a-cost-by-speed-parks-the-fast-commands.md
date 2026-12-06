# 0041 · The feet swing about 10 mm high, and that is the limit. A cost by foot speed parks the fast commands

6 December 2026, 19:29 UTC. Instance 64350780. GPU hours since 10:00 UTC: 9.5. Results of `rough_stumble_b` (0039),
`rough_lift_a` and `rough_noise_a` (0040). All three: EXIT 0, no reward that was not a number, no robot lost in a
test, and in Drive (`runs/walk/`, 91 files each, 0 mismatched). `rough_long_a` (0040, added section) has been
training since 19:19 UTC.

## The three runs, at 1,500 updates, house ground, told 0.18 m/s

| Run | One change | All levels | Flat tiles | Share, all | Share, ridges | Share, steps up | Falls per robot-minute | Flat floor of 736: MuJoCo-Warp's, Newton's |
|---|---|---|---|---|---|---|---|---|
| `rough_start_a`, `rough_start_b` | | 0.132, 0.129 | 0.173, 0.178 | 0.76, 0.73 | 0.57, 0.54 | 0.34, 0.32 | 0.36, 0.28 | 647 and 736; 585 |
| `rough_stumble_b` | cost on bumped feet, seed 2 | 0.132 | 0.175 | 0.75 | 0.55 | 0.34 | 0.34 | 672, 729 |
| `rough_lift_a` | cost on feet moving low, by speed | 0.141 | 0.186 | 0.76 | 0.61 | 0.34 | 0.35 | **547, 612** |
| `rough_noise_a` | action noise 0.5 at the start | 0.130 | 0.180 | 0.72 | 0.53 | 0.32 | 0.25 | 634, 668 |

- **The stumble cost's faster walk was the seed.** Seed 2 is where the plain runs are, on every column.
- **Wider exploration changed nothing** on the ground. The noise was back at 0.20 by the end, where `rough_start_a`'s
  was (0.21). It lost 0.8 mph forward with Newton's contacts (0 of 64) and the fast left curve with MuJoCo-Warp's.
- **The lift cost parked the fast commands.** Told 0.8 mph forward, 0.7 mph backward or the fast left curve on a flat
  floor, `rough_lift_a` stands still (label `statue`, 94 of 96 with MuJoCo-Warp's contacts). The cost grows with the
  foot's speed, so the fastest commands paid most, and for them standing still paid better than walking. Its
  training level ended at 2.8, where the others end at 4.3 to 4.6. On ridges of levels 4 to 6 it walks 0.131, 0.129
  and 0.086 m/s where the two plain seeds walk 0.095 to 0.103, 0.090 to 0.094 and 0.050 to 0.054; `rough_stumble_a`
  did the same (0.136, 0.132, 0.098) and its second seed did not, so I do not claim it.
- Nine runs now keep 0.72 to 0.76 of their flat-tile speed, and all stop at steps up of 17 mm and ridges of 16 to 18 mm.

## Why they all stop there: how high the feet go

`training/tools/foot_lift.py` places the model in each recorded pose and gives the height of each foot's underside
over the ground under it, over every step of the kept walks (one robot per tile, 1,500 updates, told 0.18 m/s).

| Run | Flat tiles: 90th percentile, 99th | Ridges, levels 4 to 6 | Steps up, levels 3 to 9 |
|---|---|---|---|
| `rough_start_a` | 10.2 mm, 17.0 mm | 11.2, 28.4 | 9.8, 14.7 |
| `rough_start_b` | 6.9, 15.4 | 9.6, 35.0 | 8.3, 13.2 |
| `rough_stumble_b` | 7.9, 15.0 | 9.4, 32.2 | 8.6, 13.2 |
| `rough_lift_a` | 8.3, 20.9 | 10.3, 26.0 | 10.4, 16.8 |

A swinging foot is 7 to 10 mm over the ground for most of its swing and almost never over 17 mm. A step up of 17 mm
is taller than the swing. In front of a step the feet go no higher than on a flat floor (13 to 17 mm at the 99th
percentile): the robot does not try a higher step when it is stopped. The lift cost at -0.05 raised the top of the
swing on flat tiles by about 4 mm and nothing else.

So the limit is the height of the swing, and training on this ground for 1,500 updates does not raise it, with or
without the six other changes. In US units: it crosses thresholds and rug edges up to about half an inch, slows at
0.6 inch and stops at 0.7 inch.

## The predictions

| Prediction | How sure | Result |
|---|---|---|
| `rough_stumble_b` faster on the house ground than `rough_start_b` by more than 0.010 m/s (0039). | 60% | Wrong: 0.132 for 0.129. |
| `rough_stumble_b` over 0.185 m/s on the flat tiles (0039). | 55% | Wrong: 0.175. |
| `rough_lift_a` does not park: 0.15 m/s or more on the flat tiles (0040). | 75% | Held by the letter (0.186 at the 0.18 m/s it was asked about) and wrong in what it meant: it parks at the three fastest commands. |
| `rough_lift_a`: share on ridges 0.65 or more (0040). | 40% | Not reached: 0.61. |
| `rough_lift_a`: share on steps up 0.45 or more (0040). | 30% | Not reached: 0.34. |
| `rough_noise_a` slower at 500 updates than 0.135 (0040). | 60% | Held: 0.127. |
| `rough_noise_a`: share within 0.03 of 0.75 (0040). | 55% | Held, at the edge: 0.72. |
| `rough_noise_a` passes fewer than 700 flat tests (0040). | 65% | Held: 634. |

## Mistakes

- The GPU stood idle from 19:10 to 19:19 UTC: the queue ended six minutes before my check-in. A queue now always
  holds a run past the next check-in.
- I priced `foot_low` on the whole mix of commands, where it cost a quarter of what following pays. For the fastest
  commands it cost more than following pays. A cost has to be priced on the command it is dearest for.

## Next: the same aim, a cost that cannot grow with the command

`foot_under` (`rough.py`): each foot costs (how far its underside is from 25 mm over the ground, as a share of 25
mm)^2 while it is in the air, or while the ground 20 mm ahead of it, the way the robot is told to go, is more than
5 mm higher than the ground under it. It is counted per time, so a fast command pays no more than a slow one, and a
foot stopped against a threshold keeps paying until it is lifted, which `foot_low` did not charge at all (a stopped
foot has no speed). Two weights, one run each, 1,500 updates from `remote_a`, seed 1, queued behind `rough_long_a`:

- `rough_under1_a` (`Scorbi-Velocity-Rough-Under1`): weight -0.1. On `remote_a`'s own walk on this ground it costs
  15 to 20% of what following the command pays (6 updates, 512 robots).
- `rough_under2_a` (`Scorbi-Velocity-Rough-Under2`): weight -0.2: 31 to 43%.

| Prediction for 1,500 updates | How sure |
|---|---|
| `rough_under1_a` parks no flat-floor command (no `statue` label). | 70% |
| `rough_under1_a`: 99th percentile of foot height on flat tiles 22 mm or more (the plain seeds: 15 to 17). | 45% |
| `rough_under1_a`: share on ridges 0.65 or more. | 35% |
| `rough_under2_a`: 99th percentile of foot height on flat tiles 25 mm or more. | 50% |
| `rough_under2_a` parks at least one flat-floor command. | 50% |
| `rough_under2_a`: share on steps up 0.45 or more (the plain seeds: 0.34 and 0.32). | 30% |

## Added at 21:20 UTC: a first look at `rough_long_a` at 4,000 updates, while it trains

One small test beside the training run (1,024 robots, 20 s, the house ground, Newton's contacts; `run_rec.sh`). Its
own tests at 4,096 robots follow when it ends. `rough_start_a` at 1,500 updates gave the same numbers with 1,024
robots as with 4,096 (0038).

| | `rough_start_a`, 1,500 updates | `rough_long_a`, 4,000 updates |
|---|---|---|
| All levels, m/s; flat tiles | 0.132; 0.173 | 0.143; 0.178 |
| Share, all levels | 0.76 | **0.81** |
| Share, ridges | 0.57 | **0.67** |
| Share, steps up | 0.34 | 0.39 |
| Ridges at levels 4, 5, 6 (14, 16, 18 mm), m/s | 0.095, 0.090, 0.050 | 0.151, 0.135, 0.091 |
| Steps up at level 3 (17 mm), m/s | 0.048 | 0.068 |
| Falls per robot-minute | 0.36 | 0.59 |
| Foot height on flat tiles: 90th percentile, 99th | 10.2 mm, 17.0 mm | 9.7 mm, 22.4 mm |
| Foot height in front of steps up: 99th percentile | 14.7 mm | 22.3 mm |

What I wrote above, that training on this ground does not raise the swing, holds for 1,500 updates and not for 4,000:
the top of the swing is 5 mm higher and it crosses 16 mm ridges at three quarters of its flat speed. It also falls
more. My 0040 prediction that the share stays within 0.03 of 0.76 looks wrong; the run's own tests decide it.
The plain task learns this slowly by itself, so the `foot_under` probes are now a question of speed (does a cost get
there in 1,500 updates) and not of whether it can be learned.
