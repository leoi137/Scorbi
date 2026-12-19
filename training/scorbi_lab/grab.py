"""The grab, version 0: one network drives all 15 joints, and is told exactly where the item is.

The robot stands on a flat floor, a small item lies ahead of it, and it must bring the claw to the
item, close, and lift it 30 mm. `Scorbi-Grab` answers one question before anything else is built:
can this body do it at all? Sight as a camera gives it (late, noisy, hidden by the arm), the set of
household items, slippery and soft fingertips and the walk's disturbances come after.

Where the item lies comes from tools/reach_scan.py (research 0043): standing level, the claw's
lowest point is 42 mm over the floor. It reaches the floor only with a bow of 10 degrees or more,
or a crouch to 40 mm, and then 0.07 to 0.22 m ahead of the body's origin. The body's front is at 0.07 m.

The walk's speed command is still in the task and still drawn, so train.py and the walk's measured
terms run unchanged. Nothing here reads it: not the policy, not the critic, not the reward.
"""

import math

import torch

import isaaclab.sim as sim_utils
from isaaclab.assets import RigidObjectCfg
from isaaclab.envs.mdp.actions.actions_cfg import JointPositionActionCfg
from isaaclab.envs.mdp.actions.joint_actions import JointPositionAction
from isaaclab.managers import EventTermCfg as EventTerm
from isaaclab.managers import ObservationGroupCfg as ObsGroup
from isaaclab.managers import ObservationTermCfg as ObsTerm
from isaaclab.managers import RewardTermCfg as RewTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.managers import TerminationTermCfg as DoneTerm
from isaaclab.utils import configclass
from isaaclab.utils.math import quat_apply, quat_apply_inverse
from isaaclab.utils.noise import UniformNoiseCfg as Unoise

import isaaclab_tasks.core.velocity.mdp as mdp

from .env_cfg import ScorbiFlatEnvCfg, ScorbiSceneCfg, TerminationsCfg
from .ladder import action_rate, leg_speed_over
from .robot import JOINTS, LEG_JOINTS, MOTOR, STAND, STAND_HEIGHT

GRIP_ON_FOREARM = (0.111, 0.0, -0.00125)
"""The `grip` site of scorpion.xml, between the two fingers near their tips, in the forearm's frame [m]."""
ITEM_SIZE = 0.025  # m: a cube the size of a toy brick
ITEM_MASS = 0.02  # kg
LIFT = 0.03  # m: how far off the floor counts as picked up
CLAW_OPEN = 0.4  # rad: where a zero action puts the claw. The stance holds it shut (-0.38), and a shut claw pushes the item away.

STRICT_NEAR = 0.02  # m: a 25 mm cube pinched between the fingers has its middle about 10 mm from the point between them
STILL = 0.1  # m/s: an item that is held does not move faster than this; one that is juggled or carried at a run does
TIPPED = 0.010  # m: a 25 mm cube tipped onto an edge has its middle 5.2 mm higher, onto a corner 9.2 mm. Over this it is off the floor.
PINCH_TORQUE = 0.3  # share of the claw motor's limit that is a full pinch: 11 N at the finger's middle, 50 times the cube's weight
HOLD_TORQUE = 0.15  # share of the limit: 0.18 N m, half the servo's rated torque. Nothing pays for a harder squeeze.
STICK = 0.05  # m: an item longer than this is a stick (a pen, a pencil), which the claw takes lengthwise
HOLD_FRICTION = 1.5  # the item's friction in Grab-Hold: a soft fingertip. At 0.8 the simulator loses the item from 0.3 N m of squeeze up.

FOREARM = SceneEntityCfg("robot", body_names="forearm")
ALL_JOINTS = SceneEntityCfg("robot", joint_names=JOINTS, preserve_order=True)
CLAW = SceneEntityCfg("robot", joint_names=["claw"])


def grip_pos_w(env, asset_cfg: SceneEntityCfg) -> torch.Tensor:
    """The point between the fingers, in the world [m]."""
    data = env.scene[asset_cfg.name].data
    pos = data.body_link_pos_w.torch[:, asset_cfg.body_ids].reshape(-1, 3)
    quat = data.body_link_quat_w.torch[:, asset_cfg.body_ids].reshape(-1, 4)
    offset = torch.tensor(GRIP_ON_FOREARM, device=pos.device).expand_as(pos)
    return torch.nan_to_num(pos + quat_apply(quat, offset), nan=0.0)


def item_pos_w(env) -> torch.Tensor:
    return torch.nan_to_num(env.scene["item"].data.root_link_pos_w.torch, nan=0.0)


def item_pos_b(env) -> torch.Tensor:
    """Where the item is from the body, in the body's frame [m]: what a camera and the tilt sensor could give."""
    robot = env.scene["robot"].data
    return torch.nan_to_num(quat_apply_inverse(robot.root_link_quat_w.torch, item_pos_w(env) - robot.root_link_pos_w.torch), nan=0.0)


def reset_sight(env, env_ids: torch.Tensor, off_by: float | tuple[float, float, float]) -> None:
    """Each try, the place the item is seen at is off by a fixed amount, up to `off_by` on each axis [m]: a camera a little out of true.

    Three numbers are ahead, to the side and up, in the body's frame.
    """
    if not hasattr(env, "sight_error"):
        env.sight_error = torch.zeros(env.num_envs, 3, device=env.device)
    if not isinstance(env_ids, torch.Tensor):
        env_ids = torch.arange(env.num_envs, device=env.device)[env_ids]
    env.sight_error[env_ids] = (2.0 * torch.rand(len(env_ids), 3, device=env.device) - 1.0) * torch.tensor(off_by, device=env.device)


def item_pos_seen(env) -> torch.Tensor:
    """`item_pos_b` with this try's sight error added. The critic still gets the true place."""
    error = getattr(env, "sight_error", None)
    return item_pos_b(env) if error is None else item_pos_b(env) + error


def grip_to_item(env, asset_cfg: SceneEntityCfg) -> torch.Tensor:
    """From the point between the fingers to the item, in the world [m]. For the critic."""
    return item_pos_w(env) - grip_pos_w(env, asset_cfg)


def item_half(env) -> torch.Tensor | None:
    """Half of each robot's item along its own x, y and z [m], read once from the simulator's model. None where every robot has the one cube."""
    if not hasattr(env, "_item_half"):
        env._item_half = None
        if isinstance(env.cfg.scene.item.spawn, sim_utils.MultiAssetSpawnerCfg):
            import warp as wp

            table = item_table(env.cfg.scene.item.spawn)
            if any(i["shape"] != "box" for i in table):  # the model's scale of a ball or a cylinder is not its half-extents: from the table, by block
                sizes = torch.tensor([i["size_m"] for i in table], device=env.device)
                env._item_half = sizes[item_index(env.num_envs, env.device, len(table))] / 2
            else:
                scale = env.scene["item"]._root_view.get_attribute("shape_scale", env.sim.physics_manager.get_model())
                env._item_half = wp.to_torch(scale).reshape(env.num_envs, -1, 3)[:, 0].clone()
    return env._item_half


def item_rest(env) -> torch.Tensor | float:
    """How high the item's middle is when it rests on the floor [m]."""
    half = item_half(env)
    return ITEM_SIZE / 2 if half is None else half[:, 2]


def item_rise(env) -> torch.Tensor:
    """How far the item is over where it rests on the floor [m]."""
    return item_pos_w(env)[:, 2] - env.scene.env_origins[:, 2] - item_rest(env)


def item_rise_obs(env) -> torch.Tensor:
    return item_rise(env).unsqueeze(1)


def item_vel(env) -> torch.Tensor:
    return torch.nan_to_num(env.scene["item"].data.root_com_vel_w.torch[:, :3], nan=0.0)


def claw_effort(env, asset_cfg: SceneEntityCfg) -> torch.Tensor:
    """How hard the claw's motor is working, as a share of its limit: how the robot feels that it holds something."""
    asset = env.scene[asset_cfg.name]
    return torch.nan_to_num(asset.actuators.applied_effort.torch[:, asset_cfg.joint_ids].reshape(-1, 1) / MOTOR["effort"], nan=0.0)


def reach(env, asset_cfg: SceneEntityCfg, far: float = 0.15, close: float = 0.03) -> torch.Tensor:
    """1 when the item is between the fingers. Half of it falls away over about 0.3 m, half over about 0.06 m.

    The claw starts about 0.2 m from the item. With the close half alone the reward there is under
    0.001 and says nothing about which way to go (the first smoke run: 0.003 a second).
    """
    d = grip_to_item(env, asset_cfg).norm(dim=1)
    return 1.0 - 0.5 * torch.tanh(d / far) - 0.5 * torch.tanh(d / close)


def lifted(env, asset_cfg: SceneEntityCfg, height: float = LIFT, near: float = 0.04) -> torch.Tensor:
    """How far the item is off the floor, as a share of `height` and up to 1, while it is between the fingers.

    An item knocked into the air or carried on the forearm is not between the fingers and earns nothing.
    """
    between = grip_to_item(env, asset_cfg).norm(dim=1) < near
    return (item_rise(env) / height).clamp(0.0, 1.0) * between


