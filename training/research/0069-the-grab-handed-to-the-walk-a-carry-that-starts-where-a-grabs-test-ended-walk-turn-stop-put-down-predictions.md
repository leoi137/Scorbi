# 0069 · The grab handed to the walk: a carry that starts where a grab's test ended; walk, turn, stop, put down; predictions

8 December 2026, 11:03 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 49.1 of 58.

## Why

The owner's order: hold standing, then walk and turn while carrying, then drop. 0067 showed the walk carries a cube
that a script put in the claw. Nothing yet has picked an item up with a trained grab and then walked with it. This
is that test. The grabs that hold standing (0066, 0068) are still training; the tool is written and tried now on
the kept grabs, which end lying down, so that it is ready when they finish.

## What is new in the code

- `check_grab.py --save_state FILE`: at the test's last step, every robot's and item's pose and speed, and which
  robots hold their item.
- `Scorbi-Carry-Items`, `Scorbi-Carry-Round`: the carry task with the grab's eight boxes or eight round items, on
  contacts that resist a twist.
- `check_carry.py --from_state FILE`: every robot and item start in that state. Only robots that held then are
  counted. The walk's network (the kept walk, 12 leg joints) has the legs from the first step. The arm goes by script
  from where the grab left it to the website's carry pose (shoulder 1.6, elbow -1.8) in 1 s, and the claw's target is
  0.11 rad past where the claw was. Then as the cube's tests: 1.5 s told to stand, 10 s of one of eight commands, stop
  1 s, claw open 2 s. Every item gets every command. The body touching the floor is no fall in this test.

Three things this is not: the grab's network and the walk's are two networks switched by the test, not one; the arm's
move is a script; and the item's friction is 0.8 for every box (the grab draws 0.8 to 1.5).

## Two tests now (code: this note's commit, from `/workspace/Scorbi`)

- **A.** The kept box grab (`grab_rate_low_grip_a` at 1,500) run for 10 s in `Scorbi-Grab-Stand-Twist` and saved; then
  the carry from it. In 0068 this grab held to the end in 99.8% of tries, lying at 41.5 mm.
- **B.** The kept round-item grab (`grab_round_a` at 1,500) likewise in `Scorbi-Grab-Round-Stand-Twist`.

The walk was never trained from a lie: every try of its training starts standing. So the first question is whether
it gets the body up at all with the legs where the grab left them (0.74 rad from the stance, mean).

| Prediction | How sure |
|---|---|
| A: the tool runs, and the walk's first reading is the saved state. | 60% |
| A: the item is kept through the 1.5 s hand-over in 80% of counted tries or more. | 50% |
| A: the body is 55 mm up or more when the command starts in half the counted tries or more. | 45% |
| A: kept to the end of the 10 s carry in half or more, all commands. | 30% |
| A: of the tries that kept it to the stop, put down in 90% or more. | 60% |
| A: on the commands where the body got up, the walk does 0.85 of what it is told or more. | 50% |
| B: kept to the end of the carry in fewer tries than A. | 65% |

What each leads to:

- **The walk gets up and carries:** grab, carry and drop work end to end with the kept networks; a clip for the owner;
  the standing grabs then only make the hold look right.
- **The walk does not get up from the grab's lie:** the hand-over needs a grab that ends standing (the four runs
  training now), or the get-up's legs in between. The test is run again on each standing grab as it finishes.
- **It gets up and the item is lost in the hand-over:** the arm's move or the squeeze; the recorded tries say which.

## Results (8 December, 11:08 UTC)

Code `258fb1d`, from `/workspace/Scorbi`, 11:04 to 11:08 UTC beside two training runs. On the GPU:
`/workspace/dev/hand/` `kept_boxes.*`, `kept_round.*` (the grab's result, the saved state, the carry's result and 64
recorded tries of the carry each).

