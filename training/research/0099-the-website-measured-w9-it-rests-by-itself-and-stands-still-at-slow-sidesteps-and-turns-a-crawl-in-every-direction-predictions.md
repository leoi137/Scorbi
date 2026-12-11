# 0099 · The website measured W9: it rests by itself and stands still at slow sidesteps and turns; a crawl in every direction; predictions

11 December 2026, 16:20 UTC. Instance 64350780. GPU hours of session 2026-12-b: 30.3 of 42.

## What the website orb measured on W9 (`flat_rest2_site_a` at 1,500), 16:05 UTC

Nothing shipped. Its read: close, not worth swapping yet.

- **Rest: yes.** 192 stops with the site's idle stand switched off: four feet 3 s after in 180 (live walk 5), in a
  median of 0.50 s, at 63 mm. With the stand on 179 (live 175). With this walk the idle stand adds nothing.
- **Full site test: fails.** Shift+W 30 of 32 and Q 31 of 32. All three failed tries are at a door frame, where the
  site's bumper slides the robot along the frame and so asks for a slow sideways or diagonal move (0.069 m/s left with
  0.023 forward; 0.063 left with 0.019 forward; 0.040 forward with 0.038 left). W9 stood on four feet and moved 0.000
  for 20 s. The live walk passes all three. Sit, sit then W, bow, wave, dance, get-up and the scripted grab pass.
- **Dead zone on open oak** (asked, moved): forward 0.018, 0.027, 0.036 m/s: 0 (live walk 0.001, 0.017, 0.032).
  Backward 0.018, 0.030: 0. Step right up to 0.042: 0. Step left up to 0.063: 0 (live walk: 0 to 0.008 up to 0.042).
  Turn 0.15 and 0.25 rad/s: 0 and 0.008 (live 0.165 and 0.318). The site asks for these from its bumper, a light push
  on the touch joystick and the grab assist's last centimetres.
- **Fluidity, measured, not seen** (its browser draws 1 to 2 frames a second): body bounce at W 2.65 to 1.69 mm, at
  Shift+W 5.09 to 2.63 mm; leg joint acceleration 77 to 93 rad/s² at W and 82 to 116 at Shift+W; foot touchdowns a
  second 17.5 to 22. A steadier body on busier legs. Whether that looks more fluid needs the owner's eye.
- **What it asks for:** W9's rest, and moving at every command down to about 0.02 m/s in any direction, diagonals
  included, and turns down to about 0.1 rad/s.

## Why W9 never learned them

- `min_turn` is 0.3 rad/s in every task: a drawn turn under it becomes a straight walk. No walk was ever trained at a
  turn of 0.1 to 0.3 rad/s; the live walk does it untaught.
- The slow commands are not rare: two in five robots draw from ranges 0.3 times as wide, so about one command in eight
  is under 0.07 m/s, in every direction. (0098 said one in a hundred at the floor; that is true only of the floor
  itself.) W9 was paid 0.5 a second for the share of the asked speed and still stands. So the pay is too small beside
  what it earns standing, or the mix of a slow speed with a turn in the same command hides it. W10 (pay 2) will say
  which for the forward crawl.

## A test that sees it: `evaluate.py --crawl`

16 commands in the website's cone (task `Scorbi-Velocity-Flat-Remote-SiteContacts`), 32 robots each, 20 s: 0.02 and
0.04 m/s forward, backward, left and right; two diagonals at 0.042; two of the door-frame slides above; turns of 0.15
and 0.25 rad/s each way. A robot walks when it moves at half the asked speed or turn rate or more; a command is
walked when 29 of its 32 robots do. Read with `read_crawl.py` (batch `site_crawl2`).

| | commands walked, of 16 | robots walking, of 512 | not walked |
|---|---|---|---|
| live walk (`rough_keep_plain_a` 4,000) | 12 | 408 | forward 0.02 (0 robots), left 0.02 and 0.04 (0, 0), backward 0.02 (27) |
| W9 (`flat_rest2_site_a` 1,500) | 4 | 189 | all but forward 0.04, right diagonal, the two door slides; every turn 0 to 4 robots |

It agrees with the website on the live walk (its forward 0.018 and its left sidestep) and on W9's turns and 0.02 m/s.
**It does not reproduce the door frame:** on open floor W9 walks both door-slide commands with all 32 robots; on the
site, pressed on the frame by the bumper, it stood. The website's test decides; this one only sorts candidates.

## Runs

New task `Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2`: W10's task (share of the asked speed paid 2 a second) and

