# 0047 · In the simulator that holds, the grab parks again: my squeeze reward paid the open claw. Tries that start in the hand

7 December 2026, 09:30 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 23.5. Result of `grab_hold_a`
(0046), what was wrong with it, and the two runs that follow. `rough_keep_under1_a2` finished training (EXIT 0) at
09:23 and is in its tests; its results are the next note's.

## `grab_hold_a`: parked, as the three before it

EXIT 0, 1,500 updates. `check_grab.py`, 1,024 robots, 10 s, in its own task (`Scorbi-Grab-Hold`):

| | `grab_hold_a` |
|---|---|
| Picked up | 0 |
| Held still for 2 s | 0 |
| Never off the floor at all | 98.7% |
| Reach reward at the end, a second | 0.78 |
| Squeeze reward at the end, a second (of 1) | 0.11 |
| Claw or arm over the servo's speed, share of steps | 0 and 0.02% |
| Body's path in 10 s | 0.08 m |
| Fell | 0 |
| Checkpoint 1,500, sha256 starts | `99830514f4134043` |

The 64 recorded tries, from 5 s to the end: the claw is at 0.925 rad, its open limit, in every robot at every step;
the shoulder at -0.08 to -0.09 and the elbow at -1.92, both at their limits; the body at 40 to 49 mm. The cube lies
beside the fingers, 14 mm off their plane (16 tries placed with the model's kinematics). The same pose as
`grab_clear_a`, `grab_pinch_a` and `grab_pinch_b`.

| Prediction (0046) | How sure | Result |
|---|---|---|
| Squeeze reward 0.3 a second or more. | 50% | Not held: 0.11. |
| Picked up in half the tries or more. | 35% | Not held: 0. |
| Held still for 2 s in 20% of tries or more. | 25% | Not held: 0. |
| Held still for 2 s in half the tries or more. | 15% | Did not happen. |
| Parks as the last three did: claw open beside the cube, squeeze under 0.1, nothing lifted. | 40% | Held, but for the squeeze number: 0.11, and see below for what that number is. |
| The two seeds differ in "picked up" by more than 0.3. | 35% | Not tested: I stopped `grab_hold_b` at update 438 (below). |

A simulator in which a pinch holds was needed (the hand test, 0046). It was not enough.

## What was wrong: the squeeze reward paid for an open claw

`squeeze` pays for the claw's motor pushing shut while the claw is stopped and the cube is within 20 mm. A claw held
against its open limit is pushed a little past it, the motor pushes back toward shut, the claw is stopped, and the
parked cube is within 20 mm. So the reward for pinching paid 0.06 to 0.11 a second for holding the claw wide open
next to the cube, in `grab_pinch_a`, `grab_pinch_b` and `grab_hold_a`. I wrote in 0046 that the 0.06 "is not a
pinch" and did not ask what it was paying for instead.

Second, and not checked (the test does not record actions): targets are held inside the joints' ranges whatever the
policy asks, so asking for far more costs nothing. A policy whose claw action sits far past the open limit cannot be
moved off it by its own exploring. That would explain a claw that is at 0.925 in every robot at every step while the
action noise is 0.5.

## Two runs, from commit `5382b9e`

**`Scorbi-Grab-Hold2`**: `Scorbi-Grab-Hold` with two changes, for the two things above:

- `squeeze` pays nothing while the claw is within 0.1 rad of its open limit.
- `beyond_range`: the amount by which targets are asked past their joints' ranges, squared and summed, at -0.2
  (1 rad past costs 0.2 a second, a fifth of reaching).

**`Scorbi-Grab-Hand`**: `Scorbi-Grab-Hold2` with one change. Half the tries start as the hand test does: the arm
pointing straight down from the standing body, the cube between the fingers 50 mm over the floor, the claw 1 mm from
closed on it (`reset_in_hand`). Closing the claw keeps the cube and is paid for a lift and a hold from the first
step. Not closing drops it under the open claw, 37 mm below it, which is where a pick-up from above starts. Checked
with no policy: with every action zero the cube is in the claw at the first step in 256 of 256 tries and is then
dropped, as it should be.

- **`grab_hand_a`**: `Scorbi-Grab-Hand`, seed 1, 3,000 updates, started 09:29 UTC. Tested on tries that all start on
  the floor at 1,500 and 3,000, and on tries that all start in the hand at 3,000 (`check_grab.py --in_hand 1`).
- **`grab_hold2_a`**: `Scorbi-Grab-Hold2`, seed 1, 1,500 updates, after it: the control of the in-hand start.

The order is by what I want most if the instance is lost (below).

| Prediction, from `check_grab.py` | How sure |
|---|---|
| `grab_hand_a`, tries from the hand, 3,000 updates: held still for 2 s in half the tries or more. | 60% |
| `grab_hand_a`, tries from the floor, 3,000: picked up in 10% of tries or more. | 30% |
| `grab_hand_a`, tries from the floor, 3,000: held still for 2 s in 20% of tries or more. | 20% |
| `grab_hand_a`, tries from the floor, 3,000: the claw is no longer at its open limit from 5 s on in most recorded tries. | 60% |
| `grab_hand_a` learns to hold from the hand and nothing from the floor (first row held, second not). | 40% |
| `grab_hold2_a`: the claw is no longer at its open limit from 5 s on in most recorded tries. | 55% |
| `grab_hold2_a`: picked up in half the tries or more. | 15% |
| `grab_hold2_a`: squeeze reward 0.3 a second or more. | 25% |

What each result leads to:

- A pick-up from the floor in either: the item set, friction 0.8 to 1.5 at random, a cost on claw torque.
- A hold from the hand and nothing from the floor: the missing piece is getting the open claw down over the cube. Then
  a reward for the claw over the cube and pointing down, or tries that start lower, before more hours on the reward.
- No hold from the hand at 3,000 updates: something in the task itself is wrong, and I look at recorded tries before anything else.

## Two jobs at once gained nothing

`grab_hold_a` and `grab_hold_b` ran beside the walk run (0046). Each then took 2.6 to 2.9 s an update: 0.8 s for a
grab run and 1.5 s for the walk run alone. `grab_hold_a` took 70 minutes, not 20, and the walk run 115, not 75. I
wrote that both grab results would be in by 09:16; one was. One after the other would have ended at about the same
time. The elliptic cone has its own cost: `grab_hand_a` runs at 1.3 s an update with the GPU nearly to itself, where
the grab runs before it took 0.8.

`grab_hold_b` (seed 2 of a task whose squeeze reward is wrong) was at update 438 at 09:22. I stopped it: its result
could not change what runs next. Its folder `2026-12-07_09-02-34_grab_hold_b` stays on the GPU and is not copied to Drive.

## The GPU host has no way out to the internet

From about 07:45 UTC every Isaac Lab start that loads the flat floor waits 3.5 minutes for NVIDIA's asset server and
then uses its local copy; at 09:25 the host could reach no site at all (three tried, 5 s each). vast.ai's own record
of the instance says `offline` while it runs and answers over ssh. Training is not affected, and copies to Drive go
through this orb. `ISAACSIM_ASSET_ROOT` now points at the local copy of the same files (in `q_grab5.sh`): a start
takes 30 s again. If the host goes down, what is not yet in Drive is `rough_keep_under1_a2` and the two runs above.

## Hours

23.5 of 42 used: about 17 on the walk, 3.5 on the grab. 18.5 left.
