# 0058 · Get up: the task and its first probe; with every action zero a robot dropped on its feet stands, and no other does

8 December 2026, 01:37 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 39.6 of 52. Written while
`grab_rate_b` (0056) trains. Get-up is the plan's fourth network and has never been trained.

## The task: `Scorbi-GetUp` (`getup.py`)

- **A try:** the robot is dropped from 60 to 120 mm over its standing height, turned any way (roll, pitch and yaw
  each drawn from the whole circle), its joints within 0.5 rad of the stance. 6 s. Nothing ends a try but its time.
- **The network:** all 15 joints. Target = stance + action for the legs and the arm (the walk's legs get a quarter
  of that), held inside each joint's range and low-passed at 0.3, as the grab's. Its inputs are the body's turning,
  the tilt, the joints' angles and speeds, and its last action: 51 numbers. No sight.
- **The reward, per second:** 2 for upright (the square of how upright: on its side a quarter), 3 for the body's
  height as a share of the standing height while upright, 3 in the stance while standing. Costs as the grab's:
  torque, joints over 90% of the servo's speed, targets asked past a joint's range, the change of action; and the
  joints' speed while standing, at -0.002.
- **Standing** is the body's up within 15 degrees of the world's and its origin at 85% of the standing height (62 mm).

What this version leaves out, each of which can make its answer too kind:

- **The model's parts do not collide with each other** (`self_collision_enabled=False`, as in every task so far). A leg
  can pass through the body or the arm on its way round. A get-up from the back is believed only after its recorded
  tries are checked for that.
- The floor is flat and hard. No drop from a stair or a couch (the plan's 200 to 600 mm), no soft motors in the air.
- The motors are the model's: 1.18 N m, three times the rated torque. The plan asks for a cost over the rated torque
  and for the head not to be hit; neither is in.

One mistake caught by the 6-update check: I had the cost on joint speed while standing at -0.02, and an untrained
policy's noise made standing cost what it pays. That is how the price on the body's motion stopped the grab's pick-up
(0055). It is at a tenth.

## The test: `check_getup.py`

1,024 robots, 8 s, no noise on what is measured, the policy's mean action. "Stood up": standing for an unbroken
second. "Stands at the end": standing through the last second with no joint over 1 rad/s. Each by how the robot lay
0.6 s after the drop: on its feet (up within 60 degrees), on its side, on its back (over 120). It also gives the
share of steps with a motor over the rated torque and at the limit, and with a joint over the servo's speed.

**The control, every action zero** (the stance is asked for from the first step):

| | Robots | Stood up | Stands at the end |
|---|---|---|---|
| Lay on its feet | 206 | 95.6% | 95.6% |
| Lay on its side | 322 | 0 | 0 |
| Lay on its back | 496 | 0 | 0 |
| All | 1,024 | 19.2% | 19.2% |

No robot lost by the simulator, no contact-overflow line. Two recorded tries rendered and looked at: one on its
back with its feet in the air, one on its side.

## The probe

`getup_a`: `Scorbi-GetUp`, 1,500 updates from nothing, seed 1, 4,096 robots, the settings' own action noise. Queue
`q_getup1.sh` from `/workspace/Scorbi_prod`, behind `q_grab15`. Code commit: this note's.

| Prediction, `getup_a` at 1,500 updates, the test above | How sure |
|---|---|
| Lay on its feet: stands at the end in 95% of tries or more (95.6% with zero actions). | 70% |
| Lay on its side: stood up in half the tries or more. | 55% |
| Lay on its back: stood up in a fifth of the tries or more. | 40% |
| All: stands at the end in half the tries or more (19.2% with zero actions). | 45% |
| A leg motor is at its torque limit on over 5% of the steps. | 60% |
| No robot is lost by the simulator. | 85% |

What each result leads to:

- It gets up from its back: the recorded tries are replayed with the parts colliding with each other, and counted.
  If they pass, the cost over the rated torque and the drops from a height come next.
- From its side and not from its back: 3,000 more updates once; then whether the joints' ranges allow the flip at
  all, which the plan left open.
- From neither: lying still pays nothing and moving costs; the recorded tries, before the reward is changed.

## Hours

39.6 of 52. `getup_a` starts when `grab_rate_covered_a` ends, at about 03:40 UTC, and takes about 40 minutes. The
03:16 check-in may move it.
