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
from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.utils import configclass

from .grab import GrabRoundBlindReachEnvCfg, GrabSiteBlindReachEnvCfg
from .production import scale_motor_strength
from .rough import RemoteRest2SiteCrawl2CalmExactEnvCfg
from .sit import SitTidyCloseHeldEnvCfg

GYRO_OFF = 0.1  # rad/s: a cheap gyro's bias after a still start, on each axis
TILT_OFF = 0.03  # of gravity's length, on the two level axes: an IMU glued in 1.7 degrees out of true
LATE_SHARE = 0.5  # of the tries read the joints late
LATE_STEPS = (1, 1)  # control steps (0.02 s each) a late try's readings are old, least and most: one, as 0107 to 0114 trained and tested
LATE_MOST = 8  # the oldest reading kept: 0.16 s


def _sensing(env) -> dict:
    store = env.__dict__.get("_scorbi_sensing")
    if store is None:
        store = {
            "gyro": torch.zeros(env.num_envs, 3, device=env.device),
            "tilt": torch.zeros(env.num_envs, 3, device=env.device),
            "late": torch.zeros(env.num_envs, dtype=torch.bool, device=env.device),
            "late_steps": torch.zeros(env.num_envs, dtype=torch.long, device=env.device),
        }
        env.__dict__["_scorbi_sensing"] = store
    return store


def reset_sensing(env, env_ids: torch.Tensor, gyro_off: float = GYRO_OFF, tilt_off: float = TILT_OFF, late_share: float = LATE_SHARE, late_steps: tuple = LATE_STEPS) -> None:
    """Each try: how far off the gyro and the tilt read, whether the joints are read late, and by how many control steps (research 0115)."""
    store = _sensing(env)
    if not isinstance(env_ids, torch.Tensor):
        env_ids = torch.arange(env.num_envs, device=env.device)[env_ids]
    n = len(env_ids)
    store["gyro"][env_ids] = (2.0 * torch.rand(n, 3, device=env.device) - 1.0) * gyro_off
    store["tilt"][env_ids, :2] = (2.0 * torch.rand(n, 2, device=env.device) - 1.0) * tilt_off
    late = torch.rand(n, device=env.device) < late_share
    lo, hi = int(late_steps[0]), int(late_steps[1])
    assert 0 <= lo <= hi <= LATE_MOST, f"late_steps {late_steps}: 0 to {LATE_MOST}"
    steps = torch.full((n,), lo, dtype=torch.long, device=env.device)
    if hi > lo:  # drawn only when there is something to draw, so that (1, 1) uses the random numbers 0113 and 0114 used
        steps = torch.randint(lo, hi + 1, (n,), device=env.device)
    store["late_steps"][env_ids] = torch.where(late, steps, torch.zeros_like(steps))
    store["late"][env_ids] = store["late_steps"][env_ids] > 0


def base_ang_vel_off(env) -> torch.Tensor:
    return mdp.base_ang_vel(env) + _sensing(env)["gyro"]


def projected_gravity_off(env) -> torch.Tensor:
    return mdp.projected_gravity(env) + _sensing(env)["tilt"]


def _steps_old(env, key: str, now: torch.Tensor, steps: torch.Tensor) -> torch.Tensor:
    """`now` as it was `steps` control steps ago, robot by robot; after a reset there is nothing older, and it is `now`."""
    store = env.__dict__.setdefault("_scorbi_late", {})
    step, kept = int(env.common_step_counter), store.get(key)
    if kept is None:
        kept = {"step": step, "past": now[:, None, :].repeat(1, LATE_MOST + 1, 1)}  # past[:, k] is the reading of k steps ago
    elif kept["step"] != step:  # asked twice in one step, it answers the same
        kept = {"step": step, "past": torch.cat([now[:, None, :], kept["past"][:, :-1]], dim=1)}
    store[key] = kept
    length = getattr(env, "episode_length_buf", None)
    if length is not None:
        fresh = length == 0
        kept["past"][fresh] = now[fresh][:, None, :]
    return kept["past"][torch.arange(now.shape[0], device=now.device), steps.clamp(max=LATE_MOST)]


def joint_pos_late(env) -> torch.Tensor:
    return _steps_old(env, "late_joint_pos", mdp.joint_pos_rel(env).clone(), _sensing(env)["late_steps"])


def joint_vel_late(env) -> torch.Tensor:
    return _steps_old(env, "late_joint_vel", mdp.joint_vel_rel(env).clone(), _sensing(env)["late_steps"])


def set_late(env_cfg, late: str | None) -> None:
    """For the tests: `--late 1.0/5` has every robot read its joints five control steps (0.1 s) late; `0.5/1` is the tasks' own."""
    if not late:
        return
    share, steps = late.split("/")
    env_cfg.events.sensing.params = {**(env_cfg.events.sensing.params or {}), "late_share": float(share), "late_steps": (int(steps), int(steps))}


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


# ── joint readings up to 0.1 s late (research 0115) ───────────────────────
LATE_TRAINED = (0, 5)  # control steps: 0 to 0.1 s, drawn for each try


def late_readings(cfg, steps: tuple = LATE_TRAINED) -> None:
    """Every try reads its joints `steps` control steps late, drawn evenly: none to five where the -Real tasks have none or one."""
    cfg.events.sensing.params = {**(cfg.events.sensing.params or {}), "late_share": 1.0, "late_steps": steps}


