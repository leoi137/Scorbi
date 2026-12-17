# 0112 · The blind grab where the walk really leaves the item; predictions

17 December 2026, 17:50 UTC. Instance 64350780. Session 2026-12-c: 8.7 of 30 GPU hours used. Written after the fourth
wave and the end-to-end tests (0111) were read, and before any run or test below. Their results are in 0108.

## Why

End to end, after the model robot's approach the best grabs pick up 93 to 98%. After the off-model robots' approach
they pick up 77 to 81%. Two things differ, and the test does not separate them:

- **Where the item is.** Every grab trained with the item 110 to 180 mm ahead and up to 40 mm to either side. The
  off-model robots stop with it 129 to 204 mm ahead and 53 mm right to 35 mm left (98 tries of 100); 31% are outside
  the trained box. Of 64 recorded tries, `grab_site_blind_approach_a` picks up 93% of the 43 inside and 43% of the 21
  outside; `grab_site_blind_wide_b2` 81% and 76%. So for one network it is most of the loss and for the other little.
- **How the remembered place is wrong.** Believed nearer than it is by 15 mm on average, and off to the side by up
  to 35 mm, together with an item that is far. Training draws each error evenly and apart from the item's place.

## Runs

New task `Scorbi-Grab-Site-Blind-Reach`: `-Blind-Approach` (place off by up to 50 / 40 / 20 mm) with the item 110 to
210 mm ahead and up to 55 mm to either side. 4,096 robots, 1,000 updates, the parent's own action noise, seed 1.

| Run | Task | From |
|---|---|---|
| `grab_site_blind_reach_a` | `-Blind-Reach` | `grab_site_blind_wide_b2` at 1,000 |
| `grab_site_blind_wide_b3` | `-Blind-Wide` | `grab_site_blind_wide_b2` at 1,000: the control |
| `grab_site_blind_reach_d` | `-Blind-Reach` | `grab_site_blind_wide_d` at 1,000 |
| `grab_site_blind_wide_d2` | `-Blind-Wide` | `grab_site_blind_wide_d` at 1,000: its control, and whether training on in the wide task helps this lineage as it did b's |

Tests of each: blind at 0, 30, 50 and 80 mm in the usual box; the approach test; sight on every step; the **reach
test** (the new task's box, place off by up to 50 / 40 / 20 mm); and end to end after both approaches, the walk's pose.
The reach test is also run on `wide_b2`, `approach_a` and `wide_d` as they are.

## Predictions

| Prediction | How sure |
|---|---|
| `grab_site_blind_wide_b2` picks up under 85% in the reach test. | 55% |
| `grab_site_blind_reach_a` picks up 90% or more in the reach test. | 55% |
| `grab_site_blind_reach_a`, end to end after the off-model robots' approach: 88% or more (`wide_b2`: 81%). | 45% |
| `grab_site_blind_reach_a` at 30 / 15 / 10 mm in the usual box: within 3 points of `wide_b2` (96%). | 60% |
| `grab_site_blind_wide_b3`, end to end after the off-model robots' approach: within 4 points of `wide_b2` (81%). | 55% |
| `grab_site_blind_wide_b3` drops in 10% of tries or more at 30 / 15 / 10 mm. | 30% |
| `grab_site_blind_reach_d`, end to end after the off-model robots' approach: 75% or more (`wide_d`: 57%). | 50% |
| `grab_site_blind_wide_d2` picks up 92% or more at 30 / 15 / 10 mm (`wide_d`: 87%). | 50% |

**What would count as wrong.** If `reach_a` passes the reach test and is still near 81% end to end, the item's place
is not what is missing: then it is how the errors go together, and the grab has to train from the approach's own
stops (a bank of them, as the carry trained from the grab's), not from boxes drawn evenly.