def held(env, asset_cfg: SceneEntityCfg, height: float = LIFT, near: float = 0.04, slower_than: float | None = None) -> torch.Tensor:
    """1 while the item is `height` off the floor within `near` of the point between the fingers.

    With `slower_than` the item must also move slower than that [m/s]: the first probe "held" the cube
    by throwing it up and catching it while it stumbled about (research 0044).
    """
    ok = (item_rise(env) >= height) & (grip_to_item(env, asset_cfg).norm(dim=1) < near)
    if slower_than is not None:
        ok &= item_vel(env).norm(dim=1) < slower_than
    return ok.float()


def lifted_clear(env, asset_cfg: SceneEntityCfg, height: float = LIFT, clear: float = TIPPED, near: float = 0.04) -> torch.Tensor:
    """`lifted`, counted from `clear` up: 0 until the item's middle is `clear` over where it rests, 1 at `height`.

    `lifted` paid 1 a second for a cube tipped onto an edge (5 mm of "rise"), as much as reaching,
    and both servo-limited probes stopped there (research 0045).
    """
    between = grip_to_item(env, asset_cfg).norm(dim=1) < near
    return ((item_rise(env) - clear) / (height - clear)).clamp(0.0, 1.0) * between


def squeeze(env, asset_cfg: SceneEntityCfg, claw_cfg: SceneEntityCfg, near: float = STRICT_NEAR, full: float = PINCH_TORQUE, still: float = 1.0, not_open: float | None = None) -> torch.Tensor:
    """How hard the claw's motor pushes shut on something that stops it, as a share of `full` and up to 1.

    Counted only while the item's middle is within `near` of the point between the fingers and the claw
    turns slower than `still` [rad/s]: a claw closing on air also pushes shut, for the tenth of a second it
    takes to get there. Fully shut, the fingers' faces are still 3 mm apart at the tips, so nothing but the item
    stops the claw. (A claw held against its open limit also pushes shut a little: `grab_pinch_a` earned 0.065 a second so.)
    """
    data = env.scene[claw_cfg.name].data
    turning = torch.nan_to_num(data.joint_vel.torch[:, claw_cfg.joint_ids].reshape(-1), nan=0.0).abs()
    pushing_shut = (-claw_effort(env, claw_cfg).reshape(-1) / full).clamp(0.0, 1.0)  # shut is the negative way
    between = grip_to_item(env, asset_cfg).norm(dim=1) < near
    out = pushing_shut * between * (turning < still)
    if not_open is not None:  # a claw held against its open limit is pushed back by the limit, and that is not a squeeze (research 0047)
        angle = data.joint_pos.torch[:, claw_cfg.joint_ids].reshape(-1)
        out = out * (angle < data.joint_pos_limits.torch[:, claw_cfg.joint_ids, 1].reshape(-1) - not_open)
    return out


def targets_beyond_range(env, term: str = "joint_pos") -> torch.Tensor:
    """How far past their joints' ranges the policy asked the targets to go, squared and summed [rad^2].

    A target is held inside the range whatever is asked, so asking for far more costs nothing, and a policy
    that asks for far more cannot be moved off the limit by its own exploring: the three probes of research
    0046 held the claw wide open and the arm at both its limits from half a second in to the end.
    """
    return torch.sum(torch.square(env.action_manager.get_term(term).beyond), dim=1)


def held_still(env, asset_cfg: SceneEntityCfg, height: float = LIFT, near: float = STRICT_NEAR, still: float = STILL) -> torch.Tensor:
    """1 for an item `height` off the floor, within `near` of the point between the fingers and at rest; a half at `still` [m/s].

    `held` with `slower_than` pays all or nothing. Under the noise a policy explores with, an item in the claw is
    seldom slower than 0.1 m/s, and all or nothing then says nothing about which way is stiller (research 0048).
    """
    ok = (item_rise(env) >= height) & (grip_to_item(env, asset_cfg).norm(dim=1) < near)
    return ok.float() / (1.0 + torch.square(item_vel(env).norm(dim=1) / still))


def claw_over(env, claw_cfg: SceneEntityCfg, rated: float = 0.36) -> torch.Tensor:
    """How far over the servo's rated torque the claw's motor pushes, squared [N^2 m^2]. A servo held over it overheats."""
    torque = claw_effort(env, claw_cfg).reshape(-1).abs() * MOTOR["effort"]
    return torch.square((torque - rated).clamp(min=0.0))


def body_moving(env, asset_cfg: SceneEntityCfg, arm: float = 0.15, height: float = LIFT, near: float = 0.04) -> torch.Tensor:
    """While the item is held: the body's speed squared, its turning counted as the speed of a point `arm` from its middle [m^2/s^2].

    Nothing in the grab priced what the legs do once the item is up: the action noise on the legs grew to 1.0 to 1.5
    while the arm's stayed at 0.1 to 0.2, and the body shook the item it held (research 0049).
    """
    data = env.scene[asset_cfg.name].data
    v = torch.nan_to_num(data.root_lin_vel_b.torch, nan=0.0)
    w = torch.nan_to_num(data.root_ang_vel_b.torch, nan=0.0)
    up = (item_rise(env) >= height) & (grip_to_item(env, asset_cfg).norm(dim=1) < near)
    return (v.square().sum(dim=1) + arm**2 * w.square().sum(dim=1)) * up


def all_torque(env, asset_cfg: SceneEntityCfg = SceneEntityCfg("robot")) -> torch.Tensor:
    """All 15 motors' torques, squared and summed [N^2 m^2]."""
    return torch.sum(torch.square(torch.nan_to_num(env.scene[asset_cfg.name].actuators.applied_effort.torch, nan=0.0)), dim=1)


def item_away(env, limit: float = 0.35) -> torch.Tensor:
    """The item is out of the arm's reach for good: knocked more than `limit` from the body."""
    return item_pos_b(env)[:, :2].norm(dim=1) > limit


def reset_item(env, env_ids: torch.Tensor, ahead: tuple[float, float], side: tuple[float, float], stick_yaw: float | None = None) -> None:
    """Put the item on the floor ahead of where the robot starts, turned any way. The robot starts at its origin, facing +x.

    With `stick_yaw`, an item longer than `STICK` lies with its length within that angle [rad] of the way the robot faces:
    the claw has no wrist, and the walk that brings the robot to a pen lines it up end-on (research 0074).
    """
    item = env.scene["item"]
    if not isinstance(env_ids, torch.Tensor):  # the first reset names every robot with a slice
        env_ids = torch.arange(env.num_envs, device=env.device)[env_ids]
    n = len(env_ids)
    r = torch.rand(n, 3, device=env.device)
    origin = env.scene.env_origins[env_ids]
    yaw = (2.0 * r[:, 2] - 1.0) * math.pi
    half = item_half(env)
    if stick_yaw is not None and half is not None:
        yaw = torch.where(half[env_ids, 0] > STICK / 2, yaw * (stick_yaw / math.pi), yaw)
    pose = torch.zeros(n, 7, device=env.device)
    pose[:, 0] = origin[:, 0] + ahead[0] + r[:, 0] * (ahead[1] - ahead[0])
    pose[:, 1] = origin[:, 1] + side[0] + r[:, 1] * (side[1] - side[0])
    pose[:, 2] = origin[:, 2] + (ITEM_SIZE / 2 if half is None else half[env_ids, 2])
    pose[:, 5], pose[:, 6] = torch.sin(yaw / 2), torch.cos(yaw / 2)  # x y z w
    item.write_root_pose_to_sim_index(root_pose=pose, env_ids=env_ids)
    item.write_root_velocity_to_sim_index(root_velocity=torch.zeros(n, 6, device=env.device), env_ids=env_ids)


IN_HAND = {"arm_shoulder": 0.0, "arm_elbow": -math.pi / 2, "claw": 0.12}
"""The arm pointing straight down from the standing body and the claw 1 mm from closed on a 25 mm cube: the hand test's pose."""
GRIP_IN_HAND = (0.12125, 0.001, -0.0225)
"""Where the item's middle is then, from the base's origin [m]: the grip site, and 1 mm to the moving finger's side so that it touches the fixed one without overlapping it."""
ARM_AND_CLAW = SceneEntityCfg("robot", joint_names=list(IN_HAND), preserve_order=True)


def reset_in_hand(env, env_ids: torch.Tensor, share: float, asset_cfg: SceneEntityCfg) -> None:
    """In `share` of the tries, start with the item between the fingers, 50 mm over the floor, and the claw all but shut on it.

    Runs after the robot and the item are reset. A policy that then closes the claw keeps the item, and is paid for a
    lift and a hold from the first step; one that does not drops it on the floor under its open claw.
    """
    robot, item = env.scene[asset_cfg.name], env.scene["item"]
    if not isinstance(env_ids, torch.Tensor):
        env_ids = torch.arange(env.num_envs, device=env.device)[env_ids]
    ids = env_ids[torch.rand(len(env_ids), device=env.device) < share]
    half = item_half(env)
    if half is not None:  # the pose below is for the 25 mm cube: robots with another item start on the floor
        ids = ids[(half[ids] - ITEM_SIZE / 2).abs().max(dim=1).values < 0.0005]
    n = len(ids)
    if n == 0:
        return
    angles = torch.tensor(list(IN_HAND.values()), device=env.device).expand(n, -1).clone()
    robot.write_joint_position_to_sim_index(position=angles, joint_ids=asset_cfg.joint_ids, env_ids=ids)
    robot.write_joint_velocity_to_sim_index(velocity=torch.zeros_like(angles), joint_ids=asset_cfg.joint_ids, env_ids=ids)
    pose = torch.zeros(n, 7, device=env.device)
    # reset_base puts the body at its default pose, level and facing +x
    pose[:, :3] = env.scene.env_origins[ids] + robot.data.default_root_pose.torch[ids, :3] + torch.tensor(GRIP_IN_HAND, device=env.device)
    pose[:, 6] = 1.0  # x y z w
    item.write_root_pose_to_sim_index(root_pose=pose, env_ids=ids)
    item.write_root_velocity_to_sim_index(root_velocity=torch.zeros(n, 6, device=env.device), env_ids=ids)


