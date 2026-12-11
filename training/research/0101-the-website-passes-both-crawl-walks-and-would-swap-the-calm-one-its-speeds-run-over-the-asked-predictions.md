# 0101 · The website passes both crawl walks and would swap the calm one; its speeds run over the asked; predictions

11 December 2026, 20:20 UTC. Instance 64350780. GPU hours of session 2026-12-b: 34.3 of 42.

## What the website orb measured, 20:15 UTC

A is W14b (`flat_rest2_site_crawl2_b2` at 1,000), B is W15b (`flat_rest2_site_crawl2_calm_a2` at 1,000). Nothing
shipped; shipping needs the owner's yes. **Its read: B is worth swapping, and it would take B over A.**

- **Full site test: both pass (exit 0), the first new walks to.** Every walk key 32 of 32, no falls; sit, sit then W,
  bow, wave, dance, get-up 32 of 32. The three door-frame tries that W9 failed pass.
- **192 stops, idle stand off, four feet 3 s after:** live walk 5, W9 180, A 184, B 182. Stand on: 175, 179, 179, 177.
  No falls. With either walk the idle stand adds nothing. My stop test's misses for B (a fast left turn, 17 of 32)
  do not show on the site: Shift+A ends on four feet 15 of 16.
- **Speed against asked, live / A / B:** W 97 / 113 / 104%, S 102 / 115 / 111%, turn keys 101 to 103 / 118 to 121 /
  116 to 127%, sidestep 98 to 108 / 130 to 131 / 127 to 128%. With Shift: within 12% of asked for both.
- **Slow commands from standing, open oak:** both walk every direction from 0.03 m/s, at 1.5 to 2.3 times the asked.
  Only B walks forward at 0.018. Turns on the spot of 0.15 to 0.30 rad/s run at 2 to 3 times the asked; **0.10 rad/s
  stands still both ways in both walks**, and 0.15 stands one way (A left, B right). The live walk turns right at
  0.10 and not left.
- **Fluidity at W, live / W9 / A / B:** body bounce 2.65 / 1.69 / 2.37 / 2.19 mm; rocking rate 1.09 / 1.21 / 1.31 /
  1.03 rad/s; pitch 1.67 / 1.47 / 1.12 / 0.87°; leg joint acceleration 77 / 93 / 98 / 89 rad/s²; foot touchdowns a
  second 17.5 / 22 / 22.5 / 18.5. B is the calmest of the four in the body and back at the live walk's cadence; its
  legs still accelerate 15% harder at W and 28% harder at Shift+W. So 0099's read ("the cost on the action's change
  did not calm the action") was true of my flip rate and wrong about the walk: the website's measures see B calmer.
- **Scripted grab, carry, drop:** B passes every line.
- **What it asks for:** B again through the full test with the idle stand off; and the speeds fixed in training,
  the sidestep first.

## The house ground for the four whose test crashed (0099), run one at a time

W13 881 falls, W14 1,151, W13b 680, W14b (A) **1,252**. B: 627. Live walk 846. A falls twice as often as B on the
house ground; B is the one of the two.

## A test that sees the overshoot

`read_crawl.py` now also gives each of the 16 slow commands the middle robot's speed as a multiple of the asked, and
counts a command as near when that is 0.75 to 1.25.

| | walked, of 16 | near the asked, of 16 | multiples of the asked |
|---|---|---|---|
| live walk | 12 | 13 | 0.8 to 1.2 where it walks |
| A | 15 | 0 | 1.4 to 2.5 |
| B | 16 | 0 | 1.5 to 2.6 |

It agrees with the website. The cause is in the reward: `share_of_asked_speed` and `share_of_asked_turn` pay in full
at the asked speed and at any speed above it, and the tracking reward is as wide as 0.075 m/s.

## Runs

New task `Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm-Exact`: B's task with