| | A boxes | B round items |
|---|---|---|
| Held at the end of the grab's 10 s (the tries counted) | 1,024 of 1,024 | 977 of 1,024 |
| The body then | 39.2 mm over the floor | 38.5 mm |
| The walk's first reading is the saved state | yes | yes |
| Kept through the 1.5 s hand-over | 92.6% | 89.0% |
| The body when the command starts | 62.7 mm; 55 mm or more in every try | 62.7 mm; every try |
| Leg joints from the stance then | 0.27 rad | 0.27 rad |
| Kept to the end of the 10 s carry | **48.3%** | **30.4%** |
| Kept to the stop | 47.6% | 27.9% |
| Put down | 47.6% | 19.8% |
| Fell (tipped past 60 degrees) | 0 | 0.1% |
| Carry time with the body under 50 mm | 0 | 0 |
| Seconds to the loss, mean | 6.2 | 5.5 |

Kept to the end of the carry, by command (about 128 tries each):

| | stand | forward 0.36 mph | forward 0.7 mph | backward | sideways | turn left | turn right | forward and turn |
|---|---|---|---|---|---|---|---|---|
| A boxes | 95.3% | 60.9% | 61.7% | 45.3% | 43.0% | 29.7% | 15.6% | 35.2% |
| B round items | 82.6% | 50.8% | 47.5% | 25.6% | 19.4% | 2.5% | 2.5% | 13.6% |
| A: speed as a share of what was told | | 0.96 | 0.89 | 1.04 | 0.96 | 1.03 | 1.03 | 0.97 |

By item, kept: the 16 mm die 20.3%, the 20 mm box 39.1%, the three 25 mm cubes 60.9% (20 g), 53.9% (5 g), 53.1%
(50 g), the 30 mm box 53.1%, the tall box 71.9%, the flat box 34.4%. Round: ping-pong ball 26.4%, bouncy ball 40.3%,
marble 24.4%, AA battery 28.1%, AAA 14.6%, glue stick 50.4%, lip balm 37.8%, crayon 20.5%.

| Prediction | Result |
|---|---|
| A: the tool runs, and the walk's first reading is the saved state (60%) | **Right**. |
| A: kept through the hand-over in 80% or more (50%) | **Right**: 92.6%. |
| A: the body 55 mm up or more when the command starts in half or more (45%) | **Right**: every try. |
| A: kept to the end of the carry in half or more (30%) | **Wrong**, by two points: 48.3%. |
| A: of those that kept it to the stop, put down in 90% or more (60%) | **Right**: all of them. |
| A: where the body got up, the walk does 0.85 or more (50%) | **Right**: 0.89 to 1.04. |
| B: kept in fewer tries than A (65%) | **Right**: 30.4%. |

### What this says

- **The whole of the owner's order runs end to end with the kept networks and no new training:** the grab picks the
  item up, the walk takes the legs and stands the body up from the grab's lie in 1.5 s in every one of 2,001 tries,
  walks and turns at its told speed with the item up in the carry pose, stops, and the claw opens. Nobody falls.
- **The item survives all of it in about half the tries with boxes and a third with round items.** The losses are
  three: 7% and 11% in the hand-over (the arm's swing up with the body rising under it); then on the walk, mean at 6 s,
  most on the turns; and round items less than boxes throughout.
- The walk was never trained from a lie and stands up from it every time. That was the question I was least sure of.
- "Put down" for round items undercounts: a ball rolls after the claw opens, and the test asks for the item at rest
  (the ping-pong ball: kept 26.4%, put down 1.8%).
- Not known yet: why the walk loses these sooner than it lost the script's cube (0067's test 16, friction 0.8: all
  kept for 10 s). The grab holds its item about 10 mm from the grip point (0068), nearer the edge the drift carries it
  to, and the squeeze here is each claw's angle less 0.11 rad, not a known torque. Not tested.

### Next

1. The same test on each standing grab as it finishes (`grab_stand_twist_a` first, about 12:00 UTC).
2. The boxes again with the grab's tries recorded for the same robots, for one clip of grab, stand up, walk, stop,
   drop (running).
3. One change at a time against A: a slower arm (2 s), a firmer squeeze (0.2 rad past), a longer settle.

