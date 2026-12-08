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
