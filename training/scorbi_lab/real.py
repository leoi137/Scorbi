"""The kept walk, trained for a robot that is not the model (research 0107).

Walk C (`rough.RemoteRest2SiteCrawl2CalmExactEnvCfg`) already trains with the eight disturbance groups of
production.py. The robot being built differs from the model in three more ways that the groups do not reach,
and each is one task here, so that a run changes one thing:

  motors    a hobby servo under load is weaker and slower than its data sheet. Gain 0.6 to 1.25 of the model's
            (was 0.75 to 1.25), damping 0.75 to 1.6 (was to 1.25), torque limit 0.6 to 1.2 (was 0.8 to 1.2).
            The damping is what limits a servo's speed in this model: MuJoCo has no speed limit on an actuator,
            and at 0.17 N m s/rad the damping eats the whole 1.18 N m at 6.9 rad/s. At 1.6 times that, 4.3 rad/s.
  heavy     the build is heavier than the model: 50 g lighter to 350 g heavier (was to 150 g): 1.20 to 1.60 kg.
  sensing   what the policy reads is a little wrong and a little late, the same way for a whole try:
            the gyro is off by up to 0.1 rad/s on each axis, the tilt by up to 0.03 (1.7 degrees), and in half
            the tries the joint angles and speeds are one control step (0.02 s) old, as a servo bus answers.

`Scorbi-Velocity-Flat-Remote-Rest2-Site-Crawl2-Calm-Exact-Real` has all three. It is also the world the
tolerance test runs in (evaluate.py --as_trained): the nominal robot of every other test is the one robot
that will not be built.

The policy's inputs are the same 51 numbers in the same order, so a kept walk carries over whole.
"""

import torch

import isaaclab_tasks.core.velocity.mdp as mdp

from isaaclab.managers import EventTermCfg as EventTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

from .grab import GrabSiteBlindReachEnvCfg
from .production import scale_motor_strength
from .rough import RemoteRest2SiteCrawl2CalmExactEnvCfg, _one_step_old
from .sit import SitTidyCloseHeldEnvCfg

GYRO_OFF = 0.1  # rad/s: a cheap gyro's bias after a still start, on each axis
TILT_OFF = 0.03  # of gravity's length, on the two level axes: an IMU glued in 1.7 degrees out of true
LATE_SHARE = 0.5  # of the tries read the joints one control step late


def _sensing(env) -> dict:
    store = env.__dict__.get("_scorbi_sensing")
    if store is None:
        store = {
            "gyro": torch.zeros(env.num_envs, 3, device=env.device),
            "tilt": torch.zeros(env.num_envs, 3, device=env.device),
            "late": torch.zeros(env.num_envs, dtype=torch.bool, device=env.device),
        }
        env.__dict__["_scorbi_sensing"] = store
    return store


def reset_sensing(env, env_ids: torch.Tensor, gyro_off: float = GYRO_OFF, tilt_off: float = TILT_OFF, late_share: float = LATE_SHARE) -> None:
    """Each try: how far off the gyro and the tilt read, and whether the joints are read one control step late."""
    store = _sensing(env)
    if not isinstance(env_ids, torch.Tensor):
        env_ids = torch.arange(env.num_envs, device=env.device)[env_ids]
    n = len(env_ids)
    store["gyro"][env_ids] = (2.0 * torch.rand(n, 3, device=env.device) - 1.0) * gyro_off
    store["tilt"][env_ids, :2] = (2.0 * torch.rand(n, 2, device=env.device) - 1.0) * tilt_off
    store["late"][env_ids] = torch.rand(n, device=env.device) < late_share


def base_ang_vel_off(env) -> torch.Tensor:
    return mdp.base_ang_vel(env) + _sensing(env)["gyro"]


def projected_gravity_off(env) -> torch.Tensor:
    return mdp.projected_gravity(env) + _sensing(env)["tilt"]


def joint_pos_late(env) -> torch.Tensor:
    now = mdp.joint_pos_rel(env).clone()
    return torch.where(_sensing(env)["late"][:, None], _one_step_old(env, "late_joint_pos", now), now)


def joint_vel_late(env) -> torch.Tensor:
    now = mdp.joint_vel_rel(env).clone()
    return torch.where(_sensing(env)["late"][:, None], _one_step_old(env, "late_joint_vel", now), now)