## Second round: the boxes again, recorded; and three changes (8 December, 11:12 UTC)

**A again** (code `24a7f46`, 11:09 to 11:11 UTC, `/workspace/dev/hand/boxes_rec.*`): a new run of the grab and a carry
from it, with 64 tries of each recorded for the same robots (`check_grab.py --record_for_carry`). Kept through the
hand-over 92.9%, to the end of the carry 49.3%, put down 48.1%, none fell. A's 92.6%, 48.3% and 47.6% hold.

**Three changes, one each, from A's own saved state** (`kept_boxes.state.npz`; predictions before the runs):

- A1. The arm takes 2 s to the carry pose in place of 1 (`--arm_seconds 2`; it is still moving for the first half
  second of the command).
- A2. The claw's target 0.25 rad past where it was, in place of 0.11 (`--squeeze 0.25`).
- A3. The items' contacts with a time constant of 0.01 s (`--solref 0.01`), which slowed the drift to 0.6 in 0067.

| Prediction | How sure |
|---|---|
| A1: kept through the hand-over in 95% or more (A: 92.6%). | 50% |
| A1: kept to the end of the carry in more tries than A by 4 points or more. | 40% |
| A2: kept to the end of the carry in more tries than A by 4 points or more. | 35% |
| A3: kept to the end of the carry in 60% or more. | 55% |
| A3: seconds to the loss, mean, 1.5 s later than A's 6.2 or more. | 55% |

## Second round: results (8 December, 11:16 UTC)

Code `52e9283`, 11:12 to 11:16 UTC. On the GPU: `/workspace/dev/hand/` `a1_arm2s`, `a2_squeeze025`, `a3_solref001`
(result and 64 recorded tries each).

| Boxes, from A's saved state | kept through the hand-over | kept to the end of the carry | put down | fell | seconds to the loss | claw's torque |
|---|---|---|---|---|---|---|
| A | 92.6% | 48.3% | 47.6% | 0 | 6.2 | 0.19 N m |
| A1 the arm in 2 s | 93.1% | 51.4% | 49.8% | 0 | 6.3 | 0.19 |
| A2 the squeeze 0.25 rad | 73.9% | 33.0% | 32.0% | 0 | 3.9 | 0.25 |
| A3 the items' contacts at 0.01 s | 94.0% | **71.5%** | 70.2% | 0 | 6.0 | 0.34 |

A3 by command: stand 97%, forward 78% and 80%, backward 66%, sideways 69%, turns 63% and 55%, forward and turn 63%.
By item: the die 32%, the 20 mm box 70%, the 25 mm cubes 84%, 82%, 77%, the 30 mm box 80%, the tall box 88%, the
flat box 60%.

| Prediction | Result |
|---|---|
| A1: kept through the hand-over in 95% or more (50%) | **Wrong**: 93.1%. |
| A1: more kept than A by 4 points or more (40%) | **Wrong**: 3.1 points, inside the 1 point between A and its repeat only just. Not shown. |
| A2: more kept than A by 4 points or more (35%) | **Wrong**: 15 points fewer. A harder squeeze loses the item, a fifth of them in the hand-over. |
| A3: kept in 60% or more (55%) | **Right**: 71.5%. |
| A3: lost 1.5 s later, mean, or more (55%) | **Wrong**: fewer are lost, at the same mean time. |

### Where the grab holds the item (`carry_look4.py` on A's 64 recorded tries)

One second into the carry test the item's middle is at [126, -5, -13] mm in the forearm's frame. The grip point is at
[111, 0, -1], and the fingers' boxes end at 121 and 122 mm. **The kept grab pinches its item at the fingertips, with
the item's middle past their ends,** 15 mm out from where the claw is built to hold it and 11 mm low. The walk's drift
(0067) is outward along the fingers on a turn, about 1.6 mm/s. A cube seated at the grip point has 40 mm to go; this
one has a few. That is why the turns lose most (16% and 30% kept, against 61% walking straight), and why the script's
cube, put at the grip point, was kept by every robot for 10 s (0067, test 16) and this one is not.

