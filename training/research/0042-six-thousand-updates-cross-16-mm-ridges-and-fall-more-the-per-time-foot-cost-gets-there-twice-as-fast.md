# 0042 · Six thousand updates cross 16 mm ridges and fall more; the per-time foot cost gets there about twice as fast

6 December 2026, 23:22 UTC. Instance 64350780. GPU hours since 10:00 UTC: 13.4. Results of `rough_long_a` (0040, added
section) and `rough_under1_a` (0041). `rough_under2_a` is at update 1,200 of 1,500. Both finished runs: EXIT 0, no
reward that was not a number, no robot lost in a test.

## `rough_long_a`: the unchanged task for 6,000 updates

House ground, 4,096 robots, told 0.18 m/s. Share is the speed over the same test's flat-tile speed.

| Updates | All levels | Share, all | Share, ridges | Share, steps up | Falls per robot-minute | Flat floor of 736: MuJoCo-Warp's, Newton's | Lost, apart from standing |
|---|---|---|---|---|---|---|---|
| 1,000 | 0.129 | 0.74 | 0.56 | 0.32 | 0.36 | 672, 736 | nothing |
| 2,000 | 0.127 | 0.76 | 0.58 | 0.32 | 0.35 | 544, 576 | 0.8 mph forward, the fast right turn, the fast left curve |
| 3,000 | 0.142 | 0.77 | 0.62 | 0.37 | 0.44 | 672, 672 | nothing |
| 4,000 | 0.144 | 0.81 | 0.69 | 0.40 | 0.61 | 666, 672 | sideways left, 6 of 32 |
| 5,000 | 0.148 | **0.82** | **0.70** | 0.41 | 0.54 | 672, 672 | nothing |
| 6,000 | 0.148 | 0.81 | 0.66 | 0.42 | 0.62 | 669, 670 | backward at 0.7 mph, 3 of 32 stand still |

- **It keeps learning past 1,500 updates.** Ridges of 14 and 16 mm (levels 4 and 5): 0.156 and 0.148 m/s at 6,000
  updates, 0.100 and 0.093 at 1,000. Ridges of 18 mm and more: 0.05 to 0.07. Steps up: 13 mm at 0.157 m/s (0.077 at
  1,000); 17 mm and more at 0.03 to 0.065.
- **It falls more:** 0.62 a robot-minute for 0.36. Small things 2.9 (1.8 at 1,000), steps down 1.2 (0.3), rough 1.0
  (0.65). It takes on more and pays for it.
- **Foot height** (`foot_lift.py`, kept walks): 99th percentile on flat tiles 22.4 mm at 5,000 and 22.0 at 6,000
  (the 1,500-update runs: 15 to 17); in front of steps up 19 mm (13 to 15).
- **Standing:** 58.9 to 60.9 mm. It fails the 60.9 mm line at every checkpoint from 2,000 on, with both contacts.
  This run stands 1 to 2 mm lower than `remote_a` (60.8, 61.6). Small, and real this time.
- **The checkpoint kept so far is 5,000:** the last one that lost no command, and the best share.

| Prediction (0040) | How sure | Result |
|---|---|---|
| Share at 6,000 within 0.03 of 0.76. | 65% | Wrong: 0.81. |
| Steps up of 17 mm and more still under 0.05 m/s at 6,000. | 70% | Wrong by the letter (0.058, 0.065, 0.052 at levels 3 to 5; 0.03 to 0.045 above). It still does not climb them. |
| At least one checkpoint fails a flat command other than standing. | 70% | Held: 2,000 lost three, 4,000 and 6,000 a few tries of one. |
| Falls at 6,000 under 0.36 per robot-minute. | 55% | Wrong: 0.62. |

I read a plateau into three points of one run (0.135, 0.133, 0.132 at 500, 1,000, 1,500). The plateau lasted to
about 2,000 updates and then ended. Eight probes were judged at 1,500 updates, inside it.

## `rough_under1_a`: the per-time foot cost at -0.1, 1,500 updates

| | Plain, 1,500 updates (two seeds) | `rough_under1_a`, 1,500 | `rough_long_a` at 3,000 |
|---|---|---|---|
| Share, all | 0.76, 0.73 | 0.78 | 0.77 |
| Share, ridges | 0.57, 0.54 | 0.60 | 0.62 |
| Share, steps up | 0.34, 0.32 | 0.37 | 0.37 |
| Falls per robot-minute | 0.36, 0.28 | 0.44 | 0.44 |
| Flat floor of 736: MuJoCo-Warp's, Newton's | 647 and 736; 585 | **736**, 705 | 672, 672 |
| Standing height | 60.6, 60.0 mm | 61.3 mm | 59.2 mm |

At 1,500 updates it is where the plain task is at 3,000, and it parks nothing: all 23 commands pass with
MuJoCo-Warp's contacts (with Newton's the fast left curve fails, 31 of 32 off course). One seed, and the gain over
the plain seeds (0.02 to 0.05 in share) is not much more than they differ from each other (0.03).

| Prediction (0041) | How sure | Result |
|---|---|---|
| Parks no flat-floor command. | 70% | Held. |
| 99th percentile of foot height on flat tiles 22 mm or more. | 45% | Not reached: 17.4 mm. On ridges of levels 4 to 6 it is 25.9. It lifts where there is something to lift over, which is what the cost asks. |
| Share on ridges 0.65 or more. | 35% | Not reached: 0.60. |

## Next: the walk that is kept, from `rough_long_a` at 5,000 updates, two arms

The night's two runs start from the kept checkpoint and differ in one thing, so the second is the first one's control.
6,000 updates each, seed 1, tested as `rough_long_a` was at every 1,000.

- `rough_keep_under1_a`: task `Scorbi-Velocity-Rough-Under1` (the foot cost at -0.1).
- `rough_keep_plain_a`: task `Scorbi-Velocity-Rough`.

I chose -0.1 before `rough_under2_a`'s tests exist, because it is known to park nothing. Written before either starts:

| Prediction, at each run's best checkpoint that has lost no command but standing | How sure |
|---|---|
| `rough_keep_under1_a`: share over all levels 0.85 or more. | 45% |
| `rough_keep_under1_a`: share on ridges 0.75 or more. | 50% |
| `rough_keep_under1_a`: share on steps up 0.50 or more. | 30% |
| `rough_keep_under1_a` is ahead of `rough_keep_plain_a` on the ridges share by 0.03 or more. | 55% |
| `rough_keep_plain_a`: share over all levels between 0.80 and 0.86. | 60% |
| Both fall more than 0.54 per robot-minute at 6,000 updates (`rough_long_a` at 5,000). | 65% |
| Neither parks a command (no `statue` on more than 3 of 32 tries) at any tested checkpoint. | 55% |
