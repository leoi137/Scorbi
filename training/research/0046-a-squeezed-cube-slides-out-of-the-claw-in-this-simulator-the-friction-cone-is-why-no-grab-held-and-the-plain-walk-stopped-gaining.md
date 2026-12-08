# 0046 · A squeezed cube slides out of the claw in this simulator: the friction model is why no grab held. The plain walk stopped gaining

7 December 2026, 07:55 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 21.9. Results of `grab_clear_a`,
`grab_pinch_a`, `grab_pinch_b` (0045) and `rough_keep_plain_a` (0042), the hand test, and what runs next.

## The three grab probes: nothing leaves the floor

All EXIT 0, 1,500 updates, 0.8 s an update. `check_grab.py`, 1,024 robots, 10 s:

| | `grab_clear_a` | `grab_pinch_a` | `grab_pinch_b` (seed 2) |
|---|---|---|---|
| Picked up | 0 | 0 | 0 |
| Held still for 2 s | 0 | 0 | 0 |
| Never off the floor at all | 99.7% | 100% | 100% |
| Reach reward at the end, a second | 0.81 | 0.81 | 0.80 |
| Squeeze reward at the end, a second (of 1) | | 0.065 | 0.061 |
| Body's path in 10 s | 0.07 m | 0.08 m | 0.09 m |
| Checkpoint 1,500, sha256 starts | `0a5fc30ce2759b4c` | `f78bac1679964832` | `48d4e69d1df9dc6b` |

All three do the same thing (16 recorded tries each of `grab_clear_a` and `grab_pinch_a`, the cube placed in the
forearm's frame with the model's kinematics): within half a second the arm is at both its limits (shoulder -0.09,
elbow -1.92, the forearm pointing down and back), the body crouches to 42 to 58 mm with a bow of 7 to 12 degrees, and
the claw is wide open at its limit (0.92 rad) and does not move again. The cube lies about 19 mm (`grab_pinch_a`) and
26 mm (`grab_clear_a`) from the point between the fingers, beside the fingers and not between them. The squeeze reward of 0.06 is a claw resting against
its open limit, which also "pushes shut" by my measure; it is not a pinch.

| Prediction (0045) | How sure | Result |
|---|---|---|
| `grab_clear_a`: picked up in under 10% of tries; it only reaches. | 60% | Held: 0. |
| `grab_clear_a`: held still for 2 s in 5% of tries or more. | 15% | Did not happen: 0. |
| `grab_pinch_a`: squeeze reward 0.3 a second or more. | 65% | Not held: 0.065. |
| `grab_pinch_a`: picked up in half the tries or more. | 45% | Not held: 0. |
| `grab_pinch_a`: held still for 2 s in 20% of tries or more. | 30% | Not held: 0. |
| `grab_pinch_a` squeezes and still never lifts. | 30% | Did not happen: it never squeezes. |
| The two seeds differ in "picked up" by more than 0.3. | 40% | Did not happen: both 0. |

Six grab runs, four rewards, no hold. 0045 said what "no squeeze" leads to (tries that start with the cube in the
claw). Before building that I asked the question under it: if the cube is in the claw and the claw closes, does it stay?

## The hand test: in the walk's simulator a pinch is not a hold

`check_grab.py --driver hand` (new). No policy. The robot stands, points its claw straight down 50 mm over the floor,
the cube is put between the open fingers and kept there for half a second while the claw closes, then let go for
9 s. Each of 256 robots closes its claw to a different angle, from a touch (0.06 rad) to fully shut (-0.44). Task
`Scorbi-Grab-Servo`. `--contacts` changes the solver's settings for the test.

