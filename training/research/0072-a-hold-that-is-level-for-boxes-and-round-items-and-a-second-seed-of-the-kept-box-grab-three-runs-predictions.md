# 0072 · A hold that is level, for boxes and round items, and a second seed of the kept box grab: three runs; predictions

8 December 2026, 15:20 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 53.4 of 58.

## Why

The kept grabs hold "standing" by the test's line, the body's origin 62 mm or more over the floor. They do not stand
level. On 1,024 tries of `grab_seat_a` (the new measure below): the body is 79 mm up and tilted 19.7 degrees from level
while it holds, and no try has it standing within 10 degrees of level for 2 s. The owner asked for a hold that stands;
a body leaning 20 degrees on its legs is not what he meant, and a walk has to level it before it can go (it loses
more items in that hand-over than when it starts from a lie, 0070).

And the get-up taught that one seed is one seed (0065): `grab_seat_a` is the kept grab on one seed.

## What is new in the code

- `grab.held_level`: while the item is held, 6 a second times the body's height (0 on the belly, 1 standing) times a
  straight line on the tilt (1 level, 0 at 30 degrees; 0.33 at the 19.7 degrees it holds at now). Times the height so
  that lying level on the belly earns nothing: the cheapest way to be level is to lie down, and I have missed the
  cheapest way twice (0060, 0066).
- `Scorbi-Grab-Stand-Twist-Seat-Level`, `Scorbi-Grab-Round-Stand-Twist-Seat-Level`.
- `check_grab.py`: `held_standing_level_2s` (held, the body 62 mm up or more and within 10 degrees of level, for 2 s),
  and while held `body_tilt_deg` and the share of held time standing level.

Both tasks ran 3 updates with 512 robots (EXIT 0).

## Three runs, side by side, from `/workspace/Scorbi_level` (this note's commit)

- **G. `grab_level_a`:** `Scorbi-Grab-Stand-Twist-Seat-Level`, 1,500 updates from `grab_rate_low_grip_a` at 1,500, noise
  0.2, seed 1. `grab_seat_a` with the one reward added.
- **H. `grab_round_level_a`:** `Scorbi-Grab-Round-Stand-Twist-Seat-Level`, 1,500 updates from `grab_round_a` at 1,500,
  noise 0.2, seed 1. `grab_round_seat_a` with the one reward added.
- **I. `grab_seat_b`:** `Scorbi-Grab-Stand-Twist-Seat`, the same as `grab_seat_a` with seed 2.

Each is tested and handed to the walk (`q_hand3.sh`, as 0070). About 4 s an update with three on the GPU: they end at
about 17:10 UTC.

| Prediction | How sure |
|---|---|
| G: held for 2 s in 90% of tries or more (`grab_seat_a`: 99.7 to 99.9%). | 65% |
| G: held standing for 2 s in 90% or more. | 60% |
| G: the body's tilt while held is under 10 degrees, mean (19.7). | 50% |
| G: held standing and level for 2 s in half the tries or more (none now). | 40% |
| G, handed to the walk on the stiffer contact: kept through the hand-over in more tries than `grab_seat_a`'s 95.7%. | 45% |
| G, the same: kept to the end of the carry within 8 points of `grab_seat_a`'s 77.5% either way. | 60% |
| H: held standing and level for 2 s in half the tries or more. | 35% |
| I: held standing for 2 s in 90% or more. | 70% |
| I, handed to the walk on the stiffer contact: kept to the end of the carry within 6 points of 77.5% either way. | 55% |

What each leads to:

- **G level and carried as well:** the kept grab for boxes; H the same for round items if it too is level.
- **G level and held less often or carried worse:** the lean is doing something for the hold (the arm reaches the
  floor beside a leaning body); the kept grab stays, and the lean goes on the list for the claw's reach.
- **G not level:** a straight line of 6 a second does not outweigh what the lean earns; a larger weight next session.
- **I unlike `grab_seat_a`:** the kept grab is a lucky seed, and the session report says so.

## Hours

53.4 of 58. A round after this one can start at about 17:15 UTC and must end by 19:30.

## Results (8 December, 17:25 UTC)

EXIT 0 for the three trainings (17:08 to 17:12 UTC) and for every test and hand-over (`done_q3.txt`, 17:12 to 17:16).
1,024 tries of 10 s each. Checkpoints at 1,500, sha256 starts: G `956220b0c5f1d236`, H `2a0f67bad89fd4a1`,
I `134e13c4384ae9f5`.

