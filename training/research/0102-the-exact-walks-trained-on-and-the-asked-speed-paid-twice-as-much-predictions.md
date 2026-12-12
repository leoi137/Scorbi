# 0102 · The exact walks trained on, and the asked speed paid twice as much; predictions

11 December 2026, 21:37 UTC. Instance 64350780. GPU hours of session 2026-12-b: 35.5 of 42.

## Why

0101: the walks paid for the asked speed and no more crawl at 1.0 to 1.6 times the asked, from 1.5 to 2.6, after
1,000 updates. Every line of this session got better on its second 1,000 (0099). Whether more of the same or more
pay closes the rest is one run each.

## Runs

All 1,000 updates from the parent's update 1,000; each then trained on by itself for 1,000 more with its unchanged
task and seed (W20c, W19c, W21b).

- **W20b. `flat_rest2_site_crawl2_calm_exact_b2`**: W20 trained on, task -Calm-Exact, seed 2.
- **W19b. `flat_rest2_site_crawl2_calm_exact_a2`**: W19 trained on, seed 1.
- **W21. `flat_rest2_site_crawl2_calm_exact4_b`**: from W20, new task -Calm-Exact4 (`near_asked_speed` and
  `near_asked_turn` paid 4 a second, not 2), seed 2. W20b is its control: the same parent, seed and updates.
  5 updates with 512 robots first.

| Prediction | How sure |
|---|---|
| W20b walks 15 of the 16 or more and is near the asked on 10 or more (W20: 15 and 8). | 50% |
| W19b walks 14 of the 16 or more (W19: 13). | 50% |
| W21 is near the asked on 2 commands more than W20b, or more. | 45% |
| W21 walks fewer of the 16 than W20b. | 45% |
| All three keep the flat test whole and the stop at 350 of 384 or more. | 55% |
| Each second stage is near the asked on as many as its first, or more. | 60% |

**What would count as wrong.** W20b no nearer and W21 standing still at the bottom: the last of the overshoot is
not a matter of pay, and 1.2 to 1.4 times at a crawl is where this walk's shortest step puts it.

## Added 22:00 UTC, before any result: the website orb measured C (W20, `flat_rest2_site_crawl2_calm_exact_b` at 1,000)

Nothing shipped. **Its read: C over B.**

- **Full site test: passes (exit 0).** Speed against asked, live / B / C: W 97 / 104 / 95%, S 102 / 111 / 105%, turn
  keys 101 to 103 / 116 to 127 / 106 to 107%, sidestep 98 to 108 / 127 to 128 / 105 to 114%; with Shift, C is within
  6% on every key. No falls. Sit, sit then W, bow, wave, dance, get-up 32 of 32. At the door frame C slides along it
  as the live walk does (0.86 and 1.38 m); B walked into it and stood.
- **192 stops, idle stand off, four feet 3 s after:** live 5, B 182, C 183, in a median of 0.54 s (B 0.72 s). Stand
  on: 175, 177, 178. No falls. The idle stand still adds nothing.
- **Slow commands from standing:** crawls at 1.2 to 1.4 times the asked (B 1.5 to 2.3), slow turns at 1.3 to 1.5 (B 2
  to 3). A turn of 0.15 rad/s walks both ways and 0.10 walks to the left. **Two holes:** a left sidestep at
  0.030 m/s stands still in 8 of 8 tries (B walked it at 0.055; the live walk moves 0.005), and a right turn of
  0.10 rad/s stands still in 4 of 4.
- **Fluidity at W, live / B / C:** leg joint acceleration 77 / 89 / 79 rad/s²; body bounce 2.65 / 2.19 / 2.08 mm; side
  sway 0.028 / 0.018 / 0.015 m/s; pitch 1.67 / 0.87 / 1.39°; step timing's variation 0.39 / 0.30 / 0.42. At
  0.06 m/s the legs accelerate as the live walk's (47). Shift+W still drives them about 25% harder (102 against 82).
- **Scripted grab, carry, drop:** all pass their bars but one pencil drop line (28 of 31): the dropped pencil leans
  on a wall or a leg of furniture, its test's setup and not the walk.
- **If the owner approves C:** it would ship it with the idle stand off after one more full test and stop test in
  that setup; the tidy sit's upright gate is then not needed.

**Where my test and the website's part.** My 16 commands have C walking left at 0.02 m/s with 30 of 32 robots; on
the site it stands at 0.030 from standing, 8 of 8. Mine does not see that hole, so the three runs in training can
only be sorted by it, not passed. A version is sent on only if it beats C on mine (more of the 16 walked or nearer
the asked, with the stop, the flat test and the house ground kept); whether it closes the two holes is the
website's to say.

## Added 22:50 UTC: walk C and the tidy sit are live on the website

The owner approved at about 22:10 UTC ("Ship it all"). The website orb shipped at 22:44 UTC, website commit 9fe2f71:
walk C (`flat_rest2_site_crawl2_calm_exact_b` at 1,000) and the tidy sit (`sit_tidy_a2` at 1,000), **with the idle
stand on** and no upright gate.

- **Why the stand stays on.** With it off the full site test failed one line: D (turn right) 31 of 32. One try on
  the rug turned at 35% of the asked 1.0 rad/s, no fall; with the stand on the same try reaches 54% and passes. The
  walk before had 90% as its worst D try. C turns right badly out of its own rest stance at that spot on the rug.
  Everything else passed with the stand off, and the stop test was better there (183 of 192, median 0.54 s).