@configclass
class GrabSceneCfg(ScorbiSceneCfg):
    item = RigidObjectCfg(
        prim_path="{ENV_REGEX_NS}/Item",
        spawn=sim_utils.CuboidCfg(
            size=(ITEM_SIZE, ITEM_SIZE, ITEM_SIZE),
            rigid_props=sim_utils.UsdPhysicsRigidBodyCfg(),
            mass_props=sim_utils.MassCfg(mass=ITEM_MASS),
            collision_props=sim_utils.UsdPhysicsCollisionCfg(),
            physics_material=sim_utils.RigidBodyMaterialCfg(static_friction=0.8, dynamic_friction=0.8),
            visual_material=sim_utils.PreviewSurfaceCfg(diffuse_color=(1.0, 0.45, 0.40)),
        ),
        init_state=RigidObjectCfg.InitialStateCfg(pos=(0.15, 0.0, ITEM_SIZE / 2)),
    )


# target = offset + scale x action, for all 15 joints in the model's order. The legs as in the walk; the arm
# can cross its whole range with actions of about 2; a zero action holds the claw open.
TARGETS = dict(
    asset_name="robot", joint_names=JOINTS, preserve_order=True,
    scale={"(fl|fr|rl|rr)_.*": 0.25, "arm_.*": 1.0, "claw": 0.7},
    use_default_offset=False, offset={**STAND, "claw": CLAW_OPEN},
)


class JointPositionActionInRange(JointPositionAction):
    """Targets held inside each joint's range, as the walk's action term does: a servo cannot be told to go past its range.

    The simulator's joint limits give way under the motor's full torque: the first probe pushed the
    shoulder 0.2 rad past its range and the claw 0.3 rad (research 0044).
    """

    def __init__(self, cfg, env):
        super().__init__(cfg, env)
        limits = self._asset.data.joint_pos_limits.torch[:, self._joint_ids]
        self._lowest, self._highest = limits[..., 0].clone(), limits[..., 1].clone()
        self.beyond = torch.zeros_like(self._lowest)
        """How far past its joint's range each target was before it was held inside [rad]."""

    def process_actions(self, actions: torch.Tensor):
        super().process_actions(actions)
        wanted = self._processed_actions
        self._processed_actions = torch.clamp(wanted, self._lowest, self._highest)
        self.beyond = wanted - self._processed_actions


@configclass
class JointPositionActionInRangeCfg(JointPositionActionCfg):
    class_type: type = JointPositionActionInRange


class SteadyJointPositionAction(JointPositionActionInRange):
    """Targets in range, with how far each moved since the last control step, and an optional low-pass on them.

    The grabs of research 0048 and 0049 hold the cube with the shoulder and elbow targets flipping back and forth
    on every control step (25 Hz): the arm trembles at 1 rad/s, the cube moves at 0.1 m/s and works its way out of
    the fingers. `change` is what a cost needs to price that. `smoothing` under 1 sends
    target = last target + smoothing x (asked - last target), which a real control loop can do in one line.
    """

    cfg: "SteadyJointPositionActionCfg"

    def __init__(self, cfg, env):
        super().__init__(cfg, env)
        self.change = torch.zeros_like(self._lowest)
        """How far each target moved since the last control step [rad]. Zero on a try's first step."""
        self._last = torch.zeros_like(self._lowest)
        self._fresh = torch.ones(self.num_envs, dtype=torch.bool, device=self.device)

    def process_actions(self, actions: torch.Tensor):
        super().process_actions(actions)
        asked = self._processed_actions
        # a try starts from where the joints are, not from the last try's targets
        last = torch.where(self._fresh[:, None], torch.nan_to_num(self._asset.data.joint_pos.torch[:, self._joint_ids], nan=0.0), self._last)
        sent = last + self.cfg.smoothing * (asked - last)
        if self.cfg.max_rate is not None:  # no target moves faster than this, whatever was asked
            most = self.cfg.max_rate * self._env.step_dt
            sent = last + (sent - last).clamp(-most, most)
        self.change = torch.where(self._fresh[:, None], torch.zeros_like(sent), sent - last)
        self._processed_actions = sent
        self._last = sent.clone()
        self._fresh[:] = False

    def reset(self, env_ids=None) -> None:
        super().reset(env_ids)
        self._fresh[slice(None) if env_ids is None else env_ids] = True


@configclass
class SteadyJointPositionActionCfg(JointPositionActionCfg):
    class_type: type = SteadyJointPositionAction
    smoothing: float = 1.0
    """1 sends the target that was asked for. 0.3 lets a flip on every step through at 18% and white noise at 42%."""
    max_rate: float | None = None
    """The fastest a target may move [rad/s], after the low-pass. None: no limit. The servo turns at 9.6 rad/s with no load."""


def target_rate(env, term: str = "joint_pos") -> torch.Tensor:
    """How far the 15 targets moved since the last control step, squared and summed [rad^2]."""
    return torch.sum(torch.square(env.action_manager.get_term(term).change), dim=1)


@configclass
class GrabActionsCfg:
    joint_pos = JointPositionActionCfg(**TARGETS)


@configclass
class GrabServoActionsCfg:
    joint_pos = JointPositionActionInRangeCfg(**TARGETS)


@configclass
class GrabObservationsCfg:
    @configclass
    class PolicyCfg(ObsGroup):
        """What the real robot can measure, and the item's position as if seen perfectly: 55 numbers."""

        base_ang_vel = ObsTerm(func=mdp.base_ang_vel, noise=Unoise(n_min=-0.2, n_max=0.2))
        projected_gravity = ObsTerm(func=mdp.projected_gravity, noise=Unoise(n_min=-0.05, n_max=0.05))
        joint_pos = ObsTerm(func=mdp.joint_pos_rel, noise=Unoise(n_min=-0.01, n_max=0.01))
        joint_vel = ObsTerm(func=mdp.joint_vel_rel, noise=Unoise(n_min=-0.5, n_max=0.5))
        actions = ObsTerm(func=mdp.last_action)
        item_pos = ObsTerm(func=item_pos_b)
        claw_effort = ObsTerm(func=claw_effort, params={"asset_cfg": CLAW})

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
        item_pos = ObsTerm(func=item_pos_b)
        claw_effort = ObsTerm(func=claw_effort, params={"asset_cfg": CLAW})
        grip_to_item = ObsTerm(func=grip_to_item, params={"asset_cfg": FOREARM})
        item_rise = ObsTerm(func=item_rise_obs)
        item_vel = ObsTerm(func=item_vel)

        def __post_init__(self):
            self.enable_corruption = False
            self.concatenate_terms = True

    policy: PolicyCfg = PolicyCfg()
    critic: CriticCfg = CriticCfg()


@configclass
class GrabRewardsCfg:
    """Per second: 1 for the claw at the item, 6 more for the item lifted in it, 4 more while it is held up."""

    reach = RewTerm(func=reach, weight=1.0, params={"asset_cfg": FOREARM})
    lifted = RewTerm(func=lifted, weight=6.0, params={"asset_cfg": FOREARM})
    held = RewTerm(func=held, weight=4.0, params={"asset_cfg": FOREARM})
    action_rate = RewTerm(func=action_rate, weight=-0.01)
    torque = RewTerm(func=all_torque, weight=-0.02)
    fell = RewTerm(func=mdp.is_terminated, weight=-400.0)


@configclass
class GrabTerminationsCfg(TerminationsCfg):
    item_away = DoneTerm(func=item_away, time_out=True)


@configclass
class GrabEventsCfg:
    reset_base = EventTerm(func=mdp.reset_root_state_uniform, mode="reset", params={"pose_range": {}, "velocity_range": {}})
    reset_robot_joints = EventTerm(func=mdp.reset_joints_by_offset, mode="reset", params={"position_range": (-0.05, 0.05), "velocity_range": (0.0, 0.0)})
    # 40 to 110 mm ahead of the body's front, up to 40 mm to either side
    reset_item = EventTerm(func=reset_item, mode="reset", params={"ahead": (0.11, 0.18), "side": (-0.04, 0.04)})


@configclass
class GrabEnvCfg(ScorbiFlatEnvCfg):
    """Task ``Scorbi-Grab``: pick a 25 mm, 20 g cube up from a flat floor, told exactly where it is."""

    scene: GrabSceneCfg = GrabSceneCfg(num_envs=4096, env_spacing=1.0)
    observations: GrabObservationsCfg = GrabObservationsCfg()
    actions: GrabActionsCfg = GrabActionsCfg()
    rewards: GrabRewardsCfg = GrabRewardsCfg()
    terminations: GrabTerminationsCfg = GrabTerminationsCfg()
    events: GrabEventsCfg = GrabEventsCfg()

    def __post_init__(self):
        super().__post_init__()
        self.episode_length_s = 8.0