| Each in its own task | picked up | held 2 s | held still 2 s | held standing 2 s | **held standing and level 2 s** | dropped | fell | body while holding | **tilt while holding** | a leg over the rated torque |
|---|---|---|---|---|---|---|---|---|---|---|
| `grab_seat_a` (0072, above) | 99.9% | 99.9% | | 99.9% | 0% | | | 79 mm | 19.7 deg | 8% of steps |
| G `grab_level_a` | 99.9% | 99.7% | 98.8% | 99.7% | **99.7%** | 2.3% | 0.1% | 79.8 mm | **0.8 deg** | 7.9% |
| I `grab_seat_b` (seed 2 of `grab_seat_a`) | 100% | 100% | 99.8% | 100% | 0% | 2.3% | 0 | 82.1 mm | 19.1 deg | 1.9% |
| `grab_round_seat_a` (0071) | | 98.8% | | 98.8% | | | 1.1% | | 17.4 deg | |
| H `grab_round_level_a` | 99.5% | 99.1% | 91.8% | 99.1% | **99.1%** | 9.1% | 0.6% | 77.0 mm | **0.9 deg** | 9.3% |

G holds every one of the eight boxes in 98.4% of tries or more; H the ping-pong ball in 96.9% and the other seven round
items in 98.4% or more.

Handed to the kept walk (0070's test; 10 s of one of eight commands, stop, open the claw):

| | holding at the hand-over | kept through the hand-over | **kept to the end of the carry** | put down | stiffer contact: through the hand-over | **stiffer contact: kept to the end** | stiffer contact: put down | fell |
|---|---|---|---|---|---|---|---|---|
| `grab_seat_a` (0070) | | | 53.3% | 51.6% | 95.7% | 77.5% | 75.3% | 0 |
| G `grab_level_a` | 1,020 of 1,024 | 95.5% | **58.9%** | 57.1% | 96.1% | **78.2%** | 76.5% | 0 |
| I `grab_seat_b` | 1,023 | 92.1% | 39.6% | 38.3% | 95.3% | 65.1% | 63.3% | 0 |
| `grab_round_seat_a` (0071) | | | 36.8% | 22.6% | 94.2% | 62.2% | 45.0% | 0 |
| H `grab_round_level_a` | 1,004 | 93.3% | 34.7% | 24.2% | 95.6% | 60.4% | 40.1% | 0 |

G, stiffer contact, by command: stand 94%, forward 80% and 87%, backward 75%, sideways 79%, turns 73% and 67%, forward
and turn 71%. By box: the 16 mm cube 43%, the flat 30 x 30 x 18 mm box 69%, the other six 83 to 88%. By how far the
item sat from the grip point at the hand-over: within 6 mm 98%, 6 to 9 mm 87%, 9 to 12 mm 73%, 12 to 16 mm 66%, further
48%.

H, stiffer contact, by command: stand 87%, forward 76% and 77%, backward 63%, sideways 60%, turns 29% and 35%, forward
and turn 56%. On the default contact H keeps no item through the left turn (0 of about 127) and 1.6% through the right.

| Prediction | Result |
|---|---|
| G: held for 2 s in 90% or more (65%) | **Right**: 99.7%. |
| G: held standing for 2 s in 90% or more (60%) | **Right**: 99.7%. |
| G: the tilt while held under 10 degrees, mean (50%) | **Right**: 0.8 degrees. |
| G: held standing and level for 2 s in half the tries or more (40%) | **Right**: 99.7%. I gave this 40%. |
| G, stiffer contact: kept through the hand-over in more tries than 95.7% (45%) | **Right** by 0.4 points (96.1%), which is less than the 1 point between runs of one hand-over test (0069): no difference shown. |
| G, the same: kept to the end within 8 points of 77.5% (60%) | **Right**: 78.2%. |
| H: held standing and level for 2 s in half or more (35%) | **Right**: 99.1%. I gave this 35%. |
| I: held standing for 2 s in 90% or more (70%) | **Right**: 100%. |
| I, stiffer contact: kept to the end within 6 points of 77.5% (55%) | **Wrong**: 65.1%, 12.4 points under. |

By this note's rules:

- **G is level and is carried as well: `grab_level_a` at 1,500 is the kept grab for boxes.** The reward of 6 a second
  took the lean from 19.7 degrees to 0.8 and cost nothing of the hold. I had four of the five level predictions at
  50% or under and all were right: I thought the lean was doing something for the hold, and it was not.
- **H is level: `grab_round_level_a` at 1,500 is the kept grab for round items.** It is carried in 2 points fewer
  tries than `grab_round_seat_a` on both contacts, which the next point makes no difference at all.
- **I holds like `grab_seat_a` and is carried in 12 to 14 points fewer tries.** The hold of a grab repeats on a
  second seed; how often the walk then carries its item does not. So every carry number of this session that
  compares two grabs is one seed against one seed, and gaps under about 13 points do not rank them: among them
  0070's "seated is carried more often" (53% against 37 to 48%) and 0071's 6 to 7 points for the round seat. What
  does repeat on both seeds and every grab: the stiffer item contact adds 19 to 26 points, the turns lose most, and
  an item within 6 mm of the grip point is carried most often.
- A leg is over the servo's rated torque on 8 to 9% of the level grabs' steps and on 2% of `grab_seat_b`'s; one test
  each, cause not looked at.

0073 runs the second seed of G and of H.
