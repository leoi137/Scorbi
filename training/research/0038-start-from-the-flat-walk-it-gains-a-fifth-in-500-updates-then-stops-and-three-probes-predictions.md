# 0038 · Start from the flat walk; it gains a fifth in 500 updates, then stops. Three probes (predictions)

6 December 2026, 13:25 UTC. Instance 64350780. GPU hours since 10:00 UTC: 3.4. Results of the two runs of 0037.

## The two starts

Task `Scorbi-Velocity-Rough`, seed 1, 1,500 updates, 4,096 robots, 37.8 minutes of training each (1.5 s an
update; the flat runs took 0.7 s). No reward that was not a number in either.

| | `remote_a`, not trained on this ground | `rough_start_a` (from `remote_a`) | `rough_scratch_a` (from nothing) |
|---|---|---|---|
| House ground, told 0.18 m/s: speed over all levels | 0.110 m/s | 0.132 m/s | 0.111 m/s |
| House ground: falls per robot-minute | 0.20 | 0.36 | 0.17 |
| Flat floor, 23 commands by 32 seeds: passed | 736 of 736 | 647 | 233 |
| Flat floor: falls | 0 | 0 | 0 |
| Terrain level in training at 1,500 updates (starts at 1.0) | | 4.4 | 0.24 |
| Falls in training, of about 148,000 episodes | | 1,506 | 5 |

`rough_start_a` on the house ground by checkpoint: 0.110 m/s at 0 updates, 0.135 at 500, 0.133 at 1,000, 0.132
at 1,500. Its level in training was 3.9 at 400 updates, 4.55 at 700 and 4.4 at the end. All of the gain came in
the first 500 updates.

`rough_scratch_a` stood on level 0 until about 1,250 updates and did not walk at all on the house ground at 500
(0.000 m/s). At 1,500 it walks where `remote_a` started.

**Decision: every run from here starts from `remote_a` at 5,800 updates.**

## What `rough_start_a` gained and what it did not (house ground, told 0.18 m/s)

| Piece | Speed at level 5: before, after | Speed at level 9: before, after | Falls per robot-minute: before, after |
|---|---|---|---|
| ridges (thresholds, bars) | 0.04, 0.09 | 0.03, 0.04 | 0.03, 0.09 |
| rugs | 0.07, 0.12 | 0.02, 0.04 | 0.05, 0.04 |
| small things | 0.12, 0.14 | 0.09, 0.11 | 1.01, 1.69 |
| grooves | 0.15, 0.17 | 0.13, 0.15 | 0.05, 0.11 |
| rough | 0.10, 0.15 | 0.06, 0.11 | 0.25, 0.68 |
| waves | 0.13, 0.16 | 0.08, 0.14 | 0.06, 0.15 |
| ramps down from the start | 0.09, 0.14 | 0.07, 0.10 | 0.00, 0.00 |
| ramps up from the start | 0.08, 0.13 | 0.02, 0.04 | 0.00, 0.00 |
| steps down from the start | 0.07, 0.07 | 0.05, 0.09 | 0.15, 0.32 |
| steps up from the start | 0.03, 0.03 | 0.02, 0.03 | 0.00, 0.09 |
| flat | 0.17, 0.17 | 0.17, 0.17 | 0.00, 0.00 |

"Before" is `remote_a` on the ground after the curled-corner fix (`house_policy_4096_fixed`). It keeps going
where it used to slow down: rough ground, waves, ramps, low ridges and rugs. It pays with more falls among the
small things and on rough ground. It still stops at steps up from about 15 mm, at ridges from about 20 mm and at
the tallest rugs. Nothing in its reward asks a foot to go higher, and it cannot see what it walks into.

## The flat floor got worse

647 of 736. The 89 it lost:

- **Standing, 64.** It does not fall, drift or tilt. It stands 60.5 mm high and the test's line is 60.9 mm
  (85% of the stance). `rough_scratch_a` stands at 60.9 mm, also under. Both stand about 11 mm under the stance.
  I do not have `remote_a`'s standing height from the same test to hand; it passes the line.
- **Slow forward, 25.** Told 0.06 m/s it walks 0.042.
- The commands it passes are slower too: told 0.12 m/s it walks 0.099 (`remote_a` 0.120); told 0.36 m/s it
  walks 0.279 (`remote_a` 0.304); sideways left 0.058 for 0.095.

