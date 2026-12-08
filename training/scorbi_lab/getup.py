"""Get up, version 0: can this body right itself at all?

The robot is dropped from 0.13 to 0.19 m turned any way, with its joints anywhere within 0.5 rad of the
stance, lands on its back, its side, its face or its feet, and has the rest of a 6 s try to be standing.
One network drives all 15 joints: the arm can push. Nothing ends a try but its time: a body on the floor
is where this task starts.

What this version leaves out, each of which can make its answer too kind:
  - The model's parts do not collide with each other (robot.py), so a leg can pass through the body or
    the arm on the way round. The recorded tries must be checked for it before any get-up is believed.
  - The floor is flat and hard, friction 1.0.
  - The servos are the walk's: the model's limit of 1.18 N m, three times the rated torque.

The walk's speed command is still in the task and still drawn, so train.py runs unchanged. Nothing reads it.
"""

import math

import torch

import isaaclab_tasks.core.velocity.mdp as mdp
from isaaclab.managers import EventTermCfg as EventTerm
from isaaclab.managers import ObservationGroupCfg as ObsGroup
from isaaclab.managers import ObservationTermCfg as ObsTerm
from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.managers import TerminationTermCfg as DoneTerm
from isaaclab.utils import configclass
from isaaclab_newton.sim.schemas import NewtonArticulationCfg
from isaaclab.utils.noise import UniformNoiseCfg as Unoise

from .env_cfg import ScorbiFlatEnvCfg
from .grab import ALL_JOINTS, SteadyJointPositionAction, SteadyJointPositionActionCfg, all_torque, over_rated, targets_beyond_range
from .ladder import action_rate, leg_speed_over
from .rewards import blow_up
from .robot import JOINTS, STAND, STAND_HEIGHT

UP = math.cos(math.radians(15.0))  # the body's up within 15 degrees of the world's
TALL = 0.85  # share of the standing height that counts as standing: 62 mm


def upness(env) -> torch.Tensor:
    """1 with the body's up along the world's, 0.5 on its side, 0 on its back."""
    g = torch.nan_to_num(env.scene["robot"].data.projected_gravity_b.torch, nan=0.0)
    return (0.5 - 0.5 * g[:, 2]).clamp(0.0, 1.0)


def base_height(env) -> torch.Tensor:
    """The body's origin over the floor [m]."""
    return torch.nan_to_num(env.scene["robot"].data.root_link_pos_w.torch[:, 2] - env.scene.env_origins[:, 2], nan=0.0)


def upright(env) -> torch.Tensor:
    """`upness`, squared: on its side pays a quarter of what on its feet pays."""
    return upness(env).square()


def risen(env, stand_height: float = STAND_HEIGHT) -> torch.Tensor:
    """The body's height as a share of the standing height, up to 1, counted by how upright it is: a body held high on its side earns little."""
    return (base_height(env) / stand_height).clamp(0.0, 1.0) * upness(env).square()


def standing(env) -> torch.Tensor:
    """True for a body within 15 degrees of upright and at 85% of the standing height or more."""
    g = torch.nan_to_num(env.scene["robot"].data.projected_gravity_b.torch, nan=0.0)
    return (-g[:, 2] > UP) & (base_height(env) > TALL * STAND_HEIGHT)


def in_stance(env, asset_cfg: SceneEntityCfg, width: float = 0.5) -> torch.Tensor:
    """While standing: how near the 15 joints are to the stance, 1 at the stance, exp(-(sum of squares)/width) [rad^2]."""
    q = torch.nan_to_num(env.scene[asset_cfg.name].data.joint_pos.torch[:, asset_cfg.joint_ids], nan=0.0)
    stance = torch.tensor([STAND[j] for j in JOINTS], device=q.device)
    return torch.exp(-(q - stance).square().sum(dim=1) / width) * standing(env)


def moving_while_standing(env, asset_cfg: SceneEntityCfg) -> torch.Tensor:
    """While standing: the 15 joints' speeds, squared and summed [rad^2/s^2]. Standing is the end of a get-up, not a pose passed through."""
    v = torch.nan_to_num(env.scene[asset_cfg.name].data.joint_vel.torch[:, asset_cfg.joint_ids], nan=0.0)
    return v.square().sum(dim=1) * standing(env)


# target = stance + scale x action, held inside each joint's range and low-passed as the grab's (research 0051).
# The legs' scale is 1: a get-up uses a leg's whole range, the walk a quarter of a radian of it.
TARGETS = dict(
    asset_name="robot", joint_names=JOINTS, preserve_order=True,
    scale={"(fl|fr|rl|rr)_.*": 1.0, "arm_.*": 1.0, "claw": 0.7},
    use_default_offset=False, offset=dict(STAND),
)


