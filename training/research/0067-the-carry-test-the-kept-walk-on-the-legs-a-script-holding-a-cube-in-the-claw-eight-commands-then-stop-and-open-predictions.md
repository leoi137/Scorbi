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

## Results (8 December, 10:15 UTC)

Code `9031fd1`, from `/workspace/Scorbi`, 10:08 to 10:11 UTC beside the queue. Results and recorded tries on the GPU in
`/workspace/dev/carry/` (`held`, `away`, `friction08`, `claw012`).

| | kept, all | stand | forward 0.36 mph | forward 0.7 mph | backward | sideways | turn left | turn right | forward and turn | fell | claw's torque |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 the test | 12.5% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 4.6% | 0.117 N m |
| 3 friction 0.8 | 0.7% | 5.5% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 1.0% | 0.093 N m |
| 4 claw -0.12 | 14.5% | 100% | 15.6% | 0% | 0% | 0% | 0% | 0% | 0% | 3.0% | 0.170 N m |

Seconds to the loss, mean: test 1 4.4 (backward 2.4, sideways 3.5, forward 0.36 mph 5.9); test 3 2.2; test 4 forward
0.36 mph 7.6, sideways 5.6, backward 2.8.

Speed as a share of what was told:

| | forward 0.36 | forward 0.7 | backward | sideways | turn left | turn right | forward and turn |
|---|---|---|---|---|---|---|---|
| 1 with the cube | 0.95 | 0.92 | 1.03 | 0.93 | 0.90 | 0.92 | 1.02 |
| 2 no cube | 0.95 | 0.93 | 1.04 | 1.00 | 1.02 | 1.03 | 1.03 |

Test 2 (no cube): no robot fell of 1,024. Test 1's falls by command: forward 0.7 mph 19.5%, forward and turn 10.2%,
forward 0.36 mph 4.7%, turns 0.8% and 1.6%, stand, backward and sideways 0. The body's origin was 61.7 mm over the
floor in both. Of the 128 that stood and kept the cube, all 128 put it down when the claw opened (the cube then
12.4 mm over the floor, lying flat, 20 mm from the grip point).

| Prediction | Result |
|---|---|
| Test 1: the walk does 0.9 or more on each moving command (65%) | **Right**, narrowly: the lowest is 0.90 (turn left). |
| Test 1: fell in under 2% (65%) | **Wrong**: 4.6%. |
| Test 1, stand: kept in 95% or more (70%) | **Right**: 100%. |
| Test 1, forward 0.36 mph: kept in half or more (45%) | **Wrong**: 0%. The 8 of 8 in the 3 s try were 3 s; the mean loss is at 5.9 s. |
| Test 1, all: kept in half or more (30%) | **Wrong**: 12.5%, all of it the standing robots. |
| Test 1: of those that kept it to the stop, put down in 90% or more (60%) | **Right**: 128 of 128, all standing robots. |
| Test 2: each command's speed within 0.05 of test 1's (60%) | **Wrong**: sideways 1.00 against 0.93, turns 1.02 and 1.03 against 0.90 and 0.92. Forward and backward agree to 0.01. |
| Test 3: fewer kept than test 1 by 10 points or more (60%) | **Right**: 0.7% against 12.5%; at friction 0.8 even the standing robots lose it (5.5% kept, loss at 3.5 s). |
| Test 4: more kept than test 1 by 10 points or more (35%) | **Wrong**: 14.5% against 12.5%, inside one test's spread. It is lost later, not kept. |

### How the cube is lost (64 recorded tries a test, 8 a command; `carry_look1.py`, `carry_look2.py` in the orb's scratch)

- **Every loss in all three tests is by height, none by distance.** At the step it counts as lost the cube is 3 to
  11 mm from where it sat in the claw (it has slid 1 to 11 mm down the fingers and 2 to 11 mm forward), and its
  middle has passed under 20 mm over the floor.
- **The cube starts 30 mm over the floor, not 50** (see Corrections). So "lost" here is 10 mm of slide, or of the
  claw dipping, or both. In the backward walk the cube has slid 1 mm and the body is pitched 9 degrees nose down
  (120 mm ahead of the origin that is 19 mm): there the claw dipped and the cube was still in it. In the forward walk
  at 0.36 mph it has slid 11 mm with the body pitched 4 degrees: there it slid.
- So the test as written cannot tell a dropped cube from a cube carried low. The tool now also gives, at the end of
  the carry, the share with the cube within 40 mm of the grip point at any height, and how low the cube came while
  kept.
- **The falls are robots treading on the cube they dropped** (4 recorded falls, so a reading, not a count): in each
  the cube was lost 0.3 to 5 s before the fall and lies 54 to 75 mm from the body's origin along the floor, under the
  legs. With no cube no robot fell.
- The slower sideways walk and turns with the cube (0.07 to 0.12 of the told speed) may be the load or may be the
  dropped cube in the way: at friction 0.8, where the cube is gone after 2 s, the turns do 1.00 and sideways 0.91.
  Not told apart.