def weak_motors(cfg) -> None:
    cfg.events.motor_gains.params["stiffness_distribution_params"] = (0.6, 1.25)
    cfg.events.motor_gains.params["damping_distribution_params"] = (0.75, 1.6)
    cfg.events.motor_strength.params["scale"] = (0.6, 1.2)


def heavy(cfg) -> None:
    cfg.events.added_mass.params["mass_distribution_params"] = (-0.05, 0.35)


def wrong_sensing(cfg) -> None:
    """The policy's own readings only: the critic still gets the truth."""
    policy = cfg.observations.policy
    policy.base_ang_vel.func = base_ang_vel_off
    policy.projected_gravity.func = projected_gravity_off
    policy.joint_pos.func = joint_pos_late
    policy.joint_vel.func = joint_vel_late
    cfg.events.sensing = EventTerm(func=reset_sensing, mode="reset")


@configclass
class WalkMotorsEnvCfg(RemoteRest2SiteCrawl2CalmExactEnvCfg):
    """Task ``...-Calm-Exact-Motors``: walk C's task with servos down to 0.6 of the model's gain and torque and up to 1.6 of its damping."""

    def __post_init__(self):
        super().__post_init__()
        weak_motors(self)


@configclass
class WalkHeavyEnvCfg(RemoteRest2SiteCrawl2CalmExactEnvCfg):
    """Task ``...-Calm-Exact-Heavy``: walk C's task with a body up to 350 g heavier than the model's."""

    def __post_init__(self):
        super().__post_init__()
        heavy(self)


@configclass
class WalkSensingEnvCfg(RemoteRest2SiteCrawl2CalmExactEnvCfg):
    """Task ``...-Calm-Exact-Sensing``: walk C's task with a gyro and a tilt that are off for the whole try, and joint readings one step late in half the tries."""

    def __post_init__(self):
        super().__post_init__()
        wrong_sensing(self)


@configclass
class WalkRealEnvCfg(RemoteRest2SiteCrawl2CalmExactEnvCfg):
    """Task ``...-Calm-Exact-Real``: walk C's task with the three together. Also the world of the tolerance test."""

    def __post_init__(self):
        super().__post_init__()
        weak_motors(self)
        heavy(self)
        wrong_sensing(self)


# ── the grab on a robot that is not the model (research 0113) ─────────────
def off_model_robot(cfg) -> None:
    """The walk's three changes, for a task that has none of production.py's events: every grab until now trained and was tested on the model robot.

    The same ranges as `-Calm-Exact-Real`: a body 50 g lighter to 350 g heavier, servo gain 0.6 to 1.25, damping 0.75 to 1.6
    and torque limit 0.6 to 1.2 of the model's, and the wrong and late readings of `wrong_sensing`. Not here: a delay
    between the policy and the servos (the grab's action term has none), foot grip, zero offsets.
    """
    cfg.events.added_mass = EventTerm(
        func=mdp.randomize_rigid_body_mass, mode="startup",
        params={"asset_cfg": SceneEntityCfg("robot", body_names="base"), "mass_distribution_params": (-0.05, 0.35), "operation": "add", "distribution": "uniform", "min_mass": 1e-6},
    )
    cfg.events.motor_gains = EventTerm(
        func=mdp.randomize_actuator_gains, mode="startup",
        params={"asset_cfg": SceneEntityCfg("robot", joint_names=".*"), "stiffness_distribution_params": (0.6, 1.25), "damping_distribution_params": (0.75, 1.6), "operation": "scale", "distribution": "uniform"},
    )
    cfg.events.motor_strength = EventTerm(func=scale_motor_strength, mode="startup", params={"scale": (0.6, 1.2)})
    wrong_sensing(cfg)


@configclass
class GrabSiteBlindReachRealEnvCfg(GrabSiteBlindReachEnvCfg):
    """Task ``Scorbi-Grab-Site-Blind-Reach-Real``: Grab-Site-Blind-Reach on robots that are not the model. Also the world of the grab's tolerance test."""

    def __post_init__(self):
        super().__post_init__()
        off_model_robot(self)


# ── the sit on a robot that is not the model (research 0114) ──────────────
@configclass
class SitTidyCloseHeldRealEnvCfg(SitTidyCloseHeldEnvCfg):
    """Task ``Scorbi-Sit-Tidy-Close-Held-Real``: Sit-Tidy-Close-Held on robots that are not the model. Also the world of the sit's tolerance test."""

    def __post_init__(self):
        super().__post_init__()
        off_model_robot(self)