@configclass
class GetUpActionsCfg:
    joint_pos = SteadyJointPositionActionCfg(**TARGETS, smoothing=0.3)


@configclass
class GetUpObservationsCfg:
    @configclass
    class PolicyCfg(ObsGroup):
        """What the real robot can measure: 51 numbers."""

        base_ang_vel = ObsTerm(func=mdp.base_ang_vel, noise=Unoise(n_min=-0.2, n_max=0.2))
        projected_gravity = ObsTerm(func=mdp.projected_gravity, noise=Unoise(n_min=-0.05, n_max=0.05))
        joint_pos = ObsTerm(func=mdp.joint_pos_rel, noise=Unoise(n_min=-0.01, n_max=0.01))
        joint_vel = ObsTerm(func=mdp.joint_vel_rel, noise=Unoise(n_min=-0.5, n_max=0.5))
        actions = ObsTerm(func=mdp.last_action)

        def __post_init__(self):
            self.enable_corruption = True
            self.concatenate_terms = True

    @configclass
    class CriticCfg(ObsGroup):
        base_lin_vel = ObsTerm(func=mdp.base_lin_vel)
        base_ang_vel = ObsTerm(func=mdp.base_ang_vel)
        projected_gravity = ObsTerm(func=mdp.projected_gravity)
        joint_pos = ObsTerm(func=mdp.joint_pos_rel)
        joint_vel = ObsTerm(func=mdp.joint_vel_rel)
        actions = ObsTerm(func=mdp.last_action)
        base_height = ObsTerm(func=mdp.base_pos_z)

        def __post_init__(self):
            self.enable_corruption = False
            self.concatenate_terms = True

    policy: PolicyCfg = PolicyCfg()
    critic: CriticCfg = CriticCfg()


@configclass
class GetUpRewardsCfg:
    """Per second: 2 for upright, 3 more for the body at its standing height while upright, 3 more in the stance while standing."""

    upright = RewTerm(func=upright, weight=2.0)
    risen = RewTerm(func=risen, weight=3.0)
    in_stance = RewTerm(func=in_stance, weight=3.0, params={"asset_cfg": ALL_JOINTS})
    # Fifteen joints at 2 rad/s cost 0.12 a second, at the 5 rad/s of an untrained policy's noise 0.75: standing pays 8.
    # At ten times this weight an untrained policy's standing cost what it paid (the first 6-update check), which is
    # how the grab's price on motion stopped the pick-up (research 0055).
    moving_while_standing = RewTerm(func=moving_while_standing, weight=-0.002, params={"asset_cfg": ALL_JOINTS})
    action_rate = RewTerm(func=action_rate, weight=-0.01)
    torque = RewTerm(func=all_torque, weight=-0.02)
    joint_speed_over = RewTerm(func=leg_speed_over, weight=-0.1, params={"asset_cfg": ALL_JOINTS})
    beyond_range = RewTerm(func=targets_beyond_range, weight=-0.2)


@configclass
class GetUpTerminationsCfg:
    time_out = DoneTerm(func=mdp.time_out, time_out=True)
    blow_up = DoneTerm(func=blow_up)


@configclass
class GetUpEventsCfg:
    # Dropped from 60 to 120 mm over the standing height, turned any way.
    reset_base = EventTerm(
        func=mdp.reset_root_state_uniform,
        mode="reset",
        params={
            "pose_range": {"z": (0.06, 0.12), "roll": (-math.pi, math.pi), "pitch": (-math.pi, math.pi), "yaw": (-math.pi, math.pi)},
            "velocity_range": {},
        },
    )
    reset_robot_joints = EventTerm(func=mdp.reset_joints_by_offset, mode="reset", params={"position_range": (-0.5, 0.5), "velocity_range": (0.0, 0.0)})


@configclass
class GetUpEnvCfg(ScorbiFlatEnvCfg):
    """Task ``Scorbi-GetUp``: dropped on a flat floor turned any way, be standing in the stance."""

    observations: GetUpObservationsCfg = GetUpObservationsCfg()
    actions: GetUpActionsCfg = GetUpActionsCfg()
    rewards: GetUpRewardsCfg = GetUpRewardsCfg()
    terminations: GetUpTerminationsCfg = GetUpTerminationsCfg()
    events: GetUpEventsCfg = GetUpEventsCfg()

    def __post_init__(self):
        super().__post_init__()
        self.episode_length_s = 6.0