- **As shipped, full site test passes:** every walk key 32 of 32, no falls; share of the asked speed W 95%, S 105%,
  A 106%, D 107% (worst try 54%), Q 105%, E 114%, with Shift 97 to 105%. Sit 32 of 32 at 29 mm (before: 38 mm),
  fastest leg joint 6.4 rad/s (before: 10.1); sit then W 32 of 32. Get-up 32, 32 and 31 of 32 from the back, the
  left and the right, without the gate (the tidy sit's right-side get-up was 26 of 32 on the old walk). 192 stops:
  177 on four feet at 3 s (before: 175), median 0.88 s, no falls.
- **What to fix to take the stand off:** a right turn at 1.0 rad/s started from the walk's own rest stance on the rug.
  With the two holes at the bottom (left sidestep at 0.03 m/s, right turn of 0.10 rad/s from standing) that makes
  three, and two of the three are right turns from rest.

## Results, 11 December 23:40 UTC

All six trained and tested by 23:17 UTC. `near` as in 0101.

| Run | walked, of 16 | near, of 16 | Flat, of 736 | Cone, of 288 | Stop, of 384 | House falls | Does not walk (robots of 32) |
|---|---|---|---|---|---|---|---|
| C (W20 `..._calm_exact_b`), live | 15 | 8 | 736 | 288 | 384 | 715 | backward 0.02 (17) |
| W20b `..._exact_b2` | 13 | 7 | 736 | 288 | 384 | 777 | backward, left, right 0.02 (5, 6, 0) |
| W20c `..._exact_b3` | 12 | 6 | 736 | 287 | 384 | 985 | backward, left, right 0.02 (6, 1, 1); right turn 0.15 (27) |
| W19 `..._exact_a` | 13 | 8 | 736 | 288 | 384 | 553 | left, right 0.02 (6, 0); backward 0.02 (28) |
| W19b `..._exact_a2` | 12 | 9 | 736 | 288 | 384 | 542 | forward, backward, left 0.02 (19, 26, 1); right turn 0.15 (26) |
| W19c `..._exact_a3` | 14 | 10 | 736 | 288 | 384 | **506** | left 0.02 (0); left turn 0.15 (26) |
| W21 `..._exact4_b` | 10 | 5 | **704** | **254** | 376 | 939 | every 0.02 m/s; turns of 0.15 (0, 18) |
| W21b `..._exact4_b2` | 13 | 9 | 736 | 288 | 382 | 1,110 | forward, left 0.02 (0, 0); right turn 0.15 (23) |

W19c fails the flat test in training's own contacts (672 of 736, 64 off course); the others pass it.

| Prediction | How sure | Held? |
|---|---|---|
| W20b walks 15 of the 16 or more and is near the asked on 10 or more. | 50% | **No**: 13 and 7. |
| W19b walks 14 of the 16 or more. | 50% | **No**: 12. |
| W21 is near the asked on 2 commands more than W20b, or more. | 45% | **No**: 5 against 7. |
| W21 walks fewer of the 16 than W20b. | 45% | **Yes**: 10 against 13. |
| All three keep the flat test whole and the stop at 350 or more. | 55% | **No**: W21 704 of 736. |
| Each second stage is near the asked on as many as its first, or more. | 60% | **No**: W20c 6 against 7; the other two yes. |

**Read.**

- **Nothing here beats C; C stays the walk.** More of the same task does not bring the crawl nearer the asked (1.1 to
  1.5 times where it walks) and takes the bottom away: each line stops walking one or more of the 0.02 m/s
  commands. It is the "wrong" 0101 named: being exact and crawling pull against each other at the bottom, since
  standing still at 0.02 m/s loses little and a step that overshoots loses too.
- **Paying 4 a second is worse on every count** (W21): the crawl goes, the flat test breaks, the house ground too.
- W19's line falls least on the house ground of any walk of the session (553, 542, 506) and misses the left
  sidestep at 0.02 m/s throughout. That is the very hole the website found in C at 0.03.

## Added 12 December 00:05 UTC: the robot lay down while it held the block; fixed on the website, and what training owes

The owner saw it on the live site after the release: holding the block and standing still, the robot went down on
its belly. The website orb found the cause and shipped the fix at 23:43 UTC (website commit b459ca7).

- **Cause: the idle stand, not today's networks.** After 0.3 s with no key the sit network's stand takes the legs,
  with an item in the claw too. The stand reads the claw's angle and was trained with the claw shut (-0.38 rad).
  The block holds the claw open at -0.05 rad; reading that, the stand folds the legs. The pen (-0.31) and the pencil
  (-0.34) nearly shut it, so they never went down. Fed the pen's claw angle while holding the block, the stand
  keeps the body up in 21 of 21 tries; the arm's pose and the stoop of the grab do not matter.
- **It is as old as the idle stand** (website commit 15405f9, the morning of 11 December): with the walk and sit
  before today's release the block went down 8 of 8 times too, at 43 mm; the tidy sit lays it lower, 37 mm.
- **Fix:** the idle stand waits while the claw holds something; walk C rests on four feet by itself meanwhile.
  A new line of the website's test ("still with" each item: 3 s with no key after the grab and after the carry,
  body at 50 mm or more and within 20° of upright in every try): 0 of 31 before, 31 of 31 after for the block. The
  rest of the full site test is unchanged.
- **My guess was wrong in its cause.** I said the arm's pose, out and holding; it was one input, the claw's angle.
  And it was not new with the tidy sit, as I implied to the owner.
- **What training owes:** a stand or sit network that is to work while the claw holds something has to see the claw
  open in training. None of the session's sit networks did. The fourth time this session that a network met an
  input on the site it had never been given.