# ── what a servo can do, and what a hold is (research 0044) ───────────────
@configclass
class GrabServoRewardsCfg(GrabRewardsCfg):
    # The simulator does not hold a joint to the servo's 9.6 rad/s. This is the walk's `leg_speed_over` on all 15 joints:
    # (speed over 90% of the servo's)^2, summed. At -0.1 a joint at 12 rad/s costs 1.1 a second, what reaching pays; one at
    # 25 rad/s, where the first probe's claw and legs were, costs 27.
    joint_speed_over = RewTerm(func=leg_speed_over, weight=-0.1, params={"asset_cfg": ALL_JOINTS})


@configclass
class GrabServoEnvCfg(GrabEnvCfg):
    """Task ``Scorbi-Grab-Servo``: the grab with targets inside the joints' ranges and a price on joint speed over the servo's."""

    actions: GrabServoActionsCfg = GrabServoActionsCfg()
    rewards: GrabServoRewardsCfg = GrabServoRewardsCfg()


@configclass
class GrabStrictRewardsCfg(GrabServoRewardsCfg):
    held = RewTerm(func=held, weight=4.0, params={"asset_cfg": FOREARM, "near": STRICT_NEAR, "slower_than": STILL})


@configclass
class GrabStrictEnvCfg(GrabServoEnvCfg):
    """Task ``Scorbi-Grab-Strict``: Grab-Servo, and a hold pays only for an item within 20 mm of the point between the fingers that is still."""

    rewards: GrabStrictRewardsCfg = GrabStrictRewardsCfg()


# ── off the floor is not tipped, and a pinch (research 0045) ──────────────
@configclass
class GrabClearRewardsCfg(GrabServoRewardsCfg):
    lifted = RewTerm(func=lifted_clear, weight=6.0, params={"asset_cfg": FOREARM})


@configclass
class GrabClearEnvCfg(GrabServoEnvCfg):
    """Task ``Scorbi-Grab-Clear``: Grab-Servo, and the lift pays only from 10 mm up, which a tipped cube cannot reach."""

    rewards: GrabClearRewardsCfg = GrabClearRewardsCfg()


@configclass
class GrabPinchRewardsCfg(GrabClearRewardsCfg):
    squeeze = RewTerm(func=squeeze, weight=1.0, params={"asset_cfg": FOREARM, "claw_cfg": CLAW})


@configclass
class GrabPinchEnvCfg(GrabClearEnvCfg):
    """Task ``Scorbi-Grab-Pinch``: Grab-Clear, and 1 a second for the claw pushing shut on the item between its fingers."""

    rewards: GrabPinchRewardsCfg = GrabPinchRewardsCfg()


# ── a simulator in which a pinch is a hold (research 0046) ────────────────
@configclass
class GrabHoldRewardsCfg(GrabClearRewardsCfg):
    squeeze = RewTerm(func=squeeze, weight=1.0, params={"asset_cfg": FOREARM, "claw_cfg": CLAW, "full": HOLD_TORQUE})


@configclass
class GrabHoldEnvCfg(GrabClearEnvCfg):
    """Task ``Scorbi-Grab-Hold``: Grab-Pinch in a simulator where a pinch is a hold, with the squeeze full at half the torque.

    The hand test (check_grab.py --driver hand: a cube put between the fingers 50 mm over the floor, squeezed,
    let go, 256 robots from a touch to fully shut) keeps the cube for 9 s in:
      the walk's contact settings (pyramidal friction cone, impratio 1)   none, at any squeeze
      elliptic cone, impratio 100, the item's friction 0.8                75 to 97% up to 0.3 N m, under 16% above
      elliptic cone, impratio 100, the item's friction 1.5                all, at every squeeze
    The fingers are a wedge that opens to the tips for anything wider than 23 mm, and the simulator's friction
    gives way to it sooner than a real surface would. Three changes for one reason; they are not separated.
    """

    rewards: GrabHoldRewardsCfg = GrabHoldRewardsCfg()

    def __post_init__(self):
        super().__post_init__()
        self.sim.physics.solver_cfg.cone = "elliptic"
        self.sim.physics.solver_cfg.impratio = 100.0
        material = self.scene.item.spawn.physics_material
        material.static_friction = material.dynamic_friction = HOLD_FRICTION


# ── the squeeze that an open claw cannot earn, targets in range, and tries that start in the hand (research 0047) ──
@configclass
class GrabHold2RewardsCfg(GrabHoldRewardsCfg):
    squeeze = RewTerm(func=squeeze, weight=1.0, params={"asset_cfg": FOREARM, "claw_cfg": CLAW, "full": HOLD_TORQUE, "not_open": 0.1})
    # A target 1 rad past the range costs 0.2 a second, a fifth of what reaching pays.
    beyond_range = RewTerm(func=targets_beyond_range, weight=-0.2)


@configclass
class GrabHold2EnvCfg(GrabHoldEnvCfg):
    """Task ``Scorbi-Grab-Hold2``: Grab-Hold, with no squeeze reward for a claw against its open limit and a cost on targets past the joints' ranges."""

    rewards: GrabHold2RewardsCfg = GrabHold2RewardsCfg()


@configclass
class GrabHandEventsCfg(GrabEventsCfg):
    in_hand = EventTerm(func=reset_in_hand, mode="reset", params={"share": 0.5, "asset_cfg": ARM_AND_CLAW})


@configclass
class GrabHandEnvCfg(GrabHold2EnvCfg):
    """Task ``Scorbi-Grab-Hand``: Grab-Hold2, and half the tries start with the item in the claw (the others on the floor, as before)."""

    events: GrabHandEventsCfg = GrabHandEventsCfg()


# ── a hold that is still, and a squeeze a servo can keep up (research 0048) ──
@configclass
class GrabStillRewardsCfg(GrabHold2RewardsCfg):
    held = RewTerm(func=held_still, weight=4.0, params={"asset_cfg": FOREARM})


@configclass
class GrabStillEnvCfg(GrabHandEnvCfg):
    """Task ``Scorbi-Grab-Still``: Grab-Hand, and the hold pays only within 20 mm of the point between the fingers, and less the faster the item moves."""

    rewards: GrabStillRewardsCfg = GrabStillRewardsCfg()


@configclass
class GrabGentleRewardsCfg(GrabStillRewardsCfg):
    # `grab_hand_a` held its cube with 0.79 N m, 2.2 times the rated torque: that costs 1.9 a second here. The motor's limit costs 6.7.
    claw_over = RewTerm(func=claw_over, weight=-10.0, params={"claw_cfg": CLAW})


@configclass
class GrabGentleEnvCfg(GrabStillEnvCfg):
    """Task ``Scorbi-Grab-Gentle``: Grab-Still, and a cost on the claw's torque over the servo's rated 0.36 N m."""

    rewards: GrabGentleRewardsCfg = GrabGentleRewardsCfg()


# ── a body that stands still under what it holds, and fingertips from bare to soft (research 0049) ──
@configclass
class GrabCalmRewardsCfg(GrabGentleRewardsCfg):
    # A body moving at 0.3 m/s costs 4.5 a second, what the hold pays; the 0.07 m/s of `grab_gentle_a` costs 0.2.
    body_moving = RewTerm(func=body_moving, weight=-50.0, params={"asset_cfg": FOREARM})


@configclass
class GrabCalmEnvCfg(GrabGentleEnvCfg):
    """Task ``Scorbi-Grab-Calm``: Grab-Gentle, and a cost on the body's motion while the item is held."""

    rewards: GrabCalmRewardsCfg = GrabCalmRewardsCfg()


@configclass
class GrabMixedEventsCfg(GrabHandEventsCfg):
    # Each robot's item has its own friction, drawn once: 0.8 for a bare PETG finger, 1.5 for a soft tip.
    item_friction = EventTerm(
        func=mdp.randomize_rigid_body_material,
        mode="startup",
        params={"asset_cfg": SceneEntityCfg("item"), "static_friction_range": (0.8, HOLD_FRICTION), "dynamic_friction_range": (0.8, HOLD_FRICTION), "restitution_range": (0.0, 0.0), "num_buckets": 64},
    )


@configclass
class GrabMixedEnvCfg(GrabGentleEnvCfg):
    """Task ``Scorbi-Grab-Mixed``: Grab-Gentle, with the item's friction drawn from 0.8 to 1.5 for each robot."""

    events: GrabMixedEventsCfg = GrabMixedEventsCfg()


# ── a hold that does not tremble (research 0050) ──────────────────────────
@configclass
class GrabSmoothActionsCfg:
    joint_pos = SteadyJointPositionActionCfg(**TARGETS)


@configclass
class GrabSmoothRewardsCfg(GrabGentleRewardsCfg):
    # Two arm targets flipping 0.1 rad on every step cost 0.6 a second; the whole pick-up of `grab_mixed_a` about 0.3 once.
    # Action noise is priced too: 0.2 on the arm's two joints costs 4.8 a second.
    target_rate = RewTerm(func=target_rate, weight=-30.0)


@configclass
class GrabSmoothEnvCfg(GrabMixedEnvCfg):
    """Task ``Scorbi-Grab-Smooth``: Grab-Mixed, and a cost on how far the targets move from one control step to the next."""

    actions: GrabSmoothActionsCfg = GrabSmoothActionsCfg()
    rewards: GrabSmoothRewardsCfg = GrabSmoothRewardsCfg()