- one command in five is a crawl (`rel_crawl_envs` 0.2): two in three of those a speed of 0.02 to 0.07 m/s in a
  direction drawn all the way round, no turn; one in three a turn on the spot of 0.1 to 0.3 rad/s, either way;
- `share_of_asked_turn` paid 2 a second: the turn's twin of `share_of_asked_speed`.

- **W13. `flat_rest2_site_crawl2_a`**: from W9 at 1,500, 1,000 updates, seed 1. In the lane W10 leaves.
- **W14. `flat_rest2_site_crawl2_b`**: the same with seed 2. In the lane W11 leaves.

W12 (0098: W9 trained on) is not run: its lane goes to W13, since more of W9's task does not teach these commands.
Before training, each lane runs the crawl test on the run that left it (W10, W11). Each new walk: house ground, flat
test at 500 and its last update, and in the website's cone the look, the 16 crawl commands and the stop (the new
scorer: four feet 3 s after). W13's lane trains 5 updates with 512 robots first and stops if that fails.

| Prediction | How sure |
|---|---|
| W10 (forward crawl paid 2) on the 16 commands: 8 or fewer walked. Paying more without asking more often or in other directions is not enough. | 65% |
| W13 walks 14 of the 16 commands or more (W9: 4, live walk: 12). | 50% |
| W13 walks all four turns (29 of 32 robots or more each). | 65% |
| W13 walks all four of the 0.02 m/s commands. | 30% |
| W13 keeps W9's stop: four feet 3 s after in 350 of 384 or more. | 55% |
| W13 passes the whole flat test at 1,000 and the 288 in the website's cone. | 60% |
| W14 within 2 commands of W13 on the 16. | 55% |

**What would count as wrong.** W13 crawling and resting on three feet again: then the rest and the crawl pull against
each other in this network, and the site keeps its idle stand with whichever walk crawls. W13 no better than W9 on
the turns: then the pay is not what is missing, and the turn needs its own look (the tracking reward's width for the
turn rate).

## Added 17:40 UTC, before any result of W13 or W14

**W13 and W14 started at 17:36 UTC, not 16:50.** The queue script's 5-update trial failed on a quoting mistake of mine
(the script was written through ssh inside single quotes, which ate its own), so both lanes stood idle for 48 and 29
minutes. Fixed; the trial then ran its 5 updates with both new reward terms in the log.

