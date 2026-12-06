# 0039 · A cost on bumped feet walks faster, the critic's view of the ground does not show, and the "crouch" was the test's line

6 December 2026, 15:26 UTC. Instance 64350780. GPU hours since 10:00 UTC: 5.5. Results of two of the three probes of 0038
and of its flat-floor test. `rough_oldjoints_a` finished training at 15:26 and is being tested; its result goes in the next note.

## The runs

All from `remote_a` at 5,800 updates, seed 1, 1,500 updates, 4,096 robots. All EXIT 0, no reward that was not a number,
no robot with a position that was not a number in any test.

| | `rough_start_a` | `rough_noscan_a` (critic without the ground scan) | `rough_stumble_a` (cost on feet pushed sideways) |
|---|---|---|---|
| House ground, told 0.18 m/s, all levels, at 500 updates | 0.135 m/s | 0.125 | 0.121 |
| The same at 1,500 updates | 0.132 | 0.128 | **0.148** |
| Falls per robot-minute at 1,500 | 0.36 | 0.31 | 0.35 |
| Falls among the small things | 1.69 | 1.51 | 1.56 |
| Speed on the flat tiles of the house ground | 0.173 | 0.173 | 0.195 |
| All-levels speed as a share of its own flat-tile speed | 0.76 | 0.74 | 0.76 |
| Flat floor, MuJoCo-Warp's contacts: passed of 736 | 647 | 736 | 736 |
| Flat floor: falls | 0 | 0 | 0 |
| Training level at 1,500 updates | 4.4 | 4.6 | 4.3 |
| Share of training episodes that ended in a fall, at the end | 1.2% | 1.7% | 0.8% |

`rough_stumble_a` by piece at 1,500 updates, against `rough_start_a` (m/s over all levels): ridges 0.118 for 0.098, rugs
0.143 for 0.120, small things 0.156 for 0.142, grooves 0.180 for 0.166, rough 0.158 for 0.145, waves 0.170 for 0.162, ramps
down 0.151 for 0.141, ramps up 0.120 for 0.119, steps down 0.118 for 0.103, steps up 0.069 for 0.059, flat 0.195 for 0.173.
The cost itself was small at the end: 0.0043 a second.

## What I read from it, and what I do not

- **The stumble cost is the first change that shows:** 0.148 m/s for 0.132, more than the 0.01 I set as "no difference
  seen". But it walks 8% over the speed told on plain flat tiles (0.195 for 0.18), where there is nothing to bump into,
  and its speed over all ground is the same share of its flat-tile speed as `rough_start_a`'s (0.76). So this run does
  not show that it crosses things better. It shows a walk that is faster everywhere at this command. Ridges and rugs
  gained more than flat did (20% and 19% for 13%); ramps up gained nothing. One seed.
- It still stops at steps up from level 3 (0.03 to 0.06 m/s) and at the tallest ridges (0.05).
- **The critic's view of the ground does not show** in 1,500 updates: 0.128 for 0.132, inside 0.01.
- I do not yet know how far two seeds differ. `rough_start_b` (seed 2, no change) is training now.

## The "crouch" of 0038 was the test's line, not the walk

0038 said the terrain walk "stands about 11 mm under the stance" and that I did not have `remote_a`'s standing height.
I have it now. Told to stand, mean height of the body:

| | MuJoCo-Warp's contacts | Newton's contacts |
|---|---|---|
| `remote_a` (6,000 updates; 5,800 with Newton's) | 60.8 mm | 61.6 mm |
| `rough_start_a` | 60.6 mm | 61.6 mm |
| `rough_noscan_a` | 62.1 mm | |
| `rough_stumble_a` | 61.5 mm | |

The standing test's line is 85% of the 71.7 mm stance: 60.9 mm. Every walk since `remote_a` stands within 1.2 mm of
that line, the flat walk too. `rough_start_a` missed it by 0.3 mm with one kind of contacts and cleared it by 0.7 mm
with the other. Training on house ground did not make the robot crouch. A pass or fail of the two standing tests is
noise at this height. I leave the line where it is and give the standing height next to it from now on; whether the
walk should stand taller is a separate question (it has stood at 61 mm since the remote-control run).

`rough_start_a` on the flat floor with Newton's contacts: **736 of 736**, 0 falls. Slow forward 0.050 m/s for 0.06
(0.042 with MuJoCo-Warp's); forward 0.115 for 0.12 (0.099).

So 0038's "the flat floor got worse" is narrower than I wrote: with the contacts it trained on, it passes everything.
With MuJoCo-Warp's, which the website's simulator is closer to, it is slower at the slow commands. `run_rough.sh` now
runs the flat floor with both.

## The predictions of 0038

| Prediction | How sure | Result |
|---|---|---|
| `rough_noscan_a` within 0.01 m/s of 0.132 on the house ground. | 60% | Held: 0.128. |
| `rough_stumble_a` falls less among the small things than 1.69 per robot-minute. | 55% | Held by the letter: 1.56. Not a difference I would claim on one seed. |
| `rough_stumble_a` is not faster than 0.132 m/s on the house ground. | 65% | Wrong: 0.148. |
| `rough_oldjoints_a` reaches 0.120 m/s or more. | 65% | Not known yet. |
| None of the three passes more than 700 flat tests. | 75% | Wrong for two: 736 and 736. The reason I gave (they all crouch) was wrong; see above. |
| `rough_start_a`, Newton's contacts on the flat floor: still fails standing. | 65% | Wrong: 64 of 64. |
| It passes more of the 736 than 647. | 55% | Held: 736. |

Three of my six settled predictions were wrong, two of them from one mistaken reading of the standing test.

## Copies

`rough_noscan_a` and `rough_stumble_a` are in Drive (`runs/walk/`): 81 files each, 0 mismatched.

## Next, with predictions written before the runs start

**`rough_memory_a`** (`Scorbi-Velocity-Rough-Memory`): one change against `rough_start_a`. The policy gets its 51
numbers of this control step and of the four before it (255 numbers, 0.08 s back). The saved walk's first layer is
carried to the newest reading and the older ones start at zero, so it starts as `remote_a`. Checked: on the house ground
(1,024 robots, 8 s) the carried-over policy walks 0.1218 m/s and `remote_a` 0.1221. Its tests run with the same five readings.

**`rough_stumble_b`**: `rough_stumble_a` with seed 2, to set beside `rough_start_b`.

| Prediction for 1,500 updates | How sure |
|---|---|
| `rough_memory_a` is within 0.010 m/s of `rough_start_a`'s 0.132 on the house ground: weights that start at zero need longer than this to matter. | 60% |
| `rough_memory_a` still walks under 0.05 m/s on steps up at levels 6 to 9. | 75% |
| `rough_memory_a` passes 700 or more of the 736 flat tests. | 70% |
| `rough_stumble_b` is faster on the house ground than `rough_start_b`, by more than 0.010 m/s. | 60% |
| `rough_stumble_b` also walks over the speed told on the flat tiles (more than 0.185 m/s for 0.18). | 55% |
