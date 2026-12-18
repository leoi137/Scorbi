"""Sit and stand up as one network (research 0076): the kept get-up, told which of the two to do.

The get-up's task (`Scorbi-GetUp-Lie-Rated-Self`) with one more input, `posture`: 0 is stand, 1 is sit. It is the
last input, so `train.py` (SCORBI_START_APPEND=1) carries the get-up's weights over with a zero for it, and the policy
starts as the get-up: it stands whatever it is told.

  - told to stand, it is paid as the get-up is: upright, the body at its standing height, the joints in the stance;
  - told to sit, it is paid for the body low (the belly on the floor) and upright, and for lying there at rest:
    little torque and no motion. No pose of the legs is asked for;
  - what it is told flips every 2.5 to 5 s, so one try has it sit down and stand up;
  - 6 tries of 10 start standing in the stance; the others are let go turned any way, as the get-up's, so that it
    still gets up from its back.
"""

import math

import torch

import isaaclab_tasks.core.velocity.mdp as base_mdp

from isaaclab.managers import EventTermCfg as EventTerm
from isaaclab.managers import ObservationTermCfg as ObsTerm
from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

from .getup import LIE, UP, GetUpLieRatedSelfEnvCfg, LetLieJointPositionAction, LetLieJointPositionActionCfg, base_height, in_stance, risen, standing, upness
from .grab import ALL_JOINTS, BELLY, LEGS_AND_ARM, all_torque
from .robot import JOINTS, LEG_JOINTS, STAND, STAND_HEIGHT

SAT = BELLY + 0.008  # m: the body's origin under this, and upright, is sitting. The belly is on the floor at about 45 mm.
EASE = 0.2  # N^2 m^2: the torques' squares summed at which `at_rest` pays 37%. Standing takes about that; lying on the belly, none.


def sit(env) -> torch.Tensor:
    """What each robot is told: 0 stand, 1 sit."""
    if not hasattr(env, "_sit"):
        env._sit = torch.zeros(env.num_envs, device=env.device)
    return env._sit


def posture(env) -> torch.Tensor:
    return sit(env).unsqueeze(1)


def told_at(env) -> torch.Tensor:
    """The step of its try at which each robot was last told something new (research 0080)."""
    if not hasattr(env, "_told_at"):
        env._told_at = torch.zeros(env.num_envs, device=env.device, dtype=torch.long)
    return env._told_at


def reset_posture(env, env_ids: torch.Tensor, share: float = 0.5) -> None:
    told = sit(env)
    told[env_ids] = (torch.rand(len(told[env_ids]), device=env.device) < share).float()
    told_at(env)[env_ids] = 0


def flip_posture(env, env_ids: torch.Tensor) -> None:
    told = sit(env)
    told[env_ids] = 1.0 - told[env_ids]
    told_at(env)[env_ids] = env.episode_length_buf[env_ids]


def reset_standing(env, env_ids: torch.Tensor, share: float) -> None:
    """In `share` of the tries, start standing in the stance where the world starts. Runs after the get-up's reset events."""
    robot = env.scene["robot"]
    if not isinstance(env_ids, torch.Tensor):
        env_ids = torch.arange(env.num_envs, device=env.device)[env_ids]
    ids = env_ids[torch.rand(len(env_ids), device=env.device) < share]
    if len(ids) == 0:
        return
    pose = robot.data.default_root_pose.torch[ids].clone()
    pose[:, :3] += env.scene.env_origins[ids]
    robot.write_root_pose_to_sim_index(root_pose=pose, env_ids=ids)
    robot.write_root_velocity_to_sim_index(root_velocity=torch.zeros(len(ids), 6, device=env.device), env_ids=ids)
    joints = robot.data.default_joint_pos.torch[ids].clone()
    robot.write_joint_position_to_sim_index(position=joints, env_ids=ids)
    robot.write_joint_velocity_to_sim_index(velocity=torch.zeros_like(joints), env_ids=ids)


def is_sat(env, under: float = SAT) -> torch.Tensor:
    g = torch.nan_to_num(env.scene["robot"].data.projected_gravity_b.torch, nan=0.0)
    return (-g[:, 2] > UP) & (base_height(env) < under)


def sat(env, belly: float = BELLY) -> torch.Tensor:
    """Told to sit: how far the body has come down from its standing height to the belly's, up to 1, while upright."""
    low = ((STAND_HEIGHT - base_height(env)) / (STAND_HEIGHT - belly)).clamp(0.0, 1.0)
    return low * upness(env).square() * sit(env)