### What follows

- **A grab that seats the item at the grip point** would be carried as the script's cube was. Nothing in the grab's
  reward asks for it: the hold is paid within 40 mm. This is the change with the most to give, and it is a reward
  change to the standing grab, to be made when the standing grabs' results are in.
- The stiffer contact is worth 23 points here. It is a simulator setting, defensible (hard plastic on hard plastic
  gives less than the default contact does), and its cost in training time is nothing. Whether the grab still learns
  with it is not known.
- Do not squeeze harder at the hand-over. Take the arm up in 1 s or 2, it matters little.

## Corrections (8 December, 11:20 UTC)

- **"The kept grab pinches its item at the fingertips, with the item's middle past their ends", and the [126, -5, -13]
  it rests on, are wrong.** `carry_look4.py`'s first line is a mean over all 64 recorded tries, and by then three had
  dropped their item, which lay far off and pulled the mean out. Over the tries that have the item
  (`carry_look5.py`): at the end of the grab's 10 s the item's middle is at [115.5, -1.3, -4.0] mm in the forearm's
  frame, with a spread (sd) of [5.4, 1.3, 8.3]. That is 4.5 mm out from the grip point along the fingers and 3 mm low,
  mean, and 10 mm from it in all. By item: the die at 123 mm along the fingers, the 30 mm box and the flat box at
  121 to 122, the 20 mm box at 118, the three 25 mm cubes at 112 to 114, the tall box at 111.
- "That is why the turns lose most" and "why the script's cube was kept by every robot and this one is not" claimed
  more than was shown. What is shown is below.

## Third round: kept, by how far the item was from the grip point at the hand-over (8 December, 11:20 UTC)

`check_carry.py` now also gives its result by the item's distance from the grip point at the first step. A again from
its saved state (code: this note's next commit; `/workspace/dev/hand/a_bygap.carry.json`; kept 49.2%, the third run of
A: 48.3%, 49.3%, 49.2%). No prediction was written for this: it is a reading of a test already run, taken to decide
whether a reward for the seat is worth a run.

| The item's middle from the grip point at the hand-over | tries | kept through the hand-over | kept to the end of the carry | seconds to the loss |
|---|---|---|---|---|
| under 6 mm | 186 | 100% | 68.8% | 9.3 |
| 6 to 9 mm | 185 | 100% | 56.8% | 8.4 |
| 9 to 12 mm | 234 | 99.6% | 44.9% | 7.3 |
| 12 to 16 mm | 279 | 93.5% | 44.4% | 5.3 |
| 16 mm or more | 140 | 59.3% | 30.0% | 2.0 |

- An item held near the grip point is carried more often and longer, step by step down the table. Nearly every loss
  in the hand-over is an item held 12 mm or more off.
- The seat is not all of it: the best-seated fifth is kept in 69%, and the script's cube, at the grip point exactly
  and square to the fingers, in 100% (0067, test 16). The groups also differ in which items are in them (the die and
  the two 30 mm boxes sit furthest out), so this is the seat and the item together.

The same with the items' contacts at 0.01 s (A3 again, `a3_bygap.carry.json`; kept 71.4%, A3's first run 71.5%):

| From the grip point at the hand-over | tries | kept through the hand-over | kept to the end of the carry |
|---|---|---|---|
| under 6 mm | 187 | 100% | **96.3%** |
| 6 to 9 mm | 186 | 100% | 89.2% |
| 9 to 12 mm | 238 | 99.6% | 73.1% |
| 12 to 16 mm | 276 | 95.7% | 59.4% |
| 16 mm or more | 137 | 65.0% | 34.3% |

**With the item seated within 6 mm and the stiffer contact, the grab handed to the walk keeps its item through the
hand-over and 10 s of walking and turning in 96% of tries.** Both halves are needed: the seat alone gives 69%, the
contact alone 71%. So the next run trains the grab to seat its item (0070).