**W10 on the 16 commands: 8 walked, 269 of 512 robots** (W9: 4 and 189; W11, W9's recipe with seed 2: 7 and 248).
Prediction (8 or fewer, 65%): held. Paying 2 a second gave W10 every sidestep and backward walk at 0.04 m/s; it
walks none of the four at 0.02 m/s and no turn (0, 0, 0 and 10 of 32 robots).

- **W15. `flat_rest2_site_crawl2_calm_a`**: W13 with one change, task
  `Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm`: the change of the action from one step to the next costs 0.2,
  not 0.05. From W9 at 1,500, 1,000 updates, seed 1. Why: the owner finds the walk not fluid, and on the website W9's
  legs step more often and accelerate harder than the live walk's. Today the term costs about 0.3 in an episode that
  earns 27, so it steers nothing. In the third lane, after 5 updates with 512 robots.

| Prediction | How sure |
|---|---|
| W15 changes its action less than W13: the flip rate of the action at 0.14 m/s (`forward_top`, website cone) lower by a fifth or more. | 60% |
| W15 passes the whole flat test at 1,000. | 60% |
| W15 walks 2 or more commands fewer than W13 of the 16: a walk that pays for every change of its action stands still sooner. | 45% |

**What would count as wrong.** The flip rate unchanged: the cost is still too small, or the busy legs are not a matter
of the action's change at all but of the step length, and the lever is the time a foot spends in the air.

## Added 17:50 UTC, before any result: each of the three trained on

All three train at once at 228 and 113 of 1,000 updates and will be done and tested by about 18:45 UTC; the next look
is at 19:35. So each lane goes on by itself: the same task and seed from the run's own update 1,000, for 1,000 more.

- **W13b `flat_rest2_site_crawl2_a2`**, **W14b `flat_rest2_site_crawl2_b2`**, **W15b `flat_rest2_site_crawl2_calm_a2`**.

The run records of W13, W14 and W15 say research 0098; they belong to this note.

| Prediction | How sure |
|---|---|
| Each walks as many of the 16 commands at 2,000 as at 1,000, or more. | 65% |
| One of the three or more walks 15 of the 16 at 2,000. | 35% |
| Each passes the whole flat test at its 2,000. | 60% |

## Results, 11 December 19:45 UTC

All six trained and tested by 19:11 UTC. `site_crawl2` is the 16 slow commands; the stop is four feet 3 s after.

| Run | 16 commands walked | Robots walking, of 512 | Not walked (robots of 32) | Flat test | Website cone, 9 commands | Stop, of 384 | House falls |
|---|---|---|---|---|---|---|---|
| live walk | 12 | 408 | forward 0.02 (0), left 0.02, 0.04 (0, 0), backward 0.02 (27) | | | 0 | 846 |
| W9 `flat_rest2_site_a` 1,500 | 4 | 189 | | 736 | 288 | 384 | 750 |
| W13 `flat_rest2_site_crawl2_a` 1,000 | 13 | 458 | backward 0.02 (6), left 0.02 (19), right 0.02 (17) | 736 | 288 | 384 | test crashed |
| W14 `flat_rest2_site_crawl2_b` 1,000 | 14 | 483 | backward 0.02 (19), left 0.02 (17) | 736 | **266** (22 off course) | 384 | test crashed |
| W15 `flat_rest2_site_crawl2_calm_a` 1,000 | 14 | 485 | backward 0.02 (24), right 0.02 (13) | 736 | 288 | 384 | 893 |
| W13b `..._crawl2_a2` (W13's 2,000) | 14 | 489 | left 0.02 (20), right 0.02 (21) | **672** (64 off course) | 288 | 384 | test crashed |
| **W14b `..._crawl2_b2` (W14's 2,000)** | 15 | 487 | backward 0.02 (7) | 736 | 288 | 384 | test crashed |
| **W15b `..._crawl2_calm_a2` (W15's 2,000)** | **16** | **512** | none | 736 | 288 | **369** (fast left turn 17 of 32) | **627** |

- Every one of the six walks every turn (0.15 and 0.25 rad/s, both ways, 32 of 32) and every 0.04 m/s command.
- Told 0.02 m/s forward they walk at 0.037 to 0.047 m/s: they overshoot twice over. `share_of_asked_speed` stops
  paying at the asked speed and the tracking reward is too wide to mind.
- W15b told 0.8 mph walks 0.32 m/s (the others 0.35 to 0.36) and 0.29 at 0.7 mph: the calm one gives up top speed.
- The four house tests that crashed ran two at a time (W13 with W14, W13b with W14b): `Warp CUDA error 700`. The
  calm lane's ran alone and passed. Run again one at a time (0100).
- The action's flip rate at 0.14 m/s in the website cone: W9 0.057, W13 0.075, W14 0.061, W15 0.070, W13b 0.061,
  W14b 0.044, W15b 0.059.

| Prediction | How sure | Held? |
|---|---|---|
| W13 walks 14 of the 16 commands or more. | 50% | **No**: 13. |
| W13 walks all four turns. | 65% | **Yes**, 32 of 32 each. |
| W13 walks all four of the 0.02 m/s commands. | 30% | **No**: only forward. |
| W13 keeps W9's stop: 350 of 384 or more. | 55% | **Yes**: 384. |
| W13 passes the whole flat test at 1,000 and the 288. | 60% | **Yes.** |
| W14 within 2 commands of W13. | 55% | **Yes**: 14. |
| W15's flip rate at 0.14 m/s lower than W13's by a fifth or more. | 60% | **No**: 0.070 against 0.075. |
| W15 passes the whole flat test at 1,000. | 60% | **Yes.** |
| W15 walks 2 or more commands fewer than W13. | 45% | **No**: one more. |
| Each trained on walks as many of the 16 at 2,000 or more. | 65% | **Yes**: 14, 15, 16. |
| One of the three or more walks 15 of the 16 at 2,000. | 35% | **Yes**: two do. |
| Each passes the whole flat test at its 2,000. | 60% | **No**: W13b 672 of 736. |

**Read.**

- **Asking for the crawl in every direction and paying the slow turn is what was missing.** 4 commands of 16 became
  13 to 16, with the rest after a stop kept (384 of 384 in five of six).
- **The cost on the action's change did not calm the action** (0.070 against 0.075). What it did, over 2,000 updates:
  the only walk at all 16 commands, the fewest falls on the house ground of any walk this session (627), a slower
  top speed, and a worse stop out of a fast left turn. One seed.
- **Two walks to offer the website:** W14b (15 of 16, everything else whole, top speed kept) and W15b (16 of 16, house
  627, stop 369, top speed 7 to 10% under). Its test decides.