| Friction cone, impratio | The cube's friction | Physics step | Held still for 2 s | Still in the claw after 9 s, by squeeze: 8 groups from a touch to fully shut |
|---|---|---|---|---|
| pyramidal, 1 (the walk's and every grab run's) | 0.8 | 5 ms | 0 of 256 | none. It stays 0.1 to 0.7 s; past a light squeeze, the harder the sooner it goes |
| pyramidal, 1 | 0.8 | 2.5 ms | 0 | none (0.1 to 1.7 s) |
| pyramidal, 1 | 1.5 | 5 ms | 1% | none |
| elliptic, 100 | 0.8 | 5 ms | 55% | 81, 75, 97, 84, 3, 9, 0, 16% |
| elliptic, 100 | 0.8 | 2.5 ms | 48% | 88, 100, 91, 94, 53, 19, 0, 0% |
| elliptic, 100 | 0.8 | 1.25 ms | 50% | 94, 100, 100, 100, 97, 6, 0, 0% |
| elliptic, 100 | 1.1 | 5 ms | 83% | 81, 100, 100, 100, 100, 81, 81, 22% |
| elliptic, 10 | 1.5 | 5 ms | 92% | 84, 100, 100, 100, 100, 9, 6, 22% |
| elliptic, 100 | 1.5 | 2.5 ms | 100% | 100% in every group |
| elliptic, 100 | 1.5 | 5 ms | 100% | 100% in every group |

The claw's torque in the eight groups, where the cube was kept: 0.02, 0.11, 0.21, 0.31, 0.41, 0.51, 0.61, 0.70 N m.
The servo's rated torque is 0.36.

- **With the settings every grab run used, no squeeze holds the cube.** No reward could have found a hold that the
  simulator does not have. `grab_sight_a` "held" by throwing and catching (0044) for the same reason, and the later
  runs learned to leave the claw open because closing it sends the cube away.
- **The friction cone decides it.** Pyramidal to elliptic with impratio 100 takes the hold from never to most
  squeezes. A smaller physics step does not.
- **A harder squeeze loses the cube.** The fingers are parallel only 23 mm apart. On anything wider they are a wedge
  that opens to the tips (about 1.5 to 3.5 degrees on this 25 mm cube), and the squeeze pushes the item out along it. A
  real surface with friction 0.8 would hold against a wedge that flat; the simulator's friction gives way sooner.
  At friction 1.5 with impratio 100 it holds at every squeeze.

The same thing shows in MuJoCo itself (a scripted pinch on the orb, body held in the air, `pinch_look.py`, a scratch
script, not in the repository): with the model's own contact settings the closed claw slides up off the cube and the
cube stays on the floor, at 1.4 to 29 N of squeeze on a cube that weighs 0.2 N.

**For the real claw** (from the model's shapes, not measured on a printed part): the same wedge is there. For an item
45 mm wide the fingers open roughly 28 degrees to each other. Soft fingertips are the right call; bare PETG on a smooth
item wider than about 23 mm is where a real squeeze could push the item out.

## `Scorbi-Grab-Hold`: the grab in a simulator where a pinch holds

Code commit `4a485fd`. `Scorbi-Grab-Pinch` with three changes for one reason, not separated:

1. The solver's friction cone elliptic, impratio 100 (for this task only; the walk's tasks are unchanged).
2. The cube's friction 1.5, a soft fingertip. It is the one setting in the table that holds at every squeeze, and a
   policy that is still exploring squeezes at every strength. Friction 0.8 to 1.5 at random comes after a hold exists.
