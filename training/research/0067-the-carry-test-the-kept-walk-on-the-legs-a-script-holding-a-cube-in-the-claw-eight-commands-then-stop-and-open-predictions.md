# 0067 · The carry test: the kept walk on the legs, a script holding a cube in the claw, eight commands, then stop and open; predictions

8 December 2026, 10:07 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 48.4 of 58. The owner's order for
the hours left (10:05 UTC): hold standing, then walk and turn while carrying, then drop. The standing hold is queued
(0066). This is the test for the second and third, written while the queue runs. Nothing is trained for it.

**Also from the owner (10:05 UTC):** the poor grabs that come from a poor reward are good material for the two video
accounts and must be documented for them. A subagent is writing `docs/training-footage-2026-12-a.md` in the
Autonomous-Robotics repository from these notes and the recorded tries.

## The question

The kept walk (`rough_keep_plain_a` at 4,000) drives the 12 leg joints. It was trained with the arm moved by script
between the website's poses and with 8 g in the claw. Does it walk and turn with the arm holding a real item, and
does a claw that is simply held shut keep the item while the body walks? If yes to both, carrying needs no training,
only a grab that ends in a pose the walk can start from.

## The task and the test

**`Scorbi-Carry`** (`carry.py`): the walk's own flat task (`Scorbi-Velocity-Flat-Remote`) with a 25 mm cube of 20 g in
every world, the grab's friction cone (elliptic, impratio 100; without it no pinch holds, 0046), the cube's friction
at 1.5 (a soft tip), and the robot starting level at its world's origin.

**`check_carry.py`**, 1,024 robots, 128 a command. The walk's mean action on the legs; the arm by script, pointing
straight down in front of the body (shoulder 0, elbow -1.57: the hand test's pose, the cube 50 mm over the floor
with the body standing).

1. Settle, 1.5 s told to stand: as the hand test (0046), the cube is put at the grip point and kept there from 0.5 s
   to 1.0 s while the claw shuts to its target, -0.05 rad. In the hand test that is about 0.17 N m, half the rated
   torque.
2. Carry, 10 s, one command a robot: stand; forward 0.16 m/s (0.36 mph, the kept walk's speed on house ground);
   forward 0.31 m/s (0.7 mph); backward 0.16; sideways 0.15; turn left and right at 1 rad/s; forward 0.16 while
   turning 0.8.
3. Stop, 1 s told to stand.
4. Drop, 2 s told to stand with the claw's target at open.

"Kept": the cube within 40 mm of the grip point and 20 mm or more over the floor at every step from when it is let
go to the end of the carry. "Put down": kept to the stop, and 2 s after the claw opens the cube's middle is under
20 mm over the floor and at rest. "Speed": what the body did over the last 8 s of the carry as a share of what it was
told. `--item away` is the control: the cube 30 m off, the claw shut on nothing.

## What I have seen

Two tries of the tool with 64 robots (8 a command) and a carry of 3 s, to see that it runs:

- With the claw's target at 0.09 rad the cube was lost in half a second everywhere: I had the angle at which the claw
  touches a 25 mm cube wrong (it is 0.06, 0046), and the claw never touched it.
- With -0.05 and the hand test's way of putting the cube in: the walk did 0.94 to 1.04 of what it was told on every
  command; no robot fell; the cube was kept by 8 of 8 standing and at 0.36 mph forward, 0 of 8 backward, 2 of 8 at
  0.7 mph. Claw's torque 0.16 N m. The body's origin was 62 mm over the floor (72 in the walk's own tests).

So these predictions are made after a look at 8 robots a command for 3 s, not blind.

## Four tests (from `/workspace/Scorbi`, code commit: this note's; each 1,024 robots, 64 tries recorded)

1. The test as above.
2. The control: `--item away`.
3. One change: the cube's friction 0.8 (bare PETG).
4. One change: the claw's target -0.12 rad (about 0.27 N m in the hand test).

| Prediction | How sure |
|---|---|
| Test 1: the walk does 0.9 of what it is told or more on each of the seven moving commands. | 65% |
| Test 1: fell in under 2% of tries. | 65% |
| Test 1, stand: the cube is kept in 95% of tries or more. | 70% |
| Test 1, forward 0.36 mph: kept in half the tries or more. | 45% |
| Test 1, all commands: kept in half the tries or more. | 30% |
| Test 1: of the tries that kept it to the stop, put down in 90% or more. | 60% |
| Test 2: each command's speed is within 0.05 of test 1's share. | 60% |
| Test 3: kept in fewer tries than test 1, by 10 points or more. | 60% |
| Test 4: kept in more tries than test 1, by 10 points or more. | 35% |

What each result leads to:

- **It walks and keeps the cube on most commands:** carrying is the walk network on the legs with the claw held shut.
  What is left is the hand-over from the grab's final pose, and a clip for the owner of walk, turn, stop, drop.
- **It walks and loses the cube:** the walk shakes the claw more than a fixed squeeze holds. The recorded tries say
  when in the stride and which way the cube goes. Then, in this order: the squeeze and the arm's pose (tests, no
  training); a carry task that trains the walk's legs with a cube in the claw and pays for keeping it.
- **It does not walk:** the walk is trained on from its checkpoint with the cube in the claw.
- **The control walks differently from test 1:** the cube's 20 g at the end of the arm matters to the walk, and the
  carry task above is needed whatever the claw does.

## Hours

48.4 of 58. The four tests take about a minute each beside the queue's run.