# ── let go clear of the floor, and lying before the policy has it (research 0062) ──
LIE = 1.0  # s: the motors hold the pose the robot was let go in for this long, whatever the policy asks


class LetLieJointPositionAction(SteadyJointPositionAction):
    """For the first `hold_s` of a try the targets are the joint angles the robot was let go with, whatever is asked.

    `getup_a` turned itself over while it fell and never lay (research 0061): the policy had the motors from the
    first step. Here the robot falls and comes to rest as a stiff body, and the policy gets a robot that lies.
    """

    cfg: "LetLieJointPositionActionCfg"

    def __init__(self, cfg, env):
        super().__init__(cfg, env)
        self._pose = torch.zeros_like(self._lowest)

    def process_actions(self, actions: torch.Tensor):
        fresh = self._fresh.clone()
        super().process_actions(actions)
        now = torch.nan_to_num(self._asset.data.joint_pos.torch[:, self._joint_ids], nan=0.0)
        self._pose = torch.where(fresh[:, None], torch.clamp(now, self._lowest, self._highest), self._pose)
        holding = self._env.episode_length_buf < round(self.cfg.hold_s / self._env.step_dt)
        self._processed_actions = torch.where(holding[:, None], self._pose, self._processed_actions)
        self.change = torch.where(holding[:, None], torch.zeros_like(self.change), self.change)
        self._last = self._processed_actions.clone()  # the policy's first target starts from the held pose


@configclass
class LetLieJointPositionActionCfg(SteadyJointPositionActionCfg):
    class_type: type = LetLieJointPositionAction
    hold_s: float = LIE


@configclass
class GetUpLieActionsCfg:
    joint_pos = LetLieJointPositionActionCfg(**TARGETS, smoothing=0.3)


@configclass
class GetUpLieEventsCfg(GetUpEventsCfg):
    # Let go 160 to 200 mm over the standing height: a robot turned over reaches 190 mm under its body's origin
    # with its arm, and 12 of 64 recorded tries of `getup_a` started with a part in the floor (research 0061).
    reset_base = EventTerm(
        func=mdp.reset_root_state_uniform,
        mode="reset",
        params={
            "pose_range": {"z": (0.16, 0.20), "roll": (-math.pi, math.pi), "pitch": (-math.pi, math.pi), "yaw": (-math.pi, math.pi)},
            "velocity_range": {},
        },
    )


@configclass
class GetUpLieEnvCfg(GetUpEnvCfg):
    """Task ``Scorbi-GetUp-Lie``: let go clear of the floor turned any way, lies for 1 s with its motors holding its pose, then 6 s to be standing."""

    actions: GetUpLieActionsCfg = GetUpLieActionsCfg()
    events: GetUpLieEventsCfg = GetUpLieEventsCfg()

    def __post_init__(self):
        super().__post_init__()
        self.episode_length_s = LIE + 6.0


# ── the same within what the servo is rated for (research 0063) ───────────
@configclass
class GetUpRatedRewardsCfg(GetUpRewardsCfg):
    # A motor at the model's limit (1.18 N m) is 0.82 over the rated 0.36: 3.4 a second each. `getup_lie_a` turns over
    # in a third of a second with every robot's legs at the limit at some moment; twelve legs there for that long cost 4.
    # Standing pays 8 a second and takes about a tenth of the limit.
    over_rated = RewTerm(func=over_rated, weight=-5.0, params={"asset_cfg": ALL_JOINTS})


@configclass
class GetUpLieRatedEnvCfg(GetUpLieEnvCfg):
    """Task ``Scorbi-GetUp-Lie-Rated``: GetUp-Lie, and a cost on every motor's torque over the servo's rated 0.36 N m."""

    rewards: GetUpRatedRewardsCfg = GetUpRatedRewardsCfg()


# ── the robot's parts collide with each other (research 0065) ─────────────
@configclass
class GetUpLieRatedSelfEnvCfg(GetUpLieRatedEnvCfg):
    """Task ``Scorbi-GetUp-Lie-Rated-Self``: GetUp-Lie-Rated with the robot's own parts colliding with each other.

    Every task before this has them pass through each other (robot.py). A get-up swings legs past the body and the
    arm, so it is the first skill for which that matters.
    """

    def __post_init__(self):
        super().__post_init__()
        self.scene.robot = self.scene.robot.replace(spawn=self.scene.robot.spawn.replace(articulation_props=NewtonArticulationCfg(self_collision_enabled=True)))