def at_rest(env, ease: float = EASE) -> torch.Tensor:
    """Told to sit and sitting: 1 with no torque in any motor, falling off with the torques' squares summed."""
    return torch.exp(-all_torque(env) / ease) * is_sat(env) * sit(env)


def moving_while_sat(env, asset_cfg: SceneEntityCfg) -> torch.Tensor:
    v = torch.nan_to_num(env.scene[asset_cfg.name].data.joint_vel.torch[:, asset_cfg.joint_ids], nan=0.0)
    return v.square().sum(dim=1) * is_sat(env) * sit(env)


def risen_if_told(env) -> torch.Tensor:
    return risen(env) * (1.0 - sit(env))


def in_stance_if_told(env, asset_cfg: SceneEntityCfg) -> torch.Tensor:
    return in_stance(env, asset_cfg) * (1.0 - sit(env))


@configclass
class SitEnvCfg(GetUpLieRatedSelfEnvCfg):
    """Task ``Scorbi-Sit``: the get-up's task, told to stand or to sit, and what it is told flips every 2.5 to 5 s."""

    def __post_init__(self):
        super().__post_init__()
        self.episode_length_s = LIE + 9.0
        for group in (self.observations.policy, self.observations.critic):
            group.posture = ObsTerm(func=posture)
        self.events.reset_standing = EventTerm(func=reset_standing, mode="reset", params={"share": 0.6})
        self.events.reset_posture = EventTerm(func=reset_posture, mode="reset")
        self.events.flip_posture = EventTerm(func=flip_posture, mode="interval", interval_range_s=(2.5, 5.0))
        r = self.rewards  # per second, told to stand: the get-up's 2 + 3 + 3. Told to sit: 2 upright, 3 low, 3 at rest.
        r.risen = RewTerm(func=risen_if_told, weight=3.0)
        r.in_stance = RewTerm(func=in_stance_if_told, weight=3.0, params={"asset_cfg": ALL_JOINTS})
        r.sat = RewTerm(func=sat, weight=3.0)
        r.at_rest = RewTerm(func=at_rest, weight=3.0)
        r.moving_while_sat = RewTerm(func=moving_while_sat, weight=-0.002, params={"asset_cfg": ALL_JOINTS})


# ── on the website's contacts, and a stand that ends in the walk's stance (research 0078) ──
LEGS = SceneEntityCfg("robot", joint_names=LEG_JOINTS, preserve_order=True)
CLOSE = 0.1  # rad: the website's line for a stand-up the walk can start from, on every leg joint


@configclass
class SitSiteEnvCfg(SitEnvCfg):
    """Task ``Scorbi-Sit-Site``: Scorbi-Sit on the website's contacts (elliptic friction cone, impratio 100), as the grabs.

    `sit_a`, trained on the walk's pyramidal cone, stands up lopsided on the website in 14 or 15 tries of 32.
    """

    def __post_init__(self):
        super().__post_init__()
        self.sim.physics.solver_cfg.cone = "elliptic"
        self.sim.physics.solver_cfg.impratio = 100.0


def stance_close(env, asset_cfg: SceneEntityCfg, within: float = CLOSE) -> torch.Tensor:
    """Told to stand and standing: 1 with every leg joint at the walk's stance, falling off as a bell `within` wide with the joint furthest from it."""
    q = torch.nan_to_num(env.scene[asset_cfg.name].data.joint_pos.torch[:, asset_cfg.joint_ids], nan=0.0)
    stance = torch.tensor([STAND[j] for j in LEG_JOINTS], device=q.device)
    off = (q - stance).abs().amax(dim=1)
    return torch.exp(-torch.square(off / within)) * standing(env) * (1.0 - sit(env))


@configclass
class SitSiteStanceEnvCfg(SitSiteEnvCfg):
    """Task ``Scorbi-Sit-Site-Stance``: Sit-Site, and 3 a second for standing with every leg joint within about 0.1 rad of the walk's stance.

    The get-up's own `in_stance` is a bell 0.7 rad wide over all 15 joints: two joints 0.3 rad off still earn 70% of it.
    """

    def __post_init__(self):
        super().__post_init__()
        self.rewards.stance_close = RewTerm(func=stance_close, weight=3.0, params={"asset_cfg": LEGS})


# ── a stand the walk can start from 0.3 s after it is up (research 0080) ──
SOON = 1.0  # s after being told to stand in which the stance pays `early` times as much


