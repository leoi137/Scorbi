# 0056 · A limit on target speed halves the lunge and costs 8 points of still holds; a price on letting go loses the small box; the legs' noise next

8 December 2026, 01:25 UTC. Instance 64350780. GPU hours since 6 December 10:00 UTC: 39.4 of 52. Results of
`grab_soft_a` (0054), of `grab_items_a`'s earlier checkpoints, `grab_rate_a` and `grab_keep_a` (0055). All EXIT 0, no
reward that was not a number. `check_grab.py`, 1,024 robots (128 a box), 10 s, tries from the floor, wrong sight.

## Results

| | The control: `grab_items_a` (0055) | `grab_rate_a` | `grab_keep_a` | `grab_soft_a` |
|---|---|---|---|---|
| Task | `Scorbi-Grab-Items` | `Scorbi-Grab-Rate`: no target faster than 3 rad/s | `Scorbi-Grab-Keep`: 5 for each letting go | `Scorbi-Grab-Soft` |
| Picked up | every try | 99.8% | 97.3% | **none** |
| **Held still for 2 s, the eight boxes** | 83.5% and 85.4% (two tests) | **76.7%** | **73.7%** | 0 |
| The same, every box at friction 0.8 | 79.2% | 72.4% | 66.9% | 0 |
| The 16 mm box: picked up, held still | every try, 58 to 59% | every try, 51% | **80%, 19%** | |
| First hold, mean | 0.43 s | **0.86 s** | 0.88 s (a tenth later than 2.1 s) | |
| The body's turning up to the first hold, mean | 2.5 rad/s | **1.6** | 2.1 | |
| The same, each robot's fastest, mean | 4.1 rad/s | 3.8 | 4.0 | |
| The body's speed up to the first hold, mean | 0.21 m/s | 0.19 | 0.20 | |
| Fastest joint speed: legs, arm, claw (the servo gives 9.6) | 11.8, 12.0, 10.0 rad/s | **5.2, 3.4, 3.2** | 11.2, 11.3, 9.2 | 9.0, 6.4, 4.4 |
| Steps with a joint over the servo's speed: legs, arm, claw | 0.17%, 0.59%, 0.46% | **none** | 0.14%, 0.29%, 0.03% | none |
| Leg motors over the rated torque, share of steps | 19.4% | **3.8%** | 6.0% | 1.6% |
| Robots with a leg at its torque limit at some moment | every one | 90.5% | 88% | none |
| Robots with the arm at its torque limit at some moment | 68% | **1.9%** | 43% | none |
| Holds started, a robot in 10 s | 3.7 | 2.9 | **2.5** | |
| Dropped to the floor after a hold, at least once | 52% | 52% | 44% | |
| Share of the 10 s in the claw | 84% | 75% | 72% | 0 |
| Claw's torque while held (rated 0.36) | 0.21 N m | 0.19 | 0.20 | |
| Fell | 0 | 0.2% | 0 | 0 |
| Leg joints' action noise at the end, mean of 12 | 0.82 | 0.92 | 0.92 | |
| Checkpoint 1,500, sha256 starts | | `4affc175a1c41cc5` | `a54c1e4576b91a3c` | `d0e860c5265267c1` |

In Drive, 0 mismatched: `grab_soft_a` and `grab_rate_a` (78 files each). `grab_keep_a` is copying.

In the 64 recorded tries of `grab_rate_a` (`grab_look6.py`, against `grab_items_a`): the item is first 30 mm up at
0.68 s (0.32); up to then the body turns at 1.5 rad/s in the median and 3.1 at the 95th (2.4 and 3.9), the leg
joints' speed at the 95th is 3.5 rad/s (7.6) and the fastest 7.4 (13.1).

- **The limit does what a limit can.** The pick-up takes twice as long, no joint is over the servo's speed on any
  step, the arm is off its torque limit, and the legs are over the rated torque on a fifth of the steps they were.
  It costs 7 to 9 points of still holds, on every box alike. The body's fastest turning hardly changed (3.8 rad/s
  against 4.1): the lunge is shorter in what it asks of the motors, and still a lunge to the eye in its worst moment.
  The reward in training rose to update 1,000 and was flat after.
- **The price on letting go buys a third fewer holds started and loses the small box.** It picks the 16 mm box up in
  80% of tries and holds it still in 19% (4% with a bare fingertip), and it waits before it takes anything: a tenth
  of the tries have no hold before 2 s. A price on an event the policy cannot yet prevent is paid by not starting.
  I priced the letting go without having looked at why it lets go, which 0050 had said to do first.
- **`grab_soft_a` picks up nothing**, as `grab_slow_a`. Kept in Drive as a failure.
- **`grab_items_a`'s earlier checkpoints are no better over the eight boxes**: 85.0% at 750 updates, 83.3% at 1,500,
  against 85.4% and 83.5% at 3,000. At 750 the 16 mm box is held still in 82% of tries (58% at 3,000) and the 25 mm
  cubes in 88 to 91% (91 to 96%); one test of 128 robots a box, being tested again at both frictions now.