3. The squeeze reward full at 0.18 N m (15% of the motor's limit, half the rated torque), not 0.35.

Not checked: what the elliptic cone costs in seconds per update (the probes run beside a walk run, so their times
will not say), and whether the walk behaves the same under it. A policy that walks and grabs will need one setting.

**`grab_hold_a`** (seed 1) and **`grab_hold_b`** (seed 2), 1,500 updates each, from nothing, started 07:53 UTC beside
the walk run below. That breaks my rule of one timed job at a time: the grab is what the session is short of, and
this way both results are in by the 09:16 check-in. Seconds per update of these three runs are not comparable with any other run.

| Prediction, from `check_grab.py` at 1,500 updates | How sure |
|---|---|
| `grab_hold_a`: squeeze reward 0.3 a second or more over the last 100 updates. | 50% |
| `grab_hold_a`: picked up in half the tries or more. | 35% |
| `grab_hold_a`: held still for 2 s in 20% of tries or more. | 25% |
| `grab_hold_a`: held still for 2 s in half the tries or more. | 15% |
| `grab_hold_a` parks as the last three did: claw open beside the cube, squeeze under 0.1, nothing lifted. | 40% |
| The two seeds differ in "picked up" by more than 0.3. | 35% |

What each result leads to:

- A hold: the item set (15 to 45 mm, more shapes), friction 0.8 to 1.5 at random, a cost on claw torque, then real sight.
- A squeeze and no lift: a recorded try, looked at, before any change.
- Parked again: a share of training tries start as the hand test does, with the cube in the open claw, so the first
  thing learned is that closing keeps it.

## `rough_keep_plain_a`: 6,000 more updates of the unchanged walk task gain nothing

The control of `rough_keep_under1_a` (0045), from `rough_long_a` at 5,000 updates. EXIT 0, tests exit 0.

| Updates more | Share, all tiles | Ridges | Steps up | Falls per robot-minute | Flat commands lost, Flat-Remote's contacts | With Newton's contacts |
|---|---|---|---|---|---|---|
| 1,000 | 0.82 | 0.70 | 0.39 | 0.52 | standing | none |
| 2,000 | 0.84 | 0.73 | 0.40 | 0.57 | none | none |
| 3,000 | 0.82 | 0.71 | 0.42 | 0.62 | standing, backward 0.7 mph (off course in 29 of 32) | standing |
| 4,000 | 0.81 | 0.69 | 0.41 | 0.62 | none | none |
| 5,000 | 0.82 | 0.69 | 0.43 | 0.62 | standing | none |
| 6,000 | 0.82 | 0.70 | 0.43 | 0.61 | standing | none |

Sha256 starts: 2,000 `bd03526112b5b80a`, 4,000 `8cbe768e378fbafe`, 6,000 `18c2195b5376d38e`.

- **The plain task is at its plateau.** Share 0.81 to 0.84 at every checkpoint, where it started (0.82).
- **The foot cost is what moved the walk**, on the things it was for: at 6,000 updates ridges 0.82 against 0.70 and
  steps up 0.50 against 0.43. On the 7th ridge level 0.143 m/s against 0.083.
- **The share flatters the foot-cost arm.** It walks slower on the flat tile (0.170 m/s against 0.174 to 0.198), and
  the share divides by that. In metres a second: over all tiles 0.152 against 0.161 for the plain arm at 4,000;
  ridges 0.140 against 0.136; steps up 0.085 against 0.081. A real gain on high things, a small one.
- **The plain arm never parks a command and falls less** (0.61 against 0.98 a robot-minute).

| Prediction (0042) | How sure | Result |
|---|---|---|
| `rough_keep_under1_a` is ahead of `rough_keep_plain_a` on the ridges share by 0.03 or more. | 55% | Held: 0.12 at 6,000 updates. |
| `rough_keep_plain_a`: share over all levels between 0.80 and 0.86. | 60% | Held: 0.81 to 0.84 at every checkpoint. |
| Both fall more than 0.54 per robot-minute at 6,000 updates. | 65% | Held: 0.61 and 0.98. |
| Neither parks a command at any tested checkpoint. | 55% | Not held, by the foot-cost arm alone (0045). |

**The kept walk is now `rough_keep_plain_a` checkpoint 4,000** (my choice): one of two checkpoints in either arm that
lose no command, standing included, under both contact models; the fastest over all tiles and on the flat tile; 0.62
falls a robot-minute. The foot-cost arm's last checkpoint crosses high things better and is not kept: it falls half
again as often and walks off course on slow forward under Flat-Remote's contacts.

## `rough_keep_under1_a2`: the foot-cost arm, 3,000 more updates

Started 07:28 UTC, from `rough_keep_under1_a` at 6,000, same task, seed 1; tested at 1,000, 2,000 and 3,000. One
change: time. It parked two commands on the way and both came back; the question is whether it settles into a walk
that climbs and also passes the flat tests. Written at 07:53, as its first test starts; I have not seen it.

| Prediction | How sure |
|---|---|
| Share over all tiles 0.89 or more at 3,000. | 55% |
| Ridges share 0.85 or more at 3,000. | 40% |
| Steps up share 0.55 or more at 3,000. | 30% |
| More than 0.98 falls a robot-minute at 3,000. | 60% |
| It parks a command (stands still in more than 3 of 32 tries) at one of the three checkpoints. | 50% |
| At 3,000 it loses no flat command but standing under Flat-Remote's contacts. | 35% |

## Hours

21.9 of 42 used: about 15 on the walk, 2.2 on the grab. The GPU stood idle from 07:21 to 07:28. After these runs
(about 09:20) 18.7 are left. The order I will put to the owner at the 24-hour report: the grab until it holds, its
item set and its production run; get-up; jump last and the first to go.