def stance_soon(env, asset_cfg: SceneEntityCfg, within: float = CLOSE, far: float = 0.6, soon: float = SOON, early: float = 3.0) -> torch.Tensor:
    """Told to stand and standing: how near the leg joint furthest from the walk's stance is, and three times that in the first second after being told.

    Half of it is `stance_close`'s bell `within` wide; the other half falls in a line to nothing at `far`, so that
    a stance 0.3 rad off still earns more than one 0.4 rad off. The clock runs from when the robot was told, which
    it cannot start again by ducking and rising.
    """
    q = torch.nan_to_num(env.scene[asset_cfg.name].data.joint_pos.torch[:, asset_cfg.joint_ids], nan=0.0)
    stance = torch.tensor([STAND[j] for j in LEG_JOINTS], device=q.device)
    off = (q - stance).abs().amax(dim=1)
    near = 0.5 * torch.exp(-torch.square(off / within)) + 0.5 * (1.0 - off / far).clamp(min=0.0)
    since = (env.episode_length_buf - told_at(env)).float() * env.step_dt
    weight = 1.0 + (early - 1.0) * (since < soon).float()
    return near * weight * standing(env).float() * (1.0 - sit(env))


@configclass
class SitSiteSoonEnvCfg(SitSiteEnvCfg):
    """Task ``Scorbi-Sit-Site-Soon``: Sit-Site, and the walk's stance pays from the first step it stands, most in the first second.

    The website gives the legs to the walk once the robot has stood for 0.3 s. `sit_a` is up in 0.1 s and takes up
    to 4 s more to straighten its legs.
    """

    def __post_init__(self):
        super().__post_init__()
        self.rewards.stance_soon = RewTerm(func=stance_soon, weight=3.0, params={"asset_cfg": LEGS})


# ── a sit with all four legs folded alike, feet on the floor (research 0091) ──
# The website's scripted sit, which the owner knows: the body straight down onto its belly and each foot 45 mm further
# out than in the stance. With the body at 37 mm that is this pose (`sit_pose.py` in research 0091); straight down
# without stepping out is past the knee's and the hip's limits.
SIT_POSE = {"hip_turn": 0.0, "hip_lift": 1.21, "knee": 2.13}  # rad, the same for every leg


def sat_tidy(env, asset_cfg: SceneEntityCfg, slack: float = 1.0, pose: dict | None = None) -> torch.Tensor:
    """Told to sit: 1 with every leg joint at `SIT_POSE`, less in a straight line with the mean distance [rad], 0 at `slack`; counted by how upright the body is.

    `Scorbi-Sit` pays for a low, upright body and motors at rest, and for nothing about the legs: `sit_a` sits with
    one leg in the air and no two legs alike. A straight line, not a bell: it must pull from 0.7 rad away.
    """
    q = torch.nan_to_num(env.scene[asset_cfg.name].data.joint_pos.torch[:, asset_cfg.joint_ids], nan=0.0)
    want = torch.tensor([(pose or SIT_POSE)[j.split("_", 1)[1]] for j in LEG_JOINTS], device=q.device)
    return (1.0 - (q - want).abs().mean(dim=1) / slack).clamp(min=0.0) * upness(env).square() * sit(env)


@configclass
class SitTidyEnvCfg(SitEnvCfg):
    """Task ``Scorbi-Sit-Tidy``: Sit, and told to sit 3 a second more for the legs folded as the website's scripted sit folds them."""

    def __post_init__(self):
        super().__post_init__()
        self.rewards.sat_tidy = RewTerm(func=sat_tidy, weight=3.0, params={"asset_cfg": LEGS})


# ── the tidy sit, fitted to where the belly rests, and paid for being close (research 0093) ──
SIT_POSE_RESTING = {"hip_turn": 0.0, "hip_lift": 1.12, "knee": 2.10}  # rad: `SIT_POSE` with the body at 42 mm, where `sit_tidy_a` rests


def sat_close(env, asset_cfg: SceneEntityCfg, pose: dict, width: float = 0.05) -> torch.Tensor:
    """Told to sit: exp(-(mean square distance of the leg joints from `pose`) / `width`) [rad^2], counted by how upright the body is.

    `sat_tidy`'s straight line brought `sit_tidy_a` to 0.19 rad from its pose on average and left it there, one leg
    0.57 rad off: the last tenths of a radian paid too little. This pays 0.24 there, 0.82 at 0.1 rad and 0.95 at 0.05.
    """
    q = torch.nan_to_num(env.scene[asset_cfg.name].data.joint_pos.torch[:, asset_cfg.joint_ids], nan=0.0)
    want = torch.tensor([pose[j.split("_", 1)[1]] for j in LEG_JOINTS], device=q.device)
    return torch.exp(-(q - want).square().mean(dim=1) / width) * upness(env).square() * sit(env)