| Prediction | How sure | Result |
|---|---|---|
| 0054, `grab_soft_a`: the legs over the rated torque on under half the control's share of steps. | 60% | Held, emptily: 1.6%, and it picks nothing up. |
| 0054, `grab_soft_a`: under half the robots have a leg at its torque limit. | 45% | Held, emptily: none. |
| 0054, `grab_soft_a`: held still for 2 s within 3 points of `grab_slow_a`. | 55% | Held, emptily: 0 and 0. |
| 0055: `grab_items_a` at 750 holds still in more tries than at 3,000. | 45% | Not held: 85.0%, between the two tests at 3,000. |
| 0055, `grab_rate_a`: picked up in 99% of tries or more. | 65% | Held: 99.8%. |
| 0055, `grab_rate_a`: held still for 2 s in 80% of tries or more. | 50% | Not held: 76.7%. |
| 0055, `grab_rate_a`: the body's turning up to the first hold stays under 1.8 rad/s. | 70% | Held: 1.6. |
| 0055, `grab_rate_a`: the first hold comes at 0.8 s or later. | 65% | Held: 0.86 s. |
| 0055, `grab_rate_a`: under 90% of robots have a leg at its torque limit at some moment. | 35% | Not held: 90.5%. |
| 0055, `grab_keep_a`: picked up in 99% of tries or more. | 75% | Not held: 97.3%. |
| 0055, `grab_keep_a`: under 2.5 holds started a robot in 10 s. | 50% | Held by a hair: 2.497. |
| 0055, `grab_keep_a`: dropped at least once in under 35% of tries. | 40% | Not held: 44%. |
| 0055, `grab_keep_a`: held still for 2 s in 85% of tries or more. | 50% | Not held: 73.7%. |
| 0055, `grab_keep_a`: the claw's torque while held is higher than 0.21 N m. | 60% | Not held: 0.20. |

By 0055's rules: `grab_rate_a` neither "holds in 80% and stays slow" nor "loses the hold"; it is 3 points short and
slow. The limit on the legs only (0055's answer to a lost hold) is not what the numbers ask for: the loss is on
every box, and the arm's limit is where the gain in torque is. The two are not put together (`Scorbi-Grab-Rate-Keep`
is in the code and has run only a 6-update check): `grab_keep_a` does not work.

## Two runs, each `Scorbi-Grab-Rate`, 1,500 updates from `grab_rate_a` at 1,500

The legs' action noise ends at 0.8 to 1.0 in every run on the boxes, whatever it starts at (0.2), and
`grab_items_a`'s reward in training fell from update 750 on while that noise grew. With the low-pass and the limit a
leg's noise changes little of what is paid, so the bonus for noise (0.005) pushes it up, and in training the body
under the held item is shaken by it. `grab_quiet_a` (0051) showed the bonus at a tenth brings the legs' noise to about
0.2 and loses nothing on the cube; it did not fix the trembling arm, which was another matter.

Queue `q_grab14b.sh` from `/workspace/Scorbi_rec`, code commit: this note's. Seed 1, action noise starting at 0.2.

- **`grab_rate_b`**: nothing changed. The control: what 1,500 more updates give.
- **`grab_rate_quiet_a`**: `SCORBI_ENTROPY=0.0005`.

Each tested in its own task with 64 tries recorded, and with every box at friction 0.8.

| Prediction, each in its own task | How sure |
|---|---|
| `grab_rate_b`: held still for 2 s in 80% of tries or more over the eight boxes (76.7% now). | 40% |
| `grab_rate_b`: the first hold still comes at 0.7 s or later (0.86). | 75% |
| `grab_rate_b`: the leg joints' noise at the end is 0.9 or more on average. | 65% |
| `grab_rate_quiet_a`: the leg joints' noise at the end is under 0.5 on average. | 65% |
| `grab_rate_quiet_a`: picked up in 99% of tries or more. | 80% |
| `grab_rate_quiet_a`: held still for 2 s in 80% of tries or more. | 45% |
| `grab_rate_quiet_a`: held still in 3 points more of the tries than `grab_rate_b`, or more. | 40% |
| `grab_rate_quiet_a`: dropped at least once in under 45% of tries (52% now). | 35% |

What each result leads to:

- The quiet run is ahead by 3 points or more: the bonus at a tenth is the setting for every grab run from here, and
  the long run is that one continued.
- The two are alike: the noise in training is not what costs the hold. Then the recorded tries of the letting go,
  looked at before anything else is priced or limited.
- Both pass 80%: the limit only needed more updates; the better one is the kept slow grab.

While these run: the recorded tries of `grab_items_a` and `grab_rate_a` at each letting go (does the claw open first,
or does the item slide out of a shut claw), on the orb.

## Hours

39.4 of 52. The tests of `q_grab14a` (measurements: `grab_keep_a` with the limit, `grab_rate_a` with the limit at
1.5 rad/s, `grab_items_a` at 750 with every box at friction 0.8 and at 1.5) end at about 01:30 UTC, `grab_rate_b` at
about 02:15, `grab_rate_quiet_a` at about 03:00. Behind them, so the GPU does not stand idle: the first get-up
probe, if its task passes its checks before then; its note comes first.