- the two shares replaced by `near_asked_speed` and `near_asked_turn`, 2 a second each: 1 at the asked, falling in a
  straight line to 0 at standing still and at three times the asked (not twice: B crawls at 2.3 times, and from there
  twice would pay as little as standing);
- the crawl's turns drawn from 0.07 to 0.3 rad/s, not 0.1 to 0.3: the 0.10 the website asks for was the range's edge.

Two changes in one task, since 7.7 GPU hours are left; the first is the one the predictions are about.

- **W19. `flat_rest2_site_crawl2_calm_exact_a`**: from B at its 1,000, 1,000 updates, seed 1. In W18's lane.
- **W20. `flat_rest2_site_crawl2_calm_exact_b`**: the same, seed 2. In the lane of W16, after 5 updates with 512
  robots.

**W16b (0100) is not run**: it would train A's line on, and A is no longer a walk to offer. Its lane goes to W20.
W17b (B's line with steps that last) stays.

| Prediction | How sure |
|---|---|
| W19 near the asked on 10 of the 16 slow commands or more (B: 0). | 50% |
| W19 walks 14 of the 16 or more (B: 16). | 55% |
| W19 keeps the flat test whole and the stop at 350 of 384 or more. | 55% |
| W19's sidestep at 0.08 m/s in the website cone is within 20% of the asked (B: 0.114, 43% over). | 50% |
| W20 within 3 of W19 on "near the asked". | 50% |

**What would count as wrong.** Near the asked and standing still again at 0.02 m/s: then being exact and crawling
pull against each other at the bottom, and the site is better served by B's overshoot than by a dead zone. No
change in the overshoot: 2 a second is too little beside what the faster gait earns elsewhere, and the tracking
reward's width is the lever.

## Results, 11 December 21:36 UTC

`near` is the count of the 16 slow commands whose middle robot moves at 0.75 to 1.25 times the asked.

| Run | walked, of 16 | near, of 16 | multiples of the asked | 0.06 / 0.12 m/s forward | sidestep 0.08 | turn 1.0 rad/s | Flat | Cone, of 288 | Stop, of 384 | House falls |
|---|---|---|---|---|---|---|---|---|---|---|
| live walk | 12 | 13 | 0.8 to 1.2 | | | | | | 0 | 846 |
| B (W15b) | 16 | 0 | 1.5 to 2.6 | 0.090 / 0.135 | 0.114 | 1.16 | 736 | 288 | 369 | 627 |
| W19 `..._calm_exact_a` | 13 | 8 | 1.1 to 1.6 | 0.070 / 0.121 | 0.092 | 1.04 | 736 | 288 | 384 | **553** |
| W20 `..._calm_exact_b` | 15 | 8 | 1.0 to 1.6 | 0.069 / 0.120 | 0.089 | 1.07 | 736 | 288 | 384 | 715 |

W19 does not walk left or right at 0.02 m/s (6 and 0 robots of 32); W20 misses backward at 0.02 (17). Told 0.8 mph
both walk 0.33 m/s, told 0.7 mph 0.28.

| Prediction | How sure | Held? |
|---|---|---|
| W19 near the asked on 10 of the 16 or more. | 50% | **No**: 8. |
| W19 walks 14 of the 16 or more. | 55% | **No**: 13. |
| W19 keeps the flat test whole and the stop at 350 or more. | 55% | **Yes**: 736 and 384. |
| W19's sidestep at 0.08 m/s within 20% of the asked. | 50% | **Yes**: 0.092, 15% over. |
| W20 within 3 of W19 on "near the asked". | 50% | **Yes**: 8 and 8. |

**Read.** Paying for the asked speed and no more halves the overshoot everywhere in 1,000 updates and costs nothing
else: the ordinary commands are on the asked (the turn 4 to 7% over, the sidestep 11 to 15%), the stop is whole, and
W19 falls less on the house ground than any walk of the session. What it began to give back is the bottom: W19
stands again at a sidestep of 0.02 m/s, the "wrong" this note named. **W20 is the walk to offer.**
