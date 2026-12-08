# 0062 · A get-up task that starts with a robot lying: with every action zero 532 of 1,024 lie on their back and none rises; and a pass line for the grab without the 20 mm

8 December 2026, 05:33 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 43.6 of 52. The get-up of 0058
again, with the three mistakes of 0061 taken out, its control, and the probe queued behind the two grab runs of 0061.

## The task: `Scorbi-GetUp-Lie` (`getup.py`)

`Scorbi-GetUp` with two changes:

- **Let go clear of the floor:** 160 to 200 mm over the standing height (the body's origin at 234 to 273 mm), not 60
  to 120.
- **It lies before the policy has it:** for the first second of a try the motors hold the joint angles the robot
  was let go with, whatever the policy asks (`LetLieJointPositionAction`). Then 6 s as before. A try is 7 s.

Everything 0058 lists as left out is still left out: the robot's parts do not collide with each other, the floor is
flat and hard, the motors are the model's 1.18 N m.

`check_getup.py` reads the hold from the task: how the robot lies is read at the step the policy gets the motors, with
whether it lies still then (the body under 0.05 m/s and 0.5 rad/s); standing counts from that step, and so do the
times. `--seconds` is the time the policy has.

**The control, every action zero after the hold** (the stance is asked for), 1,024 robots, 8 s, EXIT 0:

| At the hand-over | Robots | Lay still | Body's origin over the floor | Stood up | Stands at the end |
|---|---|---|---|---|---|
| On its feet | 323 | 86% | 71 mm | 96.3% | 96.3% |
| On its side | 169 | 80% | 119 mm | 1 robot | 1 robot |
| On its back | 532 | 83% | 106 mm | none | none |
| All | 1,024 | 84% | 97 mm | 30.5% | 30.5% |

Of its 64 recorded tries none starts with a collision shape's middle under 43 mm over the floor, and none is thrown
upward in the first 0.08 s (`getup_look3.py`; 12 and 11 of 64 in `getup_a`). Over the hold the joints stay where
they were let go: 0.02 rad, median of each robot's largest change.

Six updates from nothing with 512 robots run (EXIT 0), with the rewards of `getup_a`'s first six.

## The probe: `getup_lie_a`, from nothing, 1,500 updates, seed 1

Queue `q_grab18.sh`, from `/workspace/Scorbi_rec`, code commit: this note's. Behind `q_grab17.sh` (0061). Tested with
`check_getup.py`, 1,024 robots, 8 s for the policy, 64 tries recorded.

| Prediction, `getup_lie_a` at 1,500 updates | How sure |
|---|---|
| On its feet at the hand-over: stands at the end in 95% of tries or more (96.3% with zero actions). | 70% |
| On its side: stood up in half the tries or more (1 of 169 with zero actions). | 55% |
| On its back: stood up in a fifth of the tries or more (none of 532). | 35% |
| All: stands at the end in half the tries or more (30.5%). | 45% |
| A leg motor is over the rated torque on over 5% of the steps. | 50% |
| No robot is lost by the simulator. | 85% |

What each result leads to:

- It rises from its back: the recorded tries are tested for its own parts passing through each other
  (`getup_look1.py`, which now finds a leg folded into the body). If under a tenth of them overlap by 10 mm or more,
  a clip for the owner, and the cost over the rated torque is next.
- From its side and not from its back: the recorded tries from the back before any more updates: what the legs and
  the arm do, and whether the joints' ranges allow a push that turns it at all.
- From neither: lying pays nothing and moving costs. The recorded tries, before the reward is changed.

## A second pass line for the grab: `held_slow_2s`

`check_grab.py` now also gives the share of tries with an unbroken 2 s in which the item is held and slower than
0.1 m/s, with no line on how far it is from the grip point (0061: the 20 mm of `held_still_2s` was set for a 25 mm
cube, and the flat box fails it half its held time while it is held slowly). `held_still_2s` stays as it is.

Before `getup_lie_a`, the same queue tests checkpoint 1,500 of `grab_rate_b`, `grab_rate_low_a`, `grab_rate_grip_a`,
`grab_rate_low_grip_a` and `grab_rate_low_b` again, each in its own task (`<run>/scorbi/grab/test_slow_last.json`).

| Prediction | How sure |
|---|---|
| `grab_rate_low_a`: held slow for 2 s in 90% of tries or more. | 60% |
| `grab_rate_low_a` is 5 points or more over `grab_rate_b` by this line (0.6 points by the old one). | 55% |

If the second holds, the low carry is the steadier hold by a test of 1,024 tries and not only by 64 recorded ones. If
not, what 0061 read from the recorded tries does not carry to the whole test, and the pass line stays the old one.

## Hours

43.6 of 52. `q_grab17.sh` ends at about 06:58 UTC, the five tests at about 07:05, `getup_lie_a` with its test at about
07:27.
