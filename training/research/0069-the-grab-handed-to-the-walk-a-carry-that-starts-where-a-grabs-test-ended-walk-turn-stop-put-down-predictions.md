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