### What this says

- The kept walk walks and turns with a 20 g cube at the end of the arm as it does without: it needs no training for
  this weight, arm down.
- A claw held at a fixed target does not keep the cube through a walk in this pose, and squeezing 45% harder buys
  2 s. The cube creeps down the fingers. At friction 0.8 it creeps out standing still, which I did not expect of a
  20 g cube under this squeeze; how much of the creep is the simulator's soft contact and how much a real claw would
  show is not known. The grabs trained in this simulator held for 2 s, and their 2 s say nothing about 10.
- The pose is wrong for carrying: the cube's bottom edge starts 18 mm over the floor, and the walk's pitch alone
  moves the claw 8 to 19 mm.

## Corrections (8 December, 10:15 UTC)

- "The cube 50 mm over the floor with the body standing" (the test's description, and `carry.py`'s text) is wrong:
  it is 30 mm. The body's origin is at 62 mm in this task, not 73.5, the grip point is 23 mm under it, and the body
  stands pitched 4 degrees nose down with the arm in this pose.

## Second round: four more tests, one change each from test 1 (predictions, 10:15 UTC)

5. Test 1 again with the new measures (the same settings; also one more sample of the spread).
6. The arm in the website's carry pose, which the walk was trained with: shoulder 1.6, elbow -1.8 (the upper arm up,
   the hand 0.2 rad under level, the cube high over the floor). The arm has 0.5 s to get there before the cube is put
   in the claw; the recorded joints at let-go say whether it did.
7. The claw's target -0.30 rad (by the hand test's slope about 0.3 to 0.4 N m, the rated torque).
8. The control of 6: the same pose, no cube.

| Prediction | How sure |
|---|---|
| Test 5: kept within 4 points of 12.5%. | 80% |
| Test 5: at the end of the carry the cube is within 40 mm of the grip point in under half of the moving tries (it is dropped, not carried low). | 60% |
| Test 6: the arm is within 0.1 rad of the pose at let-go. | 60% |
| Test 6: the walk does 0.9 or more on each moving command. | 65% |
| Test 6: fell in under 2%. | 60% |
| Test 6: kept in half the tries or more, all commands. | 40% |
| Test 6: kept in more tries than test 1 by 10 points or more. | 65% |
| Test 7: the claw's torque is 0.25 to 0.40 N m. | 60% |
| Test 7: kept in 30% or more, all commands. | 35% |
| Test 8: no more than 1% fell. | 75% |

