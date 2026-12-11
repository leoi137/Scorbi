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