@configclass
class SitTidyCloseEnvCfg(SitTidyEnvCfg):
    """Task ``Scorbi-Sit-Tidy-Close``: Sit-Tidy with the pose fitted to a body at 42 mm, and 3 a second more for being close to it."""

    def __post_init__(self):
        super().__post_init__()
        self.rewards.sat_tidy.params["pose"] = SIT_POSE_RESTING
        self.rewards.sat_close = RewTerm(func=sat_close, weight=3.0, params={"asset_cfg": LEGS, "pose": SIT_POSE_RESTING})



# ── something in the claw (research 0107) ─────────────────────────────────
CLAW_STOPS = (-0.38, 0.15)  # rad: shut, to as far open as the widest box (30 mm) holds it. The website's block holds it at -0.05, its pen at -0.31.
HELD_SHARE = 0.7  # of the tries have something in the claw
HELD_MASS = 0.05  # kg: the heaviest item of grab.ITEMS


class HeldClawAction(LetLieJointPositionAction):
    """In `share` of the tries something is in the claw: its target is never further shut than an angle drawn for the try.

    The live sit read the claw's angle and had only seen it shut. On the website the block holds the claw at -0.05 rad,
    and reading that, the stand folded the legs (research 0102). An item is not simulated here: the claw is stopped
    where an item would stop it, so the policy reads a claw that does not go where it is sent. What is left out is
    the torque of the squeeze, which the real claw's servo pays and this one does not.
    """

    cfg: "HeldClawActionCfg"

    def __init__(self, cfg, env):
        super().__init__(cfg, env)
        self._claw = list(self._joint_names).index("claw")
        self.stop = torch.full((self.num_envs,), -math.inf, device=self.device)
        """The angle each robot's claw is stopped at [rad]; -inf with nothing in it."""

    def process_actions(self, actions: torch.Tensor):
        super().process_actions(actions)
        sent = self._processed_actions
        sent[:, self._claw] = torch.maximum(sent[:, self._claw], self.stop)
        self._last[:, self._claw] = sent[:, self._claw]

    def reset(self, env_ids=None) -> None:
        super().reset(env_ids)
        ids = slice(None) if env_ids is None else env_ids
        n = len(self.stop[ids])
        low, high = self.cfg.stops
        stop = low + (high - low) * torch.rand(n, device=self.device)
        held = torch.rand(n, device=self.device) < self.cfg.share
        self.stop[ids] = torch.where(held, stop, torch.full_like(stop, -math.inf))


def in_stance_but_claw_if_told(env, asset_cfg: SceneEntityCfg, width: float = 0.5) -> torch.Tensor:
    """`in_stance_if_told` over the legs and the arm: a claw around an item cannot be at the stance's shut."""
    q = torch.nan_to_num(env.scene[asset_cfg.name].data.joint_pos.torch[:, asset_cfg.joint_ids], nan=0.0)
    stance = torch.tensor([STAND[j] for j in JOINTS if j != "claw"], device=q.device)
    return torch.exp(-(q - stance).square().sum(dim=1) / width) * standing(env) * (1.0 - sit(env))


@configclass
class HeldClawActionCfg(LetLieJointPositionActionCfg):
    class_type: type = HeldClawAction
    share: float = HELD_SHARE
    stops: tuple[float, float] = CLAW_STOPS


@configclass
class SitTidyCloseHeldEnvCfg(SitTidyCloseEnvCfg):
    """Task ``Scorbi-Sit-Tidy-Close-Held``: Sit-Tidy-Close, the live sit's task, with something in the claw in 7 tries of 10.

    The claw is stopped at an angle between shut and 0.15 rad, the finger carries up to 50 g more, and the stance a
    stand is paid for is the legs' and the arm's: a claw around an item cannot be at the stance's shut.
    """

    def __post_init__(self):
        super().__post_init__()
        old = self.actions.joint_pos
        self.actions.joint_pos = HeldClawActionCfg(**{k: getattr(old, k) for k in ("asset_name", "joint_names", "preserve_order", "scale", "use_default_offset", "offset", "smoothing", "max_rate", "hold_s")})
        self.rewards.in_stance = RewTerm(func=in_stance_but_claw_if_told, weight=3.0, params={"asset_cfg": LEGS_AND_ARM})
        self.events.item_in_claw = EventTerm(
            func=base_mdp.randomize_rigid_body_mass,
            mode="startup",
            params={"asset_cfg": SceneEntityCfg("robot", body_names="finger"), "mass_distribution_params": (0.0, HELD_MASS), "operation": "add", "distribution": "uniform", "min_mass": 1e-6},
        )
