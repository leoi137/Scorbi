"""Isaac Lab tasks for Scorbi. Importing this module registers them."""

import gymnasium as gym

gym.register(
    id="Scorbi-Velocity-Flat",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    disable_env_checker=True,
    kwargs={
        "env_cfg_entry_point": f"{__name__}.env_cfg:ScorbiFlatEnvCfg",
        "rsl_rl_cfg_entry_point": f"{__name__}.agent_cfg:ScorbiFlatPPORunnerCfg",
        "default_agent": "rsl_rl",
    },
)

# Probes: one thing changed each (variants.py).
_VARIANTS = [("Scorbi-Velocity-Flat-StockReward", "variants:ScorbiFlatStockRewardEnvCfg"), ("Scorbi-Velocity-Flat-LinVel", "variants:ScorbiFlatLinVelEnvCfg")]
_VARIANTS += [("Scorbi-Velocity-Flat-Tall", "variants:ScorbiFlatTallEnvCfg")]  # a What If: paid only for being tall
# The reward ladder: rung n has the first n terms of ladder.LADDER on top of tracking (ladder.py).
_VARIANTS += [(f"Scorbi-Velocity-Flat-Ladder{n}", f"ladder:Ladder{n}EnvCfg") for n in range(1, 7)]
_VARIANTS += [("Scorbi-Velocity-Flat-Ladder1-Steps", "ladder:Ladder1StepsEnvCfg")]  # rung 1 + long steps
_VARIANTS += [(f"Scorbi-Velocity-Flat-Ladder2-{n}", f"ladder:Ladder2{n}EnvCfg") for n in ("Drag", "Bounce", "Fidget", "Paired")]  # rung 2 + one of rungs 4 to 6
# The production walk: the chosen recipe with the first n disturbance groups on (production.py).
_VARIANTS += [(f"Scorbi-Velocity-Flat-Walk-G{n}", f"production:WalkG{n}EnvCfg") for n in range(0, 9)]
_VARIANTS += [("Scorbi-Velocity-Flat-Production", "production:ProductionEnvCfg")]  # block E: the chosen recipe, every group that passed
_VARIANTS += [("Scorbi-Velocity-Flat-Production-Plain", "production:ProductionPlainEnvCfg")]  # the comparison: rung 2 alone, every group
_VARIANTS += [("Scorbi-Velocity-Flat-Production-Fidget", "production:ProductionFidgetEnvCfg")]  # for skill 5: the recipe + fidget at rest
_VARIANTS += [("Scorbi-Velocity-Flat-Production-Fast", "production:ProductionFastEnvCfg")]  # the plain production recipe, forward commands up to 0.40 m/s
_VARIANTS += [("Scorbi-Velocity-Flat-Production-Fast-Limit", "production:ProductionFastLimitEnvCfg")]  # the same with a price on leg joint speed over the servo's
_VARIANTS += [("Scorbi-Velocity-Flat-Production-Top-Limit", "production:ProductionTopLimitEnvCfg")]  # Production-Fast-Limit told to walk up to 0.50 m/s (1.1 mph)
_VARIANTS += [("Scorbi-Velocity-Flat-Remote", "production:RemoteEnvCfg")]  # Production-Fast-Limit with every direction faster, for a remote control
# The fast-walk probes: forward commands up to 0.40 m/s (fast.py).
_VARIANTS += [("Scorbi-Velocity-Flat-Fast", "fast:FastEnvCfg"), ("Scorbi-Velocity-Flat-Fast-Narrow", "fast:FastNarrowEnvCfg")]
_VARIANTS += [("Scorbi-Velocity-Flat-TopSpeed", "fast:TopSpeedEnvCfg"), ("Scorbi-Velocity-Flat-AllFast", "fast:AllFastEnvCfg")]  # past 0.8 mph; every direction faster
_VARIANTS += [("Scorbi-Velocity-Flat-Remote-Probe", "fast:RemoteProbeEnvCfg")]  # AllFast with slow commands kept common and a price on leg speed
# Ground that is not flat (rough.py): the remote-control task on the house terrain, and the flat task with the one physics change that needs.
_VARIANTS += [("Scorbi-Velocity-Rough", "rough:RoughEnvCfg"), ("Scorbi-Velocity-Flat-Remote-NewtonContacts", "rough:RemoteNewtonContactsEnvCfg")]
_VARIANTS += [("Scorbi-Velocity-Rough-NoScan", "rough:RoughNoScanEnvCfg")]  # probe: the critic without ground heights
_VARIANTS += [("Scorbi-Velocity-Rough-Stumble", "rough:RoughStumbleEnvCfg")]  # probe: a cost on feet hitting things side-on
_VARIANTS += [("Scorbi-Velocity-Rough-OldJoints", "rough:RoughOldJointsEnvCfg"), ("Scorbi-Velocity-Flat-Remote-OldJoints", "rough:RemoteOldJointsEnvCfg")]  # probe: joint readings one control step old
_VARIANTS += [("Scorbi-Velocity-Rough-Memory", "rough:RoughMemoryEnvCfg"), ("Scorbi-Velocity-Flat-Remote-Memory", "rough:RemoteMemoryEnvCfg")]  # probe: the policy also gets its four last readings
_VARIANTS += [("Scorbi-Velocity-Rough-Lift", "rough:RoughLiftEnvCfg")]  # probe: a cost on feet that move low over the ground
_VARIANTS += [("Scorbi-Velocity-Rough-Under1", "rough:RoughUnder1EnvCfg"), ("Scorbi-Velocity-Rough-Under2", "rough:RoughUnder2EnvCfg")]  # probes: the same cost per time, at two weights
# The grab (grab.py): all 15 joints, an item on the floor, perfect sight.
_VARIANTS += [("Scorbi-Grab", "grab:GrabEnvCfg")]
_VARIANTS += [("Scorbi-Grab-Servo", "grab:GrabServoEnvCfg"), ("Scorbi-Grab-Strict", "grab:GrabStrictEnvCfg")]  # the servo's limits; and a hold that is still
_VARIANTS += [("Scorbi-Grab-Clear", "grab:GrabClearEnvCfg"), ("Scorbi-Grab-Pinch", "grab:GrabPinchEnvCfg")]  # a lift that tipping cannot earn; and a reward for the pinch
_VARIANTS += [("Scorbi-Grab-Hold", "grab:GrabHoldEnvCfg")]  # friction that holds a pinched item (elliptic cone, impratio 100)
_VARIANTS += [("Scorbi-Grab-Hold2", "grab:GrabHold2EnvCfg"), ("Scorbi-Grab-Hand", "grab:GrabHandEnvCfg")]  # the squeeze fixed and targets in range; and half the tries start in the hand
_VARIANTS += [("Scorbi-Grab-Still", "grab:GrabStillEnvCfg"), ("Scorbi-Grab-Gentle", "grab:GrabGentleEnvCfg")]  # a hold that is still; and a squeeze under the rated torque
_VARIANTS += [("Scorbi-Grab-Calm", "grab:GrabCalmEnvCfg"), ("Scorbi-Grab-Mixed", "grab:GrabMixedEnvCfg")]  # a body that stands still under the item; and the item's friction from 0.8 to 1.5
_VARIANTS += [("Scorbi-Grab-Smooth", "grab:GrabSmoothEnvCfg"), ("Scorbi-Grab-Filter", "grab:GrabFilterEnvCfg")]  # targets that do not flip: by a cost, or by a low-pass
_VARIANTS += [("Scorbi-Grab-Seen", "grab:GrabSeenEnvCfg"), ("Scorbi-Grab-Steady", "grab:GrabSteadyEnvCfg")]  # the item's place seen up to 10 mm off; the low-pass and the cost together
_VARIANTS += [("Scorbi-Grab-Items", "grab:GrabItemsEnvCfg")]  # eight boxes of 16 to 30 mm and 4 to 50 g in place of the one cube
_VARIANTS += [("Scorbi-Grab-Slow", "grab:GrabSlowEnvCfg"), ("Scorbi-Grab-Soft", "grab:GrabSoftEnvCfg")]  # a pick-up that is not a lunge: a cost on the body's motion; and on torque over the rated
_VARIANTS += [("Scorbi-Grab-Rate", "grab:GrabRateEnvCfg"), ("Scorbi-Grab-Rate-Half", "grab:GrabRateHalfEnvCfg")]  # no target faster than 3 rad/s; than 1.5
_VARIANTS += [("Scorbi-Grab-Keep", "grab:GrabKeepEnvCfg")]  # a price each time a held item is let go
_VARIANTS += [("Scorbi-Grab-Rate-Keep", "grab:GrabRateKeepEnvCfg")]  # the limit on target speed and the price on letting go, together
_VARIANTS += [("Scorbi-Grab-Covered", "grab:GrabCoveredEnvCfg"), ("Scorbi-Grab-Rate-Covered", "grab:GrabRateCoveredEnvCfg")]  # the item is not seen while the claw is around it
_VARIANTS += [("Scorbi-Grab-Rate-Grip", "grab:GrabRateGripEnvCfg")]  # while the claw is around the item, the item is told to be at the grip point
_VARIANTS += [("Scorbi-Grab-Rate-Low", "grab:GrabRateLowEnvCfg")]  # a cost on carrying the item higher than 60 mm
_VARIANTS += [("Scorbi-Grab-Rate-Low-Grip", "grab:GrabRateLowGripEnvCfg")]  # both: the cost on a high carry and the grip-point reading
_VARIANTS += [("Scorbi-Grab-Round", "grab:GrabRoundEnvCfg")]  # balls and rods (capsules) in place of the boxes
_VARIANTS += [("Scorbi-Grab-Stand", "grab:GrabStandEnvCfg"), ("Scorbi-Grab-Round-Stand", "grab:GrabRoundStandEnvCfg")]  # a reward for holding with the body standing
_VARIANTS += [("Scorbi-Grab-Stand-Twist", "grab:GrabStandTwistEnvCfg"), ("Scorbi-Grab-Round-Stand-Twist", "grab:GrabRoundStandTwistEnvCfg")]  # contacts on the items that resist a twist (research 0067)
_VARIANTS += [("Scorbi-Grab-Stand-Twist-Seat", "grab:GrabStandTwistSeatEnvCfg")]  # a reward for holding the item at the grip point (research 0070)
_VARIANTS += [("Scorbi-Grab-Stand-Twist-Seat-Stiff", "grab:GrabStandTwistSeatStiffEnvCfg"), ("Scorbi-Grab-Round-Stand-Twist-Seat", "grab:GrabRoundStandTwistSeatEnvCfg")]  # stiffer item contacts; the seat for round items (research 0071)
_VARIANTS += [("Scorbi-Grab-Stand-Twist-Seat-Level", "grab:GrabStandTwistSeatLevelEnvCfg"), ("Scorbi-Grab-Round-Stand-Twist-Seat-Level", "grab:GrabRoundStandTwistSeatLevelEnvCfg")]  # a reward for holding with the body level (research 0072)
_VARIANTS += [("Scorbi-Grab-Site", "grab:GrabSiteEnvCfg")]  # the website's block, pen and pencil beside the eight boxes (research 0074)
_VARIANTS += [("Scorbi-Grab-Site-Fine", "grab:GrabSiteFineEnvCfg")]  # 2 ms steps and the website item contacts (research 0084)
# Get up (getup.py): dropped turned any way, all 15 joints.
_VARIANTS += [("Scorbi-GetUp", "getup:GetUpEnvCfg")]
_VARIANTS += [("Scorbi-GetUp-Lie", "getup:GetUpLieEnvCfg")]  # let go clear of the floor, and the policy only has it once it lies
_VARIANTS += [("Scorbi-GetUp-Lie-Rated", "getup:GetUpLieRatedEnvCfg")]  # and a cost on torque over the rated 0.36 N m
_VARIANTS += [("Scorbi-GetUp-Lie-Rated-Self", "getup:GetUpLieRatedSelfEnvCfg")]  # and the robot's own parts collide
# Carry (carry.py): the walk's task with an item in the claw. A test's task.
_VARIANTS += [("Scorbi-Carry", "carry:CarryEnvCfg")]
_VARIANTS += [("Scorbi-Carry-Items", "carry:CarryItemsEnvCfg"), ("Scorbi-Carry-Round", "carry:CarryRoundEnvCfg")]  # the grab's items, for a carry that starts where a grab ended
# The carry as one network (carrynet.py): the walk made wider, with the arm and the claw its own.
_VARIANTS += [("Scorbi-Carry-Net", "carrynet:CarryNetEnvCfg"), ("Scorbi-Carry-Net-Site", "carrynet:CarryNetSiteEnvCfg")]  # the eight boxes; the website's items too (research 0075)
_VARIANTS += [("Scorbi-Carry-Gate", "carrynet:CarryGateEnvCfg"), ("Scorbi-Carry-Gate-Site", "carrynet:CarryGateSiteEnvCfg")]  # the item pays only while the command is followed (research 0077)
_VARIANTS += [("Scorbi-Carry-Net-Site-Light", "carrynet:CarryNetSiteLightEnvCfg")]  # the claw squeezes 0.02 rad at the hand-over, not 0.11 (research 0081)
_VARIANTS += [("Scorbi-Carry-Net-Site-Light-Fine", "carrynet:CarryNetSiteLightFineEnvCfg")]  # 2 ms steps, as the website (research 0082)
_VARIANTS += [("Scorbi-Carry-Net-Site-Fine", "carrynet:CarryNetSiteFineEnvCfg")]  # squeeze 0.11 in 2 ms steps (research 0083)
_VARIANTS += [("Scorbi-Carry-Net-Site-Fine-Ease", "carrynet:CarryNetSiteFineEaseEnvCfg"), ("Scorbi-Carry-Net-Site-Match", "carrynet:CarryNetSiteMatchEnvCfg")]  # the lift over 0.6 s; the website item contacts (research 0084)
_VARIANTS += [("Scorbi-Carry-Net-Site-Match-Firm", "carrynet:CarryNetSiteMatchFirmEnvCfg"), ("Scorbi-Carry-Net-Site-Match-Firmer", "carrynet:CarryNetSiteMatchFirmerEnvCfg")]  # a hold of 0.18 or 0.30 N m is paid for (research 0089)
_VARIANTS += [("Scorbi-Carry-Net-Site-Match-Still", "carrynet:CarryNetSiteMatchStillEnvCfg")]  # an item that has not crept from its hand-over is paid for (research 0090)
_VARIANTS += [("Scorbi-Sit-Tidy", "sit:SitTidyEnvCfg")]  # the legs folded alike when sat, as the website's scripted sit (research 0091)
_VARIANTS += [("Scorbi-Velocity-Rough-Rest", "rough:RoughRestEnvCfg"), ("Scorbi-Velocity-Rough-Rest-Even", "rough:RoughRestEvenEnvCfg")]  # four feet at rest; and feet that share a walk (research 0092)
_VARIANTS += [("Scorbi-Sit-Tidy-Close", "sit:SitTidyCloseEnvCfg")]  # the pose fitted to where the belly rests, and paid for being close (research 0093)
_VARIANTS += [("Scorbi-Velocity-Rough-Rest2", "rough:RoughRest2EnvCfg"), ("Scorbi-Velocity-Rough-Rest2-Rare", "rough:RoughRest2RareEnvCfg")]  # at rest the least loaded foot carries its share (research 0094)
_VARIANTS += [("Scorbi-Velocity-Rough-Rest2-Rare-Even", "rough:RoughRest2RareEvenEnvCfg")]  # and feet that share a walk (research 0095)
_VARIANTS += [("Scorbi-Velocity-Rough-Rest2-Rare-Even3", "rough:RoughRest2RareEven3EnvCfg")]  # three times the cost on uneven feet (research 0096)
_VARIANTS += [("Scorbi-Velocity-Flat-Remote-SiteContacts", "rough:RemoteSiteContactsEnvCfg"), ("Scorbi-Velocity-Flat-Remote-Rest2-Site", "rough:RemoteRest2SiteEnvCfg")]  # the website cone; commands down to a crawl (research 0097)
_VARIANTS += [("Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl", "rough:RemoteRest2SiteCrawlEnvCfg")]  # the share of the asked speed paid four times as much (research 0098)
_VARIANTS += [("Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2", "rough:RemoteRest2SiteCrawl2EnvCfg")]  # one command in five a crawl in any direction or a slow turn (research 0099)
_VARIANTS += [("Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm", "rough:RemoteRest2SiteCrawl2CalmEnvCfg")]  # Crawl2 with the action's change costing four times as much (research 0099)
_VARIANTS += [("Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Paired", "rough:RemoteRest2SiteCrawl2PairedEnvCfg"), ("Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm-Paired", "rough:RemoteRest2SiteCrawl2CalmPairedEnvCfg")]  # swings that last, after a stance as long (research 0100)
_VARIANTS += [("Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm-Exact", "rough:RemoteRest2SiteCrawl2CalmExactEnvCfg")]  # paid for the asked speed and turn rate and no more (research 0101)
_VARIANTS += [("Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm-Exact4", "rough:RemoteRest2SiteCrawl2CalmExact4EnvCfg")]  # the two near-the-asked terms paid 4 a second (research 0102)
_VARIANTS += [("Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm-Exact-Low", "rough:RemoteRest2SiteCrawl2CalmExactLowEnvCfg")]  # 35 commands in 100 a crawl (research 0103)
_VARIANTS += [("Scorbi-Velocity-Rough-Pit", "rough:RoughPitEnvCfg"), ("Scorbi-Velocity-Rough-Pit-Under2", "rough:RoughPitUnder2EnvCfg")]  # steps only, forward: out of a pit (research 0104)
# Sit and stand up (sit.py): the get-up, told which to do.
_VARIANTS += [("Scorbi-Sit", "sit:SitEnvCfg")]  # research 0076
_VARIANTS += [("Scorbi-Sit-Site", "sit:SitSiteEnvCfg"), ("Scorbi-Sit-Site-Stance", "sit:SitSiteStanceEnvCfg")]  # the website's contacts; and a stand that ends in the walk's stance (research 0078)
_VARIANTS += [("Scorbi-Sit-Site-Soon", "sit:SitSiteSoonEnvCfg")]  # the stance pays most in the first second after being told to stand (research 0080)
# The kept walk for a robot that is not the model (real.py, research 0107): weaker servos, a heavier body, wrong and late readings, and all three.
_VARIANTS += [(f"Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm-Exact-{n}", f"real:Walk{n}EnvCfg") for n in ("Motors", "Heavy", "Sensing", "Real")]
_VARIANTS += [("Scorbi-Sit-Tidy-Close-Held", "sit:SitTidyCloseHeldEnvCfg")]  # something in the claw: it is stopped open, and the finger is heavier (research 0107)
_VARIANTS += [("Scorbi-Grab-Site-Blind", "grab:GrabSiteBlindEnvCfg"), ("Scorbi-Grab-Site-Blind-Wide", "grab:GrabSiteBlindWideEnvCfg"), ("Scorbi-Grab-Site-Blind-Approach", "grab:GrabSiteBlindApproachEnvCfg"), ("Scorbi-Grab-Site-Blind-Reach", "grab:GrabSiteBlindReachEnvCfg")]  # the camera does not see the grab: only where the item was when the try began (research 0107)
_VARIANTS += [("Scorbi-Grab-Site-Blind-Reach-Real", "real:GrabSiteBlindReachRealEnvCfg")]  # the blind grab on a heavier body, weaker servos and wrong, late readings (research 0113)
_VARIANTS += [("Scorbi-Sit-Tidy-Close-Held-Real", "real:SitTidyCloseHeldRealEnvCfg")]  # the sit and stand on the same robots (research 0114)
_VARIANTS += [("Scorbi-Grab-Round-Blind-Reach", "grab:GrabRoundBlindReachEnvCfg"), ("Scorbi-Grab-Round-Blind-Reach-Real", "real:GrabRoundBlindReachRealEnvCfg"), ("Scorbi-Grab-Round-Blind-Reach-Late", "real:GrabRoundBlindReachLateEnvCfg")]  # the blind grab with balls and rods (research 0116)
# Joint readings 0 to 0.1 s late, where the -Real tasks have 0 or 0.02 s (research 0115).
_VARIANTS += [("Scorbi-Grab-Site-Blind-Reach-Late", "real:GrabSiteBlindReachLateEnvCfg"), ("Scorbi-Sit-Tidy-Close-Held-Late", "real:SitTidyCloseHeldLateEnvCfg"), ("Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm-Exact-Late", "real:WalkLateEnvCfg"), ("Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm-Exact-Late-Crawl", "real:WalkLateCrawlEnvCfg"), ("Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm-Exact-Late-Crawl-Still", "real:WalkLateCrawlStillEnvCfg"), ("Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm-Exact-Late8-Crawl", "real:WalkLate8CrawlEnvCfg"), ("Scorbi-Grab-Site-Blind-Reach-Late8", "real:GrabSiteBlindReachLate8EnvCfg")]
for _id, _cfg in _VARIANTS:
    gym.register(
        id=_id,
        entry_point="isaaclab.envs:ManagerBasedRLEnv",
        disable_env_checker=True,
        kwargs={
            "env_cfg_entry_point": f"{__name__}.{_cfg}",
            "rsl_rl_cfg_entry_point": f"{__name__}.agent_cfg:ScorbiFlatPPORunnerCfg",
            "default_agent": "rsl_rl",
        },
    )