@configclass
class GrabFilterActionsCfg:
    joint_pos = SteadyJointPositionActionCfg(**TARGETS, smoothing=0.3)


@configclass
class GrabFilterEnvCfg(GrabMixedEnvCfg):
    """Task ``Scorbi-Grab-Filter``: Grab-Mixed, with every target low-passed (smoothing 0.3) between the policy and the servos."""

    actions: GrabFilterActionsCfg = GrabFilterActionsCfg()


# ── sight that is a little wrong (research 0051) ──────────────────────────
SIGHT_OFF = 0.010  # m: how far off, on each axis, the item's seen place is for a whole try
SIGHT_JITTER = 0.003  # m: and how much it jumps from one control step to the next


@configclass
class GrabSeenObservationsCfg(GrabObservationsCfg):
    @configclass
    class PolicyCfg(GrabObservationsCfg.PolicyCfg):
        item_pos = ObsTerm(func=item_pos_seen, noise=Unoise(n_min=-SIGHT_JITTER, n_max=SIGHT_JITTER))

    policy: PolicyCfg = PolicyCfg()


@configclass
class GrabSeenEventsCfg(GrabMixedEventsCfg):
    sight = EventTerm(func=reset_sight, mode="reset", params={"off_by": SIGHT_OFF})


@configclass
class GrabSeenEnvCfg(GrabFilterEnvCfg):
    """Task ``Scorbi-Grab-Seen``: Grab-Filter, told where the item is with an error of up to 10 mm on each axis that lasts the try, and 3 mm of jitter."""

    observations: GrabSeenObservationsCfg = GrabSeenObservationsCfg()
    events: GrabSeenEventsCfg = GrabSeenEventsCfg()


@configclass
class GrabSteadyEnvCfg(GrabFilterEnvCfg):
    """Task ``Scorbi-Grab-Steady``: Grab-Filter and Grab-Smooth together: the low-pass, and the cost on how far the targets move."""

    rewards: GrabSmoothRewardsCfg = GrabSmoothRewardsCfg()


# ── items of several sizes and weights (research 0053) ────────────────────
ITEMS = (  # width, depth, height [m], mass [kg]. Boxes with a square footprint: the claw has no wrist to line up with a long item.
    (0.016, 0.016, 0.016, 0.004),  # a die
    (0.020, 0.020, 0.020, 0.008),
    (0.025, 0.025, 0.025, 0.020),  # the cube of every run before this
    (0.025, 0.025, 0.025, 0.005),  # the same, light
    (0.025, 0.025, 0.025, 0.050),  # the same, heavy
    (0.030, 0.030, 0.030, 0.015),  # wider than the 23 mm between parallel fingers: a wedge
    (0.022, 0.022, 0.035, 0.010),  # taller than wide
    (0.030, 0.030, 0.018, 0.030),  # wider than tall
)


def item_index(num_envs: int, device=None, many: int = len(ITEMS)) -> torch.Tensor:
    """Which of `many` items each robot has. Isaac Lab hands them out in equal blocks: the first eighth of the robots get the first of eight."""
    return torch.arange(num_envs, device=device) * many // num_envs


def item_table(spawn) -> list[dict]:
    """What each item of a multi-asset spawner is: its shape, the box around it as it is put down (x, y, z) [m] and its mass [kg]."""
    table = []
    for a in spawn.assets_cfg:
        if isinstance(a, sim_utils.CuboidCfg):
            item = {"shape": "box", "size_m": list(a.size)}
        elif isinstance(a, sim_utils.SphereCfg):
            item = {"shape": "ball", "size_m": [2 * a.radius] * 3}
        elif isinstance(a, sim_utils.CylinderCfg):
            size = [2 * a.radius] * 3
            size["XYZ".index(a.axis)] = a.height
            item = {"shape": "cylinder", "axis": a.axis, "size_m": size}
        elif isinstance(a, sim_utils.CapsuleCfg):  # `height` is the straight part: the round ends add a width
            size = [2 * a.radius] * 3
            size["XYZ".index(a.axis)] = a.height + 2 * a.radius
            item = {"shape": "capsule", "axis": a.axis, "size_m": size}
        else:
            raise TypeError(f"an item of a kind item_table does not know: {type(a).__name__}")
        table.append({**item, "mass_kg": a.mass_props.mass, "colour_rgb": [1.0, 0.45, 0.40]})
    return table


def items_spawn(items: tuple = ITEMS) -> sim_utils.MultiAssetSpawnerCfg:
    """One box of `items` for each robot, in equal blocks (see `item_index`)."""
    return sim_utils.MultiAssetSpawnerCfg(
        assets_cfg=[
            sim_utils.CuboidCfg(
                size=(x, y, z),
                rigid_props=sim_utils.UsdPhysicsRigidBodyCfg(),
                mass_props=sim_utils.MassCfg(mass=mass),
                collision_props=sim_utils.UsdPhysicsCollisionCfg(),
                physics_material=sim_utils.RigidBodyMaterialCfg(static_friction=0.8, dynamic_friction=0.8),
                visual_material=sim_utils.PreviewSurfaceCfg(diffuse_color=(1.0, 0.45, 0.40)),
            )
            for x, y, z, mass in items
        ],
        random_choice=False,
    )


@configclass
class GrabItemsEnvCfg(GrabSeenEnvCfg):
    """Task ``Scorbi-Grab-Items``: Grab-Seen with eight boxes in place of the one cube, 16 to 30 mm wide and 4 to 50 g.

    The policy is not told which one it has: its inputs are those of Grab-Seen. Tries that start in the claw are for
    the 25 mm cubes only (three of the eight); the others always start on the floor.
    """

    def __post_init__(self):
        super().__post_init__()
        self.scene.item.spawn = items_spawn()


# ── a pick-up that is not a lunge (research 0054) ─────────────────────────
LEGS_AND_ARM = SceneEntityCfg("robot", joint_names=[j for j in JOINTS if j != "claw"], preserve_order=True)