@configclass
class GrabSiteBlindReachLateEnvCfg(GrabSiteBlindReachRealEnvCfg):
    """Task ``Scorbi-Grab-Site-Blind-Reach-Late``: Grab-Site-Blind-Reach-Real with joint readings 0 to 5 control steps (0 to 0.1 s) late.

    A servo bus that is asked for one servo's position at a time answers 15 servos in about 0.1 s (the owner's
    bring-up logs: about 7 ms a read). Asked for all at once it answers within a step. Which the built robot does is not known.
    """

    def __post_init__(self):
        super().__post_init__()
        late_readings(self)


@configclass
class SitTidyCloseHeldLateEnvCfg(SitTidyCloseHeldRealEnvCfg):
    """Task ``Scorbi-Sit-Tidy-Close-Held-Late``: Sit-Tidy-Close-Held-Real with joint readings 0 to 5 control steps late."""

    def __post_init__(self):
        super().__post_init__()
        late_readings(self)


@configclass
class WalkLateEnvCfg(WalkRealEnvCfg):
    """Task ``...-Calm-Exact-Late``: the walk's -Real task with joint readings 0 to 5 control steps late."""

    def __post_init__(self):
        super().__post_init__()
        late_readings(self)


# ── round items on a robot that is not the model (research 0116) ──────────
@configclass
class GrabRoundBlindReachRealEnvCfg(GrabRoundBlindReachEnvCfg):
    """Task ``Scorbi-Grab-Round-Blind-Reach-Real``: Grab-Round-Blind-Reach on the robots of Grab-Site-Blind-Reach-Real."""

    def __post_init__(self):
        super().__post_init__()
        off_model_robot(self)


# ── round items with late readings (research 0119) ────────────────────────
@configclass
class GrabRoundBlindReachLateEnvCfg(GrabRoundBlindReachRealEnvCfg):
    """Task ``Scorbi-Grab-Round-Blind-Reach-Late``: Grab-Round-Blind-Reach-Real with joint readings 0 to 5 control steps late."""

    def __post_init__(self):
        super().__post_init__()
        late_readings(self)


# ── a late walk with more of its commands a crawl (research 0122) ─────────
@configclass
class WalkLateCrawlEnvCfg(WalkLateEnvCfg):
    """Task ``...-Calm-Exact-Late-Crawl``: the walk's -Late task with 50 commands in 100 a crawl, not 20.

    Trained with readings up to 0.1 s late, the walk follows its commands late and loses a fifth of the slow ones
    on the model robot at every checkpoint (research 0121, 0123).
    """

    def __post_init__(self):
        super().__post_init__()
        self.commands.base_velocity.rel_crawl_envs = 0.5


# ── a stand that does not creep (research 0129) ───────────────────────────
def creep_at_rest(env, command_name: str = "base_velocity", asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"), seconds: float = 1.0, full: float = 0.01) -> torch.Tensor:
    """Told to stand: how fast the body creeps over the floor, 1 at `full` m/s or more.

    The speed is a running mean of the body's planar velocity over about `seconds`, started at zero when the stand is
    asked for: a body that sways in place costs little, one that walks away costs.

    Built on a wrong reading (research 0129): the late walks do not creep. Their failed stands are a body under
    the test's height line of 60.9 mm by about a millimetre, and none ends more than 26 mm from where it stood.
    Both walks trained with this term crouch 9 mm lower and lose the fast walk (research 0130). Kept so that
    those two runs can be replayed; not for new runs.
    """
    told = env.command_manager.get_command(command_name).abs().sum(dim=1) < 1e-6
    v = torch.nan_to_num(env.scene[asset_cfg.name].data.root_lin_vel_b.torch[:, :2], nan=0.0)
    if not hasattr(env, "_creep"):
        env._creep = torch.zeros_like(v)
    env._creep[(env.episode_length_buf <= 1) | ~told] = 0.0
    env._creep += env.step_dt / seconds * (v - env._creep)
    return (env._creep.norm(dim=1) / full).clamp(max=1.0) * told


@configclass
class WalkLateCrawlStillEnvCfg(WalkLateCrawlEnvCfg):
    """Task ``...-Calm-Exact-Late-Crawl-Still``: -Late-Crawl, and told to stand a creep of 0.01 m/s or more costs 2 a second."""

    def __post_init__(self):
        super().__post_init__()
        self.rewards.creep_at_rest = RewTerm(func=creep_at_rest, weight=-2.0)


# ── readings up to 0.16 s late (research 0131) ────────────────────────────
@configclass
class WalkLate8CrawlEnvCfg(WalkLateCrawlEnvCfg):
    """Task ``...-Calm-Exact-Late8-Crawl``: -Late-Crawl with joint readings 0 to 8 control steps (0 to 0.16 s) late."""

    def __post_init__(self):
        super().__post_init__()
        late_readings(self, (0, LATE_MOST))


@configclass
class GrabSiteBlindReachLate8EnvCfg(GrabSiteBlindReachLateEnvCfg):
    """Task ``Scorbi-Grab-Site-Blind-Reach-Late8``: Grab-Site-Blind-Reach-Late with joint readings 0 to 8 control steps late."""

    def __post_init__(self):
        super().__post_init__()
        late_readings(self, (0, LATE_MOST))