The plan's guard says a terrain walk that is slower on a flat floor than `remote_a` has not improved. So this is
not a walk to ship, and the production run has to fix it. Three causes I cannot tell apart yet: the slippery
feet (grip down to 0.1 in training, 1.1 in the test), the contacts (trained on Newton's, tested here on
MuJoCo-Warp's; `remote_a` itself differs by 3% between the two), and the ground. The next queue tests
`rough_start_a` on the flat floor with Newton's contacts, which removes the second.

## The predictions of 0037

| Prediction for 1,500 updates | How sure | Result |
|---|---|---|
| `rough_start_a` walks faster than 0.110 m/s over all levels. | 80% | Held: 0.132. |
| `rough_start_a` is ahead of `rough_scratch_a` on the house ground. | 85% | Held: 0.132 for 0.111. |
| `rough_scratch_a` passes fewer than 600 flat tests; `rough_start_a` 700 or more. | 65% | Half: 233, and 647. |
| `rough_start_a` still stops at steps up of 25 mm and over. | 60% | Held: 0.02 to 0.04 m/s on levels 6 to 9. |
| A 1,500-update run takes over 35 minutes of training. | 75% | Held: 37.8. |

The reward of `rough_start_a` did not fall and stay down in its first hundred updates (12.3 at 50, 11.5 at 100;
episodes ran their full 20 s), so starting from `remote_a` with a widened critic did not break the saved walk.

## One seed

Each run is one seed, and I have no second seed of `rough_start_a` to say how far two seeds differ. Until I
do, a probe that lands within 0.01 m/s of 0.132 on the house ground is "no difference seen".

## Mistakes

- The GPU stood idle from 12:52 to 13:18 UTC: the queue ended 24 minutes before my check-in. The next queue
  holds more than two hours of work.
- The tests on the house ground and the flat floor run in the flat task's world with the nominal robot: no
  slippery feet, no shoves, no weak motors. They say nothing yet about grip.

## Three probes, each one change against `rough_start_a`

All start from `remote_a` at 5,800 updates, seed 1, 1,500 updates, and get the same two tests at 500 and 1,500.

1. **`rough_noscan_a`** (`Scorbi-Velocity-Rough-NoScan`): the critic does not see the ground around the body.
   It started at 13:18 UTC, before these predictions were written; I have seen that it is running and nothing else.
2. **`rough_stumble_a`** (`Scorbi-Velocity-Rough-Stumble`): a cost of 0.01 for each control step a foot is
   pushed sideways more than twice as hard as up (`foot_stumble`, weight -0.5). A step's full pay for following
   the command is 0.03.
3. **`rough_oldjoints_a`** (`Scorbi-Velocity-Rough-OldJoints`): the policy's joint angles and speeds are one
   control step (0.02 s) old, as a servo bus would deliver them. Its tests run with the same old readings.
   `remote_a` itself, never trained on old readings, walks 0.126 m/s on the house ground with them (256 robots,
   6 s), so it is not thrown by them.

| Prediction | How sure |
|---|---|
| `rough_noscan_a` is within 0.01 m/s of 0.132 on the house ground: in 1,500 updates the critic's view of the ground does not show. | 60% |
| `rough_stumble_a` falls less among the small things than `rough_start_a`'s 1.69 per robot-minute. | 55% |
| `rough_stumble_a` is not faster than 0.132 m/s on the house ground: a cost on bumping makes it careful, not able. | 65% |
| `rough_oldjoints_a` reaches 0.120 m/s or more on the house ground. | 65% |
| None of the three passes more than 700 flat tests: they all crouch as `rough_start_a` does. | 75% |

Not in this queue, and why: the foot-lift part of the natural-gait probe. A cost on feet moving low parked the
robot on three legs in research 0010, so that term is designed against parking before it runs. The motor whose
torque falls with speed needs the motor comparison's actuator ported and the oracle run on it first.

## Added at 13:46 UTC, before either run below had started: two more predictions

**`rough_start_a` on the flat floor with Newton's contacts** (batch `newton_flat`, first in the next queue). It
separates "trained on other contacts" from the other two causes of the worse flat floor.

| Prediction | How sure |
|---|---|
| It still fails the standing tests (fewer than 16 of 64): the crouch is the walk's own, not the contacts'. | 65% |
| It passes more of the 736 than the 647 it passes with MuJoCo-Warp's contacts. | 55% |

**`rough_start_b`: the same task and start as `rough_start_a`, seed 2.** No change at all. It says how far two
seeds differ, which every probe above is read against. It runs after the three probes.

| Prediction | How sure |
|---|---|
| House ground, all levels: within 0.010 m/s of `rough_start_a`'s 0.132. | 70% |
| Flat floor: between 600 and 700 of 736, and it also fails standing. | 60% |
| Falls among the small things at 1,500 updates: within a third of 1.69 per robot-minute (1.13 to 2.25). | 55% |

## Terrain walks can be drawn

`check_terrain.py --record_dir` keeps one robot per tile, with the ground, and `render.py` draws the ground under
it. `rough_start_a` at 1,500 updates, 1,024 robots: 0.132 m/s and 0.35 falls per robot-minute, the same as its
4,096-robot test (0.132, 0.36). 199 of 200 tiles got a robot; 13 of the 199 kept robots fell. Every run from
commit 053926b keeps these walks at each house test (`scorbi/terrain/walks_<update>/`).