def body_motion(env, asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"), arm: float = 0.15) -> torch.Tensor:
    """At every step: the body's speed squared, its turning counted as the speed of a point `arm` from its middle [m^2/s^2].

    `body_moving` is this only while the item is held. The recorded tries of `grab_prod_a` reach the item with the
    body at 0.19 m/s and turning at 2.4 rad/s (medians): 0.17 here. A body that takes a second over it, at 0.06 m/s
    and 0.5 rad/s, makes 0.009.
    """
    data = env.scene[asset_cfg.name].data
    v = torch.nan_to_num(data.root_lin_vel_b.torch, nan=0.0)
    w = torch.nan_to_num(data.root_ang_vel_b.torch, nan=0.0)
    return v.square().sum(dim=1) + arm**2 * w.square().sum(dim=1)


def over_rated(env, asset_cfg: SceneEntityCfg, rated: float = 0.36) -> torch.Tensor:
    """How far over the servo's rated torque each of these joints' motors pushes, squared and summed [N^2 m^2]. `claw_over`, for the other joints."""
    torque = torch.nan_to_num(env.scene[asset_cfg.name].actuators.applied_effort.torch[:, asset_cfg.joint_ids], nan=0.0).abs()
    return torch.square((torque - rated).clamp(min=0.0)).sum(dim=1)


@configclass
class GrabSlowRewardsCfg(GrabGentleRewardsCfg):
    # The lunge of `grab_prod_a` (0.17 for a quarter of a second) costs 8.5; a pick-up that takes a second (0.009) costs 1.8.
    # The hold pays about 12 a second, so three quarters of a second later costs 9. Standing still costs nothing.
    body_motion = RewTerm(func=body_motion, weight=-200.0)


@configclass
class GrabSlowEnvCfg(GrabItemsEnvCfg):
    """Task ``Scorbi-Grab-Slow``: Grab-Items, and a cost on how fast the body moves and turns, at every step."""

    rewards: GrabSlowRewardsCfg = GrabSlowRewardsCfg()


@configclass
class GrabSoftRewardsCfg(GrabSlowRewardsCfg):
    # A leg or arm motor at its limit (1.18 N m) is 0.82 over the rated torque: 3.4 a second each. Standing takes about a tenth of the limit.
    over_rated = RewTerm(func=over_rated, weight=-5.0, params={"asset_cfg": LEGS_AND_ARM})


@configclass
class GrabSoftEnvCfg(GrabItemsEnvCfg):
    """Task ``Scorbi-Grab-Soft``: Grab-Slow, and a cost on the legs' and the arm's torque over the servo's rated 0.36 N m."""

    rewards: GrabSoftRewardsCfg = GrabSoftRewardsCfg()


# ── a pick-up that cannot be a lunge (research 0055) ──────────────────────
@configclass
class GrabRateActionsCfg:
    joint_pos = SteadyJointPositionActionCfg(**TARGETS, smoothing=0.3, max_rate=3.0)


@configclass
class GrabRateEnvCfg(GrabItemsEnvCfg):
    """Task ``Scorbi-Grab-Rate``: Grab-Items, and no target moves faster than 3 rad/s, a third of the servo's speed.

    A price on the body's motion stopped the pick-up (research 0055). This is a limit, not a price, and one line in
    the real control loop, as the low-pass is.
    """

    actions: GrabRateActionsCfg = GrabRateActionsCfg()


@configclass
class GrabRateHalfActionsCfg:
    joint_pos = SteadyJointPositionActionCfg(**TARGETS, smoothing=0.3, max_rate=1.5)


@configclass
class GrabRateHalfEnvCfg(GrabItemsEnvCfg):
    """Task ``Scorbi-Grab-Rate-Half``: Grab-Rate with the limit at 1.5 rad/s."""

    actions: GrabRateHalfActionsCfg = GrabRateHalfActionsCfg()


# ── an item that is held is kept (research 0055) ──────────────────────────
def let_go(env, asset_cfg: SceneEntityCfg, height: float = LIFT, near: float = 0.04) -> torch.Tensor:
    """1 on the control step an item that was held up (30 mm off the floor, between the fingers) no longer is. 0 otherwise.

    `grab_items_a` starts 3.7 holds a robot in 10 s: it lets the item go and takes it again. A try's first step is
    never one: what was held then was the last try's.
    """
    up = (item_rise(env) >= height) & (grip_to_item(env, asset_cfg).norm(dim=1) < near)
    was = getattr(env, "_item_was_up", torch.zeros_like(up))
    env._item_was_up = up.clone()
    return (was & ~up & (env.episode_length_buf > 1)).float()


@configclass
class GrabKeepRewardsCfg(GrabGentleRewardsCfg):
    # The reward is weight x value x 0.02 s: each time the item is let go costs 5, what 0.4 s of holding pays.
    let_go = RewTerm(func=let_go, weight=-250.0, params={"asset_cfg": FOREARM})


@configclass
class GrabKeepEnvCfg(GrabItemsEnvCfg):
    """Task ``Scorbi-Grab-Keep``: Grab-Items, and a price of 5 each time an item that was held up is let go."""

    rewards: GrabKeepRewardsCfg = GrabKeepRewardsCfg()


# ── the limit and the price together (research 0056) ──────────────────────
@configclass
class GrabRateKeepEnvCfg(GrabRateEnvCfg):
    """Task ``Scorbi-Grab-Rate-Keep``: Grab-Rate (no target faster than 3 rad/s) with Grab-Keep's price of 5 each time a held item is let go."""

    rewards: GrabKeepRewardsCfg = GrabKeepRewardsCfg()


# ── sight that stops when the claw is around the item (research 0057) ─────
def item_pos_last_seen(env, asset_cfg: SceneEntityCfg, covered: float = 0.04) -> torch.Tensor:
    """`item_pos_seen`, held at its last value while the item is within `covered` of the point between the fingers [m].

    A camera in the head cannot see an item the claw is around. Until now the policy was told where a held item is,
    10 mm wrong, on every step: a place that moves when the claw moves and that the claw can never be brought to.
    The value is kept in the body's frame, as a robot without odometry would keep it. A try's first reading is
    always a sighting, also when the try starts with the item in the claw.
    """
    seen = item_pos_seen(env)
    if not hasattr(env, "_item_last_seen"):
        env._item_last_seen = seen.clone()
    hidden = (grip_to_item(env, asset_cfg).norm(dim=1) < covered) & (env.episode_length_buf > 0)
    env._item_last_seen = torch.where(hidden[:, None], env._item_last_seen, seen)
    return env._item_last_seen.clone()


@configclass
class GrabCoveredObservationsCfg(GrabSeenObservationsCfg):
    @configclass
    class PolicyCfg(GrabSeenObservationsCfg.PolicyCfg):
        item_pos = ObsTerm(func=item_pos_last_seen, params={"asset_cfg": FOREARM}, noise=Unoise(n_min=-SIGHT_JITTER, n_max=SIGHT_JITTER))

    policy: PolicyCfg = PolicyCfg()


@configclass
class GrabCoveredEnvCfg(GrabItemsEnvCfg):
    """Task ``Scorbi-Grab-Covered``: Grab-Items, and the item is not seen while it is between the fingers: the policy keeps its last sighting."""

    observations: GrabCoveredObservationsCfg = GrabCoveredObservationsCfg()


@configclass
class GrabRateCoveredEnvCfg(GrabRateEnvCfg):
    """Task ``Scorbi-Grab-Rate-Covered``: Grab-Rate with Grab-Covered's sight."""

    observations: GrabCoveredObservationsCfg = GrabCoveredObservationsCfg()


# ── while the claw is around the item, the item is where the claw is (research 0059) ──
def item_pos_seen_or_grip(env, asset_cfg: SceneEntityCfg, covered: float = 0.04) -> torch.Tensor:
    """`item_pos_seen`, and while the item is within `covered` of the point between the fingers, that point itself, in the body's frame [m].

    A robot knows where its own grip point is from its joints. Told this while it holds something, the policy has
    no place to bring the claw to that the claw is not already at. `item_pos_last_seen` keeps an old sighting
    instead, which goes stale as soon as the body moves. Which robots are "covered" is decided here by the true
    distance; the real robot would decide it from its last sighting and its own arm.
    """
    robot = env.scene[asset_cfg.name].data
    grip_b = torch.nan_to_num(quat_apply_inverse(robot.root_link_quat_w.torch, grip_pos_w(env, asset_cfg) - robot.root_link_pos_w.torch), nan=0.0)
    hidden = (grip_to_item(env, asset_cfg).norm(dim=1) < covered) & (env.episode_length_buf > 0)
    return torch.where(hidden[:, None], grip_b, item_pos_seen(env))


@configclass
class GrabGripObservationsCfg(GrabSeenObservationsCfg):
    @configclass
    class PolicyCfg(GrabSeenObservationsCfg.PolicyCfg):
        item_pos = ObsTerm(func=item_pos_seen_or_grip, params={"asset_cfg": FOREARM}, noise=Unoise(n_min=-SIGHT_JITTER, n_max=SIGHT_JITTER))

    policy: PolicyCfg = PolicyCfg()


@configclass
class GrabRateGripEnvCfg(GrabRateEnvCfg):
    """Task ``Scorbi-Grab-Rate-Grip``: Grab-Rate, and while the claw is around the item the policy is told the item is at the grip point."""

    observations: GrabGripObservationsCfg = GrabGripObservationsCfg()


# ── an item that is carried, not raised (research 0060) ───────────────────
CARRY = 0.06  # m over where the item rests: twice what counts as picked up. Nothing is gained above it.


def too_high(env, over: float = CARRY) -> torch.Tensor:
    """How far the item is over `over` above where it rests [m].

    From `grab_prod_a` on the policy swings a held item up until the elbow is at the top of its range, 100 mm over
    the floor, and holds it there with both arm joints against their limits. Every hold that ended with the item
    out of a shut claw in the recorded tries of `grab_rate_b` ended on that swing or just after it.
    """
    return (item_rise(env) - over).clamp(min=0.0)


@configclass
class GrabLowRewardsCfg(GrabGentleRewardsCfg):
    # An item held 118 mm up, where `grab_rate_b` holds it, costs 5.8 a second: half of what the hold pays. At 60 mm, nothing.
    too_high = RewTerm(func=too_high, weight=-100.0)


@configclass
class GrabRateLowEnvCfg(GrabRateEnvCfg):
    """Task ``Scorbi-Grab-Rate-Low``: Grab-Rate, and a cost on the item's height over 60 mm above where it rests."""

    rewards: GrabLowRewardsCfg = GrabLowRewardsCfg()


# ── the low carry, with the grip-point reading (research 0061) ────────────
@configclass
class GrabRateLowGripEnvCfg(GrabRateLowEnvCfg):
    """Task ``Scorbi-Grab-Rate-Low-Grip``: Grab-Rate-Low, and while the claw is around the item the policy is told the item is at the grip point."""

    observations: GrabGripObservationsCfg = GrabGripObservationsCfg()


# ── items that are not boxes (research 0064) ──────────────────────────────
# Newton's MuJoCo solver wants the same kind of shape at the same place in every world ("SolverMuJoCo requires
# homogeneous worlds"): boxes, balls and cylinders cannot be handed out among the robots of one run. Every item here
# is a capsule lying along its own x. With next to no straight part it is a ball; with a long one, a pen.
ROUND = (  # width, length of the straight part between the round ends [m], mass [kg]
    (0.040, 0.002, 0.0027),  # a ping-pong ball
    (0.025, 0.002, 0.010),  # a bouncy ball
    (0.016, 0.002, 0.005),  # a marble
    (0.014, 0.036, 0.023),  # an AA battery: 50 mm long
    (0.0105, 0.034, 0.0115),  # an AAA battery: 44 mm
    (0.020, 0.020, 0.012),  # the end of a glue stick: 40 mm
    (0.016, 0.051, 0.010),  # a lip balm: 67 mm
    (0.008, 0.082, 0.005),  # a crayon: 90 mm
)


def round_spawn() -> sim_utils.MultiAssetSpawnerCfg:
    """One item of `ROUND` for each robot, in equal blocks (see `item_index`)."""
    return sim_utils.MultiAssetSpawnerCfg(
        assets_cfg=[
            sim_utils.CapsuleCfg(
                axis="X", radius=width / 2, height=length,
                rigid_props=sim_utils.UsdPhysicsRigidBodyCfg(),
                mass_props=sim_utils.MassCfg(mass=mass),
                collision_props=sim_utils.UsdPhysicsCollisionCfg(),
                physics_material=sim_utils.RigidBodyMaterialCfg(static_friction=0.8, dynamic_friction=0.8),
                visual_material=sim_utils.PreviewSurfaceCfg(diffuse_color=(1.0, 0.45, 0.40)),
            )
            for width, length, mass in ROUND
        ],
        random_choice=False,
    )


@configclass
class GrabRoundEnvCfg(GrabRateLowGripEnvCfg):
    """Task ``Scorbi-Grab-Round``: Grab-Rate-Low-Grip with three balls and five rods in place of the eight boxes.

    Each lies on the floor turned any way and rolls when touched. No try starts in the claw: that pose is the 25 mm cube's.
    """

    def __post_init__(self):
        super().__post_init__()
        self.scene.item.spawn = round_spawn()


# ── a hold that stands (research 0066) ────────────────────────────────────
BELLY = 0.045  # m: the body's origin over the floor with the belly all but on it. The recorded holds of `grab_round_a` sit at 40 mm.
TALL = 0.85  # share of the standing height that counts as standing, as the get-up's: 62 mm


def base_height(env) -> torch.Tensor:
    """The body's origin over the floor [m]."""
    return torch.nan_to_num(env.scene["robot"].data.root_link_pos_w.torch[:, 2] - env.scene.env_origins[:, 2], nan=0.0)


def legs_from_stance(env) -> torch.Tensor:
    """How far each of the 12 leg joints is from the walk's stance [rad]. The joints are found by name: the test calls this too, outside any manager."""
    robot = env.scene["robot"]
    if not hasattr(env, "_leg_ids"):
        names = list(robot.joint_names)
        env._leg_ids = [names.index(j) for j in LEG_JOINTS]
        env._leg_stance = torch.tensor([STAND[j] for j in LEG_JOINTS], device=env.device)
    return torch.nan_to_num(robot.data.joint_pos.torch[:, env._leg_ids], nan=0.0) - env._leg_stance


def held_standing(env, asset_cfg: SceneEntityCfg, height: float = LIFT, near: float = 0.04, width: float = 1.0) -> torch.Tensor:
    """While the item is held: 0 with the belly on the floor, 1 with the body at its standing height and the legs in the walk's stance.

    Nothing in the grab paid for how the body stands once it holds. From `grab_prod_a` on it sinks during the hold, and
    with the cost on a high carry it lies on its belly with its legs out (the body's origin 40 mm over the floor, 73 mm
    standing). A walk cannot start from there. Half of this is for the height alone, half for the legs' stance at that height.
    """
    up = (item_rise(env) >= height) & (grip_to_item(env, asset_cfg).norm(dim=1) < near)
    tall = ((base_height(env) - BELLY) / (STAND_HEIGHT - BELLY)).clamp(0.0, 1.0)
    stance = torch.exp(-legs_from_stance(env).square().sum(dim=1) / width)
    return up.float() * tall * (0.5 + 0.5 * stance)


@configclass
class GrabStandRewardsCfg(GrabLowRewardsCfg):
    # The hold pays about 12 a second lying or standing. Standing in the stance while holding pays half as much again.
    held_standing = RewTerm(func=held_standing, weight=6.0, params={"asset_cfg": FOREARM})


@configclass
class GrabStandEnvCfg(GrabRateLowGripEnvCfg):
    """Task ``Scorbi-Grab-Stand``: Grab-Rate-Low-Grip (the eight boxes), and a reward for holding the item with the body at its standing height and the legs in the walk's stance."""

    rewards: GrabStandRewardsCfg = GrabStandRewardsCfg()


@configclass
class GrabRoundStandEnvCfg(GrabRoundEnvCfg):
    """Task ``Scorbi-Grab-Round-Stand``: Grab-Round (the eight round items) with the same reward."""

    rewards: GrabStandRewardsCfg = GrabStandRewardsCfg()


def twist_contacts(spawn) -> None:
    """Give every item's contacts a fourth dimension: friction against a twist about the contact's normal (research 0067).

    With three (push, and slide two ways) a contact point cannot resist a twist, and an item pinched between two fingers
    turns about the line between them like a wheel on an axle: the kept walk shook a cube out of a shut claw in 2 to 8 s
    however hard the claw squeezed. With four, at Newton's default 5 mm (a contact patch of about that radius), the cube
    turned 2 degrees in 10 s of walking where it had turned 160.
    """
    from isaaclab_newton.sim.schemas import MujocoCollisionCfg

    for item in getattr(spawn, "assets_cfg", [spawn]):
        item.collision_props = [item.collision_props, MujocoCollisionCfg(condim=4)]


@configclass
class GrabStandTwistEnvCfg(GrabStandEnvCfg):
    """Task ``Scorbi-Grab-Stand-Twist``: Grab-Stand with contacts on the items that resist a twist."""

    def __post_init__(self):
        super().__post_init__()
        twist_contacts(self.scene.item.spawn)


@configclass
class GrabRoundStandTwistEnvCfg(GrabRoundStandEnvCfg):
    """Task ``Scorbi-Grab-Round-Stand-Twist``: Grab-Round-Stand with the same contacts."""

    def __post_init__(self):
        super().__post_init__()
        twist_contacts(self.scene.item.spawn)


# ── a hold that is seated at the grip point (research 0070) ───────────────
SEAT = 0.008  # m: the width of the bell. 6 mm off pays 0.57 of the reward, 10 mm 0.21, 16 mm 0.02


def held_seated(env, asset_cfg: SceneEntityCfg, height: float = LIFT, near: float = 0.04, width: float = SEAT) -> torch.Tensor:
    """While the item is held: 1 with its middle at the point between the fingers, falling off as a bell `width` wide.

    The hold pays the same anywhere within 40 mm of the grip point, and the kept grab holds its boxes 10 mm from it,
    mean. Handed to the walk (research 0069), items within 6 mm at the hand-over were carried for 10 s in 69% of tries,
    those 16 mm or more off in 30%.
    """
    gap = grip_to_item(env, asset_cfg).norm(dim=1)
    up = (item_rise(env) >= height) & (gap < near)
    return up.float() * torch.exp(-torch.square(gap / width))


@configclass
class GrabSeatRewardsCfg(GrabStandRewardsCfg):
    # As much again as standing pays: 6 a second with the item's middle at the grip point.
    held_seated = RewTerm(func=held_seated, weight=6.0, params={"asset_cfg": FOREARM})


@configclass
class GrabStandTwistSeatEnvCfg(GrabStandTwistEnvCfg):
    """Task ``Scorbi-Grab-Stand-Twist-Seat``: Grab-Stand-Twist, and a reward for holding the item at the grip point."""

    rewards: GrabSeatRewardsCfg = GrabSeatRewardsCfg()


# ── items whose contacts give less (research 0071) ────────────────────────
STIFF = 0.01  # s: the time constant of the items' contacts. The solver's default is 0.02; it takes none under twice its 5 ms step


def stiff_contacts(spawn, time_constant: float = STIFF) -> None:
    """Give every item's contacts a time constant of `time_constant` s (`mjc:solref`, damping ratio 1): they give half as much.

    A pinched item drifts in the claw at each step of a walk, and less on a stiffer contact (research 0067). Handed to
    the walk, the kept grab's boxes were carried for 10 s in 72% of tries on these contacts and in 48% on the default
    (research 0069).
    """
    from isaaclab_newton.sim.schemas import MujocoCollisionCfg

    for item in getattr(spawn, "assets_cfg", [spawn]):
        props = item.collision_props if isinstance(item.collision_props, list) else [item.collision_props]
        item.collision_props = [*props, MujocoCollisionCfg(solref=(time_constant, 1.0))]


@configclass
class GrabStandTwistSeatStiffEnvCfg(GrabStandTwistSeatEnvCfg):
    """Task ``Scorbi-Grab-Stand-Twist-Seat-Stiff``: Grab-Stand-Twist-Seat with the items' contacts at a time constant of 0.01 s."""

    def __post_init__(self):
        super().__post_init__()
        stiff_contacts(self.scene.item.spawn)


@configclass
class GrabRoundStandTwistSeatEnvCfg(GrabRoundStandTwistEnvCfg):
    """Task ``Scorbi-Grab-Round-Stand-Twist-Seat``: Grab-Round-Stand-Twist, and the reward for holding the item at the grip point."""

    rewards: GrabSeatRewardsCfg = GrabSeatRewardsCfg()


# ── a hold that is level (research 0072) ──────────────────────────────────
LEVEL_FULL = 0.5  # the sine of the tilt at which the reward is nothing: 30 degrees
LEVEL = 10.0  # degrees from level that the test counts as level


def body_tilt_sin(env) -> torch.Tensor:
    """The sine of the body's tilt from level: how much of gravity lies along the body's own floor plane. The test calls this too."""
    g = torch.nan_to_num(env.scene["robot"].data.projected_gravity_b.torch, nan=0.0)
    return g[:, :2].norm(dim=1).clamp(max=1.0)


def held_level(env, asset_cfg: SceneEntityCfg, height: float = LIFT, near: float = 0.04, full: float = LEVEL_FULL) -> torch.Tensor:
    """While the item is held and the body is up: 1 with the body level, falling in a straight line to 0 at a tilt of 30 degrees.

    The standing grabs hold with the body's origin 78 to 80 mm up and the body tilted 21 degrees to one side
    (research 0070): "standing" was paid by height alone. A straight line, because a bell around level pays nothing
    at 21 degrees and gives no way there. Times the height, so that a body lying level on its belly earns nothing.
    """
    up = (item_rise(env) >= height) & (grip_to_item(env, asset_cfg).norm(dim=1) < near)
    tall = ((base_height(env) - BELLY) / (STAND_HEIGHT - BELLY)).clamp(0.0, 1.0)
    return up.float() * tall * (1.0 - body_tilt_sin(env) / full).clamp(min=0.0)


@configclass
class GrabLevelRewardsCfg(GrabSeatRewardsCfg):
    # As much as standing and as the seat: 6 a second level, 1.7 at the 21 degrees the standing grabs hold at.
    held_level = RewTerm(func=held_level, weight=6.0, params={"asset_cfg": FOREARM})


@configclass
class GrabStandTwistSeatLevelEnvCfg(GrabStandTwistSeatEnvCfg):
    """Task ``Scorbi-Grab-Stand-Twist-Seat-Level``: Grab-Stand-Twist-Seat, and a reward for holding with the body level."""

    rewards: GrabLevelRewardsCfg = GrabLevelRewardsCfg()


@configclass
class GrabRoundStandTwistSeatLevelEnvCfg(GrabRoundStandTwistSeatEnvCfg):
    """Task ``Scorbi-Grab-Round-Stand-Twist-Seat-Level``: Grab-Round-Stand-Twist-Seat with the same reward."""

    rewards: GrabLevelRewardsCfg = GrabLevelRewardsCfg()


# ── the website's items (research 0074) ───────────────────────────────────
SITE_ITEMS = ITEMS + (  # what lies on the floor of the website's room (src/sim/home.ts of Autonomous-Robotics), each a box as there
    (0.0225, 0.0225, 0.0225, 0.008),  # the toy block
    (0.0225, 0.0225, 0.0225, 0.008),
    (0.140, 0.0095, 0.0095, 0.006),  # a ballpoint pen, three times so that sticks are 6 of the 16
    (0.140, 0.0095, 0.0095, 0.006),
    (0.140, 0.0095, 0.0095, 0.006),
    (0.120, 0.008, 0.008, 0.005),  # a pencil
    (0.120, 0.008, 0.008, 0.005),
    (0.120, 0.008, 0.008, 0.005),
)
STICK_YAW = 0.35  # rad: 20 degrees. How far from end-on a pen may lie when the grab starts.


@configclass
class GrabSiteEnvCfg(GrabStandTwistSeatLevelEnvCfg):
    """Task ``Scorbi-Grab-Site``: Grab-Stand-Twist-Seat-Level with the website's block, pen and pencil beside the eight boxes.

    A pen or pencil lies within 20 degrees of end-on, its middle where a box's would be; the policy is not told which
    item it has nor how it is turned. The items' contacts have a time constant of 0.01 s (the website's is 0.006 s,
    which a 5 ms step cannot take).
    """

    def __post_init__(self):
        super().__post_init__()
        self.scene.item.spawn = items_spawn(SITE_ITEMS)
        twist_contacts(self.scene.item.spawn)
        stiff_contacts(self.scene.item.spawn)
        self.events.reset_item.params["stick_yaw"] = STICK_YAW


# ── at the website's time step and item contacts (research 0084) ──────────
SITE_STIFF = 0.006  # s: the time constant of the website's item contacts (solref 0.006 1). A 2 ms step can take it; a 5 ms step cannot.


@configclass
class GrabSiteFineEnvCfg(GrabSiteEnvCfg):
    """Task ``Scorbi-Grab-Site-Fine``: Grab-Site simulated in 2 ms steps with the items' contacts at 0.006 s, as the website. The control step stays 20 ms."""

    def __post_init__(self):
        super().__post_init__()
        self.scene.item.spawn = items_spawn(SITE_ITEMS)
        twist_contacts(self.scene.item.spawn)
        stiff_contacts(self.scene.item.spawn, SITE_STIFF)
        self.sim.dt = 0.002
        self.decimation = 10
        self.sim.render_interval = self.decimation
        if getattr(self.scene, "contact_forces", None) is not None:
            self.scene.contact_forces.update_period = self.sim.dt



# ── a camera that cannot see the grab (research 0107) ─────────────────────
BLIND_OFF = (0.03, 0.015, 0.01)  # m ahead, to the side, up: how wrong the remembered place is when the grab starts
"""The lens is 105 mm over the floor and level, and sees no floor nearer than 230 mm (research 0106). The claw takes an
item 70 to 220 mm ahead of the body's origin: all of it under the view. So the grab starts from the last sighting,
carried over the last steps of the walk without odometry. A distance read from where a box's foot is in the picture is
off by 6% for a degree of tilt at 0.3 m (18 mm), and the steps after it add their own; the direction is good to a
fraction of a degree. Hence more ahead than to the side."""


def item_pos_blind(env, asset_cfg: SceneEntityCfg, covered: float = 0.04) -> torch.Tensor:
    """Where the item was seen when the try began, in the body's frame, for the whole try [m]; the grip point once the claw is around it.

    `item_pos_seen` follows the item and the body on every step, with a fixed error: a camera that sees the grab.
    This one does not see it. The place does not move when the body leans or the claw pushes the item.
    As `item_pos_seen_or_grip`, which robots are "covered" is decided by the true distance.
    """
    seen = item_pos_seen(env)
    kept = getattr(env, "_item_first_seen", None)
    kept = seen.clone() if kept is None else torch.where((env.episode_length_buf == 0)[:, None], seen, kept)
    env._item_first_seen = kept
    robot = env.scene[asset_cfg.name].data
    grip_b = torch.nan_to_num(quat_apply_inverse(robot.root_link_quat_w.torch, grip_pos_w(env, asset_cfg) - robot.root_link_pos_w.torch), nan=0.0)
    hidden = (grip_to_item(env, asset_cfg).norm(dim=1) < covered) & (env.episode_length_buf > 0)
    return torch.where(hidden[:, None], grip_b, kept)


@configclass
class GrabBlindObservationsCfg(GrabSeenObservationsCfg):
    @configclass
    class PolicyCfg(GrabSeenObservationsCfg.PolicyCfg):
        item_pos = ObsTerm(func=item_pos_blind, params={"asset_cfg": FOREARM})

    policy: PolicyCfg = PolicyCfg()


@configclass
class GrabSiteBlindEnvCfg(GrabSiteEnvCfg):
    """Task ``Scorbi-Grab-Site-Blind``: Grab-Site told only where the item was seen when the try began, off by up to 30 mm ahead, 15 mm to the side and 10 mm up."""

    observations: GrabBlindObservationsCfg = GrabBlindObservationsCfg()

    def __post_init__(self):
        super().__post_init__()
        self.events.sight.params["off_by"] = BLIND_OFF


BLIND_OFF_WIDE = (0.05, 0.025, 0.01)  # m ahead, to the side, up


@configclass
class GrabSiteBlindWideEnvCfg(GrabSiteBlindEnvCfg):
    """Task ``Scorbi-Grab-Site-Blind-Wide``: Grab-Site-Blind with the remembered place off by up to 50 mm ahead and 25 mm to the side (research 0107, added)."""

    def __post_init__(self):
        super().__post_init__()
        self.events.sight.params["off_by"] = BLIND_OFF_WIDE


BLIND_OFF_APPROACH = (0.05, 0.04, 0.02)  # m ahead, to the side, up: what a walk up to the item by a simulated detector leaves on robots that are not the model (research 0110)


@configclass
class GrabSiteBlindApproachEnvCfg(GrabSiteBlindEnvCfg):
    """Task ``Scorbi-Grab-Site-Blind-Approach``: Grab-Site-Blind with the remembered place off by up to 50 mm ahead, 40 mm to the side and 20 mm up (research 0111)."""

    def __post_init__(self):
        super().__post_init__()
        self.events.sight.params["off_by"] = BLIND_OFF_APPROACH


REACH_AHEAD, REACH_SIDE = (0.11, 0.21), (-0.055, 0.055)  # m: where the walk up to the item leaves it on robots that are not the model: 129 to 204 mm ahead and 53 mm right to 35 mm left in 98 tries of 100 (research 0111, results in 0108)


@configclass
class GrabSiteBlindReachEnvCfg(GrabSiteBlindApproachEnvCfg):
    """Task ``Scorbi-Grab-Site-Blind-Reach``: Grab-Site-Blind-Approach with the item 110 to 210 mm ahead and up to 55 mm to either side, not 110 to 180 and 40 (research 0112)."""

    def __post_init__(self):
        super().__post_init__()
        self.events.reset_item.params["ahead"] = REACH_AHEAD
        self.events.reset_item.params["side"] = REACH_SIDE


# ── the blind grab and round items (research 0116) ────────────────────────
@configclass
class GrabRoundBlindReachEnvCfg(GrabSiteBlindReachEnvCfg):
    """Task ``Scorbi-Grab-Round-Blind-Reach``: Grab-Site-Blind-Reach with the three balls and five rods of `ROUND` in place of the sixteen boxes.

    One run cannot have boxes and capsules (see `ROUND`), so this is a second task and, trained, perhaps a second network.
    A rod longer than 50 mm lies within 20 degrees of end-on, as the pen does; the shorter ones and the balls any way.
    """

    def __post_init__(self):
        super().__post_init__()
        self.scene.item.spawn = round_spawn()
        twist_contacts(self.scene.item.spawn)
        stiff_contacts(self.scene.item.spawn)