If the carry pose keeps the cube: the carry is the walk plus the website's own carry pose, and what is left is the
arm's move from the grab's end to that pose with the cube in the claw. If it does not: a carry task that trains the
claw and arm with the legs walking (the walk's network frozen on the legs) and pays for the cube staying at the grip
point.

## Second round: results (8 December, 10:19 UTC)

Code `fd0ab53`, 10:16 to 10:19 UTC. On the GPU: `/workspace/dev/carry/` `held2`, `pose_carry`, `claw030`,
`pose_carry_away`.

| | kept, all | stand | forward 0.36 mph | forward 0.7 mph | backward | sideways | turn left | turn right | forward and turn | fell | claw's torque |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 test 1 again | 12.5% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 3.9% | 0.118 N m |
| 6 the website's carry pose | 19.6% | 100% | 20.3% | 0% | 4.7% | 28.9% | 1.6% | 0% | 1.6% | 2.5% | 0.122 N m |
| 7 claw -0.30 | 12.7% | 100% | 1.6% | 0% | 0% | 0% | 0% | 0% | 0% | 2.8% | 0.325 N m |

- **Test 5:** at the end of the carry the cube is still within 40 mm of the grip point in 0 to 25% of the tries of each
  moving command (9% over the seven). It is dropped, not carried low.
- **Test 6:** the arm was at the pose when the cube was let go (shoulder 1.59, elbow -1.81), the cube 198 mm over the
  floor. Every loss is by distance: at the loss the cube is 38 to 45 mm under where it sat in the claw, 147 to 164 mm
  over the floor. It falls out of the pinch, later than with the arm down (mean 7.3 s at 0.36 mph forward against
  6.1; 6.9 against 2.4 backward). The walk with it: 0.95, 0.89, 1.04, 0.95, 0.99, 1.00, 0.97 of what it was told.
- **Test 7:** nearly three times test 1's squeeze, the motor's rated torque, and the cube is kept by the same share
  and lost about a second later.
- **Test 8** (the carry pose, no cube): no robot fell of 1,024; 0.94, 0.90, 1.05, 0.97, 1.04, 1.03, 0.97.

| Prediction | Result |
|---|---|
| Test 5: kept within 4 points of 12.5% (80%) | **Right**: 12.5%. |
| Test 5: within 40 mm of the grip point at the end in under half of the moving tries (60%) | **Right**: 9%. |
| Test 6: the arm within 0.1 rad of the pose at let-go (60%) | **Right**: 0.01 off. |
| Test 6: the walk does 0.9 or more on each moving command (65%) | **Wrong**, narrowly: 0.89 at 0.7 mph, and 0.90 there with no cube. |
| Test 6: fell in under 2% (60%) | **Wrong**: 2.5%, again robots with a dropped cube; none without. |
| Test 6: kept in half or more (40%) | **Wrong**: 19.6%. |
| Test 6: more kept than test 1 by 10 points or more (65%) | **Wrong**: 7 points. |
| Test 7: the claw's torque 0.25 to 0.40 N m (60%) | **Right**: 0.325. |
| Test 7: kept in 30% or more (35%) | **Wrong**: 12.7%. |
| Test 8: no more than 1% fell (75%) | **Right**: none. |

### What the two rounds say together

- The walk does its job in both arm poses, with and without the cube. Carrying is not a walking problem at 20 g.
- The loss does not depend on how hard the claw squeezes (0.12, 0.17 and 0.33 N m: 12.5%, 14.5%, 12.7% kept) and
  does depend on the friction number (0.8: gone in 2 s, and gone standing still). A grip that fails by too little
  friction force would be helped by three times the squeeze. This one is not. That is the mark of the simulator's
  friction being soft: under a load along the surface the contact creeps at a rate set by the solver's friction
  stiffness (`impratio`, here 100, and the friction number), whatever the squeeze, and a walk's shaking loads it all
  the time. This is a reading of the numbers and of how this solver's elliptic cone is built, not yet a test of it.
- If it is right, the grabs trained here fight the same creep (their shake while holding may be regripping), their
  2 s holds would not last 10, and no reward will make a held item stay through a walk at this setting.

## Third round: the friction stiffness (predictions, 10:19 UTC)

`check_carry.py --impratio` sets the solver's ratio for this test only. One change each:

9. Test 1 with impratio 1000.
10. Test 6 (the website's carry pose) with impratio 1000.
11. Test 2 (no cube) with impratio 1000: does the walk still walk in the stiffer simulator.
12. Test 1 with impratio 300.

| Prediction | How sure |
|---|---|
| Test 9: kept in half the tries or more, all commands. | 45% |
| Test 9: on every moving command the cube is kept by more robots than in test 1, or lost later. | 70% |
| Test 10: kept in half the tries or more. | 50% |
| Test 11: no more than 1% fell, and every command's speed within 0.05 of test 2's. | 60% |
| Test 12: kept by a share between test 1's and test 9's (within 4 points at either end). | 60% |

If the stiffer setting keeps the cube and the walk is unharmed: the carry is the walk with the claw shut; the grabs
should be tested (and the next ones trained) at that setting; the creep goes on the list of what in this simulator is
not the real claw. If it does not: the reading above is wrong and the recorded tries are looked at again before
anything is trained.

## Third round: results (8 December, 10:24 UTC)

Code `0b94717`, 10:20 to 10:24 UTC. On the GPU: `/workspace/dev/carry/` `imp1000`, `imp1000_pose_carry`,
`imp1000_away`, `imp300`.

| | kept, all | stand | forward 0.36 mph | forward 0.7 mph | backward | sideways | turn left | turn right | forward and turn | fell |
|---|---|---|---|---|---|---|---|---|---|---|
| 9 impratio 1000 | 16.8% | 100% | 22.7% | 0% | 0% | 0% | 0% | 11.7% | 0% | 2.7% |
| 10 the carry pose, impratio 1000 | 16.4% | 100% | 17.2% | 1.6% | 0% | 10.2% | 0.8% | 0% | 1.6% | 2.4% |
| 12 impratio 300 | 12.4% | 99.2% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 2.3% |

Test 11 (impratio 1000, no cube): no robot fell; speeds 0.95, 0.93, 1.04, 1.00, 1.02, 1.04, 1.03, each within 0.002
of test 2's.

| Prediction | Result |
|---|---|
| Test 9: kept in half or more (45%) | **Wrong**: 16.8%. |
| Test 9: on every moving command kept by more, or lost later, than test 1 (70%) | **Wrong**: at 0.7 mph it is lost sooner (3.9 s against 4.4 s). Later on the other six. |
| Test 10: kept in half or more (50%) | **Wrong**: 16.4%, against 19.6% at impratio 100. |
| Test 11: no more than 1% fell, speeds within 0.05 of test 2's (60%) | **Right**. |
| Test 12: between test 1's and test 9's (60%) | **Right**: 12.4%. |

**My reading after the second round was wrong.** The solver's friction stiffness is not what loses the cube. Ten times
the stiffness does cut the slide of a cube held still (1.3 mm/s to 0.2 mm/s in the half second before the command
starts, `carry_look3.py`), and the walk loses the cube all the same.

### What the recorded tries show instead: the cube turns in the pinch

`carry_look3.py` follows the cube against the body from let-go to the loss (8 tries a command):

| | cube's turn against the body, standing 10 s | walking: at the loss | walking: the most before the loss |
|---|---|---|---|
| 5 arm down | 7 degrees | 21 to 63 degrees | 22 to 82 degrees |
| 6 the carry pose | 11 degrees | 41 to 122 degrees | 86 to 161 degrees |
| 7 claw -0.30 | 16 degrees | 14 to 80 degrees | 14 to 86 degrees |
| 9 impratio 1000 | 11 degrees | 13 to 65 degrees | 21 to 86 degrees |
| 10 the carry pose, impratio 1000 | 1 degree | 98 to 121 degrees | 141 to 163 degrees |

- A cube pinched between two fingers turns by a third of a turn before it leaves. It is not sliding out of a firm
  grip: it is turning about the line between the two fingers' contacts and working its way out as it turns.
- That fits everything the first three rounds found: more squeeze does not help (a contact that cannot resist a
  twist resists none however hard it is pressed), stiffer friction does not help, and a walk (which swings the cube
  about that line at every step) loses it where standing keeps it.
- Why the simulator lets it: every contact here has three dimensions (push, and slide two ways). A contact point then
  has no friction against twisting about its own normal. Two fingers that each touch the cube at one point, or along
  one line, hold it like an axle. A real finger pad touches over an area and resists the twist. The solver has the
  setting for it (a fourth contact dimension, torsional friction, 5 mm by Newton's default: about a pad's size), and
  another for several contact points where flat faces meet (`enable_multiccd`). Neither is on in any task of this
  session.
- Not checked: how many contact points each finger makes on the cube, and what the fingers' collision shapes are.

## Fourth round: contacts that resist a twist (predictions, 10:24 UTC)

`check_carry.py --condim 4` gives the cube's contacts the fourth dimension; `--multiccd` turns the contact patches on.

13. Test 6 (the carry pose) with condim 4.
14. Test 1 (arm down) with condim 4.
15. Test 6 with multiccd.
16. Test 13 with the cube's friction at 0.8 (bare PETG).

| Prediction | How sure |
|---|---|
| All four run to the end without the solver running out of room. | 70% |
| Test 13: kept in half the tries or more, all commands. | 50% |
| Test 13: on every command the cube turns less than 30 degrees at most (8 recorded tries each). | 55% |
| Test 14: kept in 30% or more. | 40% |
| Test 15: kept in half or more. | 35% |
| Test 16: kept in half of test 13's share or more. | 45% |

## Fourth round: results (8 December, 10:28 UTC)

Code `d29ac82`, 10:24 to 10:28 UTC. On the GPU: `/workspace/dev/carry/` `c4_pose_carry`, `c4`, `ccd_pose_carry`,
`c4_pose_carry_f08`. `c4_pose_carry` is also on the orb (`/home/user/workspace/rec/carry/`).

| | kept, all | stand | forward 0.36 mph | forward 0.7 mph | backward | sideways | turn left | turn right | forward and turn | put down | fell |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 13 the carry pose, condim 4 | **100%** | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0 |
| 14 arm down, condim 4 | 63.1% | 100% | 100% | 4.7% | 0% | 0% | 100% | 100% | 100% | 62.6% | 0 |
| 15 the carry pose, multiccd | 17.9% | 100% | 10.9% | 0% | 3.1% | 26.6% | 1.6% | 0% | 0.8% | 15.9% | 3.0% |
| 16 the carry pose, condim 4, friction 0.8 | **100%** | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0 |

- **Test 13:** 1,024 of 1,024 robots kept the cube through 10 s of their command, through the stop, and put it down
  when the claw opened. No robot fell. The walk did 0.96, 0.89, 1.04, 0.95, 1.02, 1.04, 0.98 of what it was told
  (with no cube in this pose, test 8: 0.94, 0.90, 1.05, 0.97, 1.04, 1.03, 0.97). The cube turned 2 degrees at most
  against the body (161 without the fourth dimension), and slid 13 to 21 mm in the claw over the 10 s, about
  1.5 mm/s.
- **Test 14:** with the arm down the cube is in the claw at the end of the carry in every try (1,024 of 1,024). The
  37% counted as lost are the cube carried under 20 mm over the floor in the backward, sideways and 0.7 mph walks: the
  pose, not the grip.
- **Test 15:** the contact patches change nothing here (17.9% against test 6's 19.6%).
- **Test 16:** on bare PETG's friction the same as on the soft tip's.

| Prediction | Result |
|---|---|
| All four run to the end (70%) | **Right**. |
| Test 13: kept in half or more (50%) | **Right**: 100%. |
| Test 13: the cube turns under 30 degrees at most on every command (55%) | **Right**: 2 degrees. |
| Test 14: kept in 30% or more (40%) | **Right**: 63.1%, and in the claw in 100%. |
| Test 15: kept in half or more (35%) | **Wrong**: 17.9%. |
| Test 16: kept in half of test 13's share or more (45%) | **Right**: 100%. |

### What this settles

- **Walking, turning, stopping and putting down with a 20 g cube in the claw needs no training.** It is the kept walk
  on the legs, the arm in the website's carry pose, the claw's target held at -0.05 rad (0.14 N m, under half the
  rated torque), and the claw's target at open to put it down.
- **What was missing was in the simulator, not in the robot or the walk:** a contact that resists a twist. With three
  contact dimensions a two-finger pinch is an axle. With four, at Newton's default 5 mm, it is a grip.
- **Every grab of this session was trained and tested on the axle.** The shake during the hold (0051), the swing
  that loses the item (0060) and perhaps the lying down (0066) may be the networks coping with an item that turns in
  the claw. Not tested yet. The standing grabs now training (0066) are on the axle too.
- **Is the fourth dimension honest?** A flat pad on a flat face touches over an area and does resist a twist. The
  5 mm is Newton's default, not a measurement of Scorbi's finger: it stands for a contact patch of about that
  radius. A ball or a pen touches a hard finger over far less. So it is fair for boxes and for a soft tip, and
  generous for round hard items on hard fingers until the real claw is measured. This goes on the list of things to
  measure on the built robot.

## Fifth round: half a minute (predictions, 10:28 UTC)

The cube still slides 1.5 mm/s in the claw. At that rate it would be 45 mm off after 30 s, and 40 mm counts as lost.

17. Test 13 with a carry of 30 s.
18. Test 17 with impratio 1000 (which cut the standing slide from 1.3 to 0.2 mm/s in round three).
19. Test 16 (friction 0.8) with a carry of 30 s.

| Prediction | How sure |
|---|---|
| Test 17: kept in half the tries or more. | 50% |
| Test 18: kept in 95% or more, or in more tries than test 17. | 65% |
| Test 19: kept in half or more. | 45% |

## Fifth round: results (8 December, 10:32 UTC)

Code `d29ac82`, 10:28 to 10:32 UTC. On the GPU: `/workspace/dev/carry/` `c4_pose_carry_30s`,
`c4_pose_carry_30s_imp1000`, `c4_pose_carry_30s_f08`.

| 30 s of carry, the carry pose, condim 4 | kept, all | stand | forward 0.36 mph | forward 0.7 mph | backward | sideways | turn left | turn right | forward and turn | fell |
|---|---|---|---|---|---|---|---|---|---|---|
| 17 | 13.3% | 100% | 0% | 0% | 0% | 6.2% | 0% | 0% | 0% | 1.0% |
| 18 impratio 1000 | 12.5% | 100% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 2.3% |
| 19 friction 0.8 | 33.2% | 100% | 0% | 100% | 65.6% | 0% | 0% | 0% | 0% | 0.2% |

Seconds from the start of the try to the loss, mean, test 17: 17.3, 16.2, 15.0, 16.6, 15.1, 13.1, 19.0 (the carry
starts at 1.5 s). Test 18 the same to within a second. Test 19: 21.8, none, 30.8, 22.9, 15.0, 12.7, 19.0.

| Prediction | Result |
|---|---|
| Test 17: kept in half or more (50%) | **Wrong**: 13.3%, the standing robots. Every walking robot loses the cube between 12 and 18 s of walking. |
| Test 18: kept in 95% or more, or in more than test 17 (65%) | **Wrong**: 12.5%, lost at the same times. |
| Test 19: kept in half or more (45%) | **Wrong**: 33.2%. But more than at friction 1.5, and at 0.7 mph all 128 kept it. I did not expect less friction to keep more. |

**The 100% of test 13 is true of 10 s and not of 30.** In the recorded tries of test 17 the cube does not turn (1 degree
standing; the turn of 40 to 130 degrees is in the last tenth of a second, as it leaves). It moves along the fingers
towards their tips, 20 mm forward and 14 mm up in the body's frame a tenth of a second before it leaves, at about
3 mm/s while the robot walks, and not at all while it stands. The friction stiffness does not change it (test 18).
The fingers point forward, 0.2 rad under level, in this pose. So each step walks the cube a little further out
between the fingers. Why it goes out and not in, and why less friction slows it, I do not know.

## Sixth round: against the slide (predictions, 10:32 UTC)

One change each from test 17 (30 s, the carry pose, condim 4):

20. The claw's target -0.30 rad (the rated torque). In rounds one and two the squeeze did not matter, but there the
    cube left by turning.
21. The elbow at -1.1 in place of -1.8: the hand 0.5 rad over level, so the fingers point up and the cube's weight
    pulls it towards the claw's root.
22. The elbow at -0.6: the hand 1.0 rad over level.

The walk was not trained with the arm in the poses of 21 and 22.

| Prediction | How sure |
|---|---|
| Test 20: kept in half or more. | 35% |
| Test 21: kept in half or more. | 50% |
| Test 22: kept in as many as test 21 or more. | 55% |
| Tests 21 and 22: the walk does 0.85 or more of what it is told on every command, and under 2% fall. | 55% |

## Sixth round: results (8 December, 10:37 UTC)

Code `d29ac82`, 10:33 to 10:36 UTC. On the GPU: `/workspace/dev/carry/` `c4_30s_claw030`, `c4_30s_elbow11`,
`c4_30s_elbow06`.

| 30 s, condim 4 | kept, all | stand | every walking command | seconds to the loss (from the try's start) | fell |
|---|---|---|---|---|---|
| 17 (from round five) | 13.3% | 100% | 0 to 6% | 13 to 19 | 1.0% |
| 20 claw -0.30 (0.24 N m mean) | 12.5% | 100% | 0% | 11 to 15 | 3.2% |
| 21 elbow -1.1, the hand 0.5 rad up | 12.5% | 100% | 0% | 11 to 17 | 4.7% |
| 22 elbow -0.6, the hand 1.0 rad up | 12.5% | 100% | 0% | 9 to 16 | 10.2% |

In test 22 the walk itself suffers: 0.80 of the told speed at 0.7 mph with 34% falling, and 47% falling sideways.

| Prediction | Result |
|---|---|
| Test 20: kept in half or more (35%) | **Wrong**: 12.5%, and lost sooner than with the lighter squeeze. |
| Test 21: kept in half or more (50%) | **Wrong**: 12.5%. |
| Test 22: as many as test 21 or more (55%) | **Right**, emptily: both keep only the standing robots. |
| Tests 21 and 22: the walk 0.85 or more everywhere, under 2% fall (55%) | **Wrong**: 4.7% and 10.2% fall. |

The cube walks out with the fingers pointing up as it does with them pointing down, and faster the harder it is
squeezed. Its weight is not what moves it.

### The fingers (read from `scorpion/scorpion.xml`, not tested yet)

Both fingers are boxes. The fixed one's inner face is at y = -11.5 mm on the forearm. The moving one turns about a
vertical pin 36 mm behind the grip point, and its inner face is at y = +11.5 mm when the claw's joint is at 0. So:

- the two faces are parallel only at joint angle 0, a gap of 23 mm;
- on anything wider the moving face is turned open: on the 25 mm cube by 0.06 rad (3.4 degrees), touching the cube
  along its edge nearest the pin, and the gap widens towards the tips. A squeeze then has a part that pushes the
  item out along the fingers, and the harder the squeeze the larger that part;
- on anything narrower than 23 mm the moving face is turned shut, the tip touches first, and the same squeeze pushes
  the item in, towards the palm.

Friction is far more than enough to hold a 3.4 degree wedge still (and the standing robots keep the cube for 30 s).
A walk shakes the contact, and each time it lets go a little the wedge moves the cube one way only. That would give
what the tests found: out along the fingers at any hand angle, faster with more squeeze. It does not explain why
less friction slowed it (test 19).

## Seventh round: the cube's width (predictions, 10:37 UTC)

`check_carry.py --size` sets the cube's width (its 20 g stay). One change each from test 17 (30 s, the carry pose,
condim 4), with the claw's target moved so that it is again 0.11 rad past where it touches:

23. A 20 mm cube, claw -0.20.
24. A 22 mm cube, claw -0.14.
25. A 28 mm cube, claw +0.03.

| Prediction | How sure |
|---|---|
| Test 23: kept in half the tries or more, all commands. | 55% |
| Test 24: kept in more tries than test 17 by 10 points or more. | 55% |
| Test 25: lost sooner than in test 17 on five of the seven walking commands or more. | 60% |

If the narrow cubes stay and the wide one goes sooner: the wedge is the cause. Then a carry that lasts needs fingers
whose faces meet the item flat (a pad that can turn on the finger, or a soft tip that gives), which is a note for
the claw's design and for the model, and until then a held item is carried for about 10 s at a time or regripped. If
not: the reading is wrong.

## Seventh round: results (8 December, 10:42 UTC)

Code `6e09355`, 10:37 to 10:42 UTC. On the GPU: `/workspace/dev/carry/` `c4_30s_size20`, `c4_30s_size22`,
`c4_30s_size28`.

| 30 s, the carry pose, condim 4 | kept, all | stand | walking commands | seconds to the loss | fell |
|---|---|---|---|---|---|
| 17 the 25 mm cube | 13.3% | 100% | 0 to 6% | 13.1 to 19.0 | 1.0% |
| 23 20 mm | 14.4% | 100% | 0 to 14% | 12.4 to 19.6 | 0 |
| 24 22 mm | 14.1% | 100% | 0 to 13% | 12.7 to 18.4 | 0 |
| 25 28 mm | 12.5% | 100% | 0% | 13.8 to 20.2 | 12.9% |

| Prediction | Result |
|---|---|
| Test 23: kept in half or more (55%) | **Wrong**: 14.4%. |
| Test 24: more than test 17 by 10 points or more (55%) | **Wrong**: 14.1% against 13.3%. |
| Test 25: lost sooner than test 17 on five walking commands or more (60%) | **Wrong**: sooner on one of seven. |

**The wedge is not the cause either.** A cube the fingers close on tip first walks out at the same times as one they
open on. (Test 25's falls are the walk tripping on a larger dropped cube: 86% at 0.7 mph.)

### What the path looks like (`carry_look4.py`: the cube in the forearm's own frame, 8 recorded tries a command)

The cube's offset from where it sat, in mm, as [along the fingers towards the tips, across the pinch, across the
fingers' height], test 17:

| | 3 s | 5 s | 7.5 s | 10 s | 12.5 s | 15 s |
|---|---|---|---|---|---|---|
| stand | 0, -1, 0 | 0, -1, 0 | 0, -1, 0 | 0, -1, 0 | 0, -1, 0 | 0, -1, 0 |
| forward 0.36 mph | 0, 0, +2 | +1, -1, +4 | +2, -1, +7 | +3, -1, +11 | +4, -1, +14 | +4, -1, +18 |
| forward 0.7 mph | 0, -1, +2 | +1, -1, +5 | +1, 0, +8 | +2, 0, +12 | +2, 0, +15 | +3, -1, +20 |
| turn left | +2, -1, +1 | +5, -1, +3 | +9, -1, +4 | +13, -1, +6 | +17, -1, +8 | +21, -1, +9 |
| turn right | +3, 0, +2 | +6, -1, +4 | +10, 0, +7 | +15, -1, +10 | +20, -1, +13 | gone |

- It is a steady drift, the same in all 8 tries of a command to the millimetre: about 1.4 mm/s across the fingers'
  height when walking straight (the same at 0.36 and 0.7 mph), about 1.6 mm/s along the fingers when turning (the
  same way for a left and a right turn), none standing. The cube does not turn until it leaves.
- The 20 mm cube (test 23) and the rated squeeze (test 20) give the same table to within 1 mm.
- So the drift does not depend on the squeeze, the cube's width, the friction stiffness or which way the hand
  points, and it does depend on the legs stepping and on the command. Less friction slowed it (test 19).

Three readings tested and wrong: the solver's friction stiffness, the cube's weight, the fingers' wedge. **I do not
know what moves the cube.** What is left untested is in the simulator's contact itself: the time step (5 ms), and
how soft the contact is (with the rated squeeze the cube sits 4 mm into the fixed finger's box, so these contacts
give a great deal).

## Eighth round: the time step and the contact's stiffness (predictions, 10:42 UTC)

`check_carry.py --dt`, `--solref`. One change each from test 17:

26. The time step 2.5 ms in place of 5 (the control step stays 20 ms).
27. The cube's contacts with a time constant of 0.01 s (the stiffest this time step allows).
28. The cube's contacts with a time constant of 0.04 s (softer).

| Prediction | How sure |
|---|---|
| Test 26: kept in half or more. | 30% |
| Test 27: kept in half or more. | 30% |
| Test 28: kept in fewer tries than test 17, or lost sooner on five walking commands or more. | 50% |
| One of the three changes the drift's rate by a third or more. | 60% |

## Where the carry stands (8 December, 10:42 UTC)

- **Works, with contacts that resist a twist:** the kept walk carries a 20 g cube for 10 s on every command, stops and
  puts it down: 1,024 of 1,024, on the soft tip's friction and on bare PETG's. No training. Clips of two recorded
  tries: `carry_walk_turn_stop_drop.mp4`, `carry_forward_stop_drop.mp4` (orb, `.amp/in/artifacts/carry/`).
- **Does not yet work:** a carry longer than about 12 s of walking. The cube drifts out of the claw at 1.4 to
  1.6 mm/s, cause unknown.
- **Not done:** the grab handed to the carry (the grab's end pose to the carry pose, the walk taking the legs).

## Eighth round: results (8 December, 10:55 UTC)

Code `8dead94`, 10:43 to 10:48 UTC. On the GPU: `/workspace/dev/carry/` `c4_30s_dt0025`, `c4_30s_solref001`,
`c4_30s_solref004`.

| 30 s, the carry pose, condim 4 | kept, all | walking commands | seconds to the loss (from the try's start) | drift walking forward at 0.36 mph | drift turning left |
|---|---|---|---|---|---|
| 17 (time step 5 ms, the contact's default time constant, 0.02 s) | 13.3% | 0 to 6% | 13.1 to 19.0 | 1.4 mm/s | 1.6 mm/s |
| 26 time step 2.5 ms | 12.8% | 0 to 2% | 11.5 to 16.3 | 1.6 mm/s | 1.8 mm/s |
| 27 time constant 0.01 s (stiffer) | 15.7% | 0 to 23% | 19.2 to 28.1 | 0.9 mm/s | 1.0 mm/s |
| 28 time constant 0.04 s (softer) | 12.5% | 0% | 8.4 to 11.8 | 2.2 mm/s | 2.5 mm/s |

(The drifts are from `carry_look4.py`, 8 recorded tries a command: the cube's offset at the last time all 8 still
have it, over the seconds walked.)

| Prediction | Result |
|---|---|
| Test 26: kept in half or more (30%) | **Wrong**: 12.8%; a little sooner. |
| Test 27: kept in half or more (30%) | **Wrong**: 15.7%. But lost 6 to 9 s later on every walking command. |
| Test 28: fewer kept, or sooner on five walking commands or more (50%) | **Right**: sooner on all seven. |
| One of the three changes the drift by a third or more (60%) | **Right**: the stiffer contact slows it by 40%, the softer speeds it by 55%. |

**The first thing that changes the drift is how soft the cube's contact is.** Half the time constant, 0.6 of the
drift; double, 1.55 times. A smaller time step alone does not slow it. So the drift comes with the give of the
simulator's contact: the pinched cube sits a little way into the fingers, and each step of the walk moves it on. How
it does so I still do not know. A hard cube on a hard finger gives far less than these contacts do, which makes it
likely that much of this drift is the simulator's and not the claw's, but that is not shown: the stiffest contact
here still drifts.

## Corrections (8 December, 10:55 UTC)

Found when the footage page was checked against this note:

- Round five's "at about 3 mm/s while the robot walks" is the net slide over the time followed, which includes the
  cube leaving. The path table's 1.4 mm/s (walking straight) and 1.6 mm/s (turning) are the drift.
- Round five's "every walking robot loses the cube between 12 and 18 s of walking": 6.2% of the sideways robots kept
  it for the 30 s, and the mean times, 13.1 to 19.0 s, are from the try's start, so 11.6 to 17.5 s of walking.
- Test 20 is called "the rated torque" in the sixth round's predictions. Its claw's torque was 0.24 N m, mean, two
  thirds of the rated 0.36. Test 7 (0.325 N m) is the one near the rated torque.
- "What this settles" in round four says the carry "needs no training" without its limit: that is 10 s (round five).

## Ninth round: a stiffer contact than 5 ms steps allow (predictions, 10:55 UTC)

The solver does not take a contact time constant under twice the time step. With 2.5 ms steps it can be 0.005 s.

29. Time step 2.5 ms and time constant 0.005 s.
30. Time step 2.5 ms and time constant 0.01 s (tells 29's two changes apart: one change from test 27).

| Prediction | How sure |
|---|---|
| Test 30: the drift walking forward is within a fifth of test 27's 0.9 mm/s. | 60% |
| Test 29: the drift walking forward is under 0.6 mm/s. | 55% |
| Test 29: kept in half the tries or more. | 35% |

Training at 2.5 ms steps costs twice the simulator time. If 29 keeps the cube, whether the grab is worth training at
that cost is a question for the next session's plan, not for the hours left.

## Ninth round: results (8 December, 11:03 UTC)

Code `10ca431`, 10:56 to 11:00 UTC. On the GPU: `/workspace/dev/carry/` `c4_30s_dt0025_solref0005`,
`c4_30s_dt0025_solref001`.

| 30 s, the carry pose, condim 4 | kept, all | seconds to the loss (from the try's start) | drift walking forward at 0.36 mph | drift turning left |
|---|---|---|---|---|
| 27 (5 ms steps, time constant 0.01 s) | 15.7% | 19.2 to 28.1 | 0.9 mm/s | 1.0 mm/s |
| 29 2.5 ms steps, 0.005 s | 18.6% | 19.3 to 27.8 | 0.9 mm/s | 1.0 mm/s |
| 30 2.5 ms steps, 0.01 s | 15.7% | 15.7 to 22.4 | 1.2 mm/s | 1.3 mm/s |

| Prediction | Result |
|---|---|
| Test 30: the drift walking forward within a fifth of test 27's 0.9 mm/s (60%) | **Wrong**: 1.2 mm/s, a third more. |
| Test 29: the drift walking forward under 0.6 mm/s (55%) | **Wrong**: 0.9 mm/s. |
| Test 29: kept in half or more (35%) | **Wrong**: 18.6% (the standing robots, and 48% of the sideways ones). |

The stiffest contact this simulator can be given at twice the cost drifts as the stiffest at the usual cost. Stiffer
slows the drift each time (0.02 s to 0.01 s: 0.6 of it; 0.01 s to 0.005 s: 0.8 of it) and a smaller step alone speeds
it a little (1.4 to 1.6, 0.9 to 1.2 mm/s). It is not going to zero this way.

**I stop looking for the drift's cause here.** Nine rounds, 30 tests. What is known: a pinched cube moves about 1 to
1.5 mm at each second of walking, across the fingers' height when the robot walks straight and along the fingers
when it turns, the same in every try; not when it stands; not changed by the squeeze, the cube's width, the hand's
angle or the friction stiffness; slowed by a stiffer contact and, once, by less friction. What is not known: what
moves it, and whether a real claw does the same. On the real robot this is a five-minute test with a cube and a
ruler, and it belongs on the list for the first day of the built robot. Until then a carry is good for about 10 s
of walking on the task's contacts, or about 20 s with the cube's contact at a time constant of 0.01 s, and a policy
that holds the arm (which nothing here has) could regrip.
