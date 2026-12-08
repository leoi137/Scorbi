"""Carry, version 0: the walk's own task on a plane, with an item in the claw (research 0067).

A test's task. Nothing is trained in it yet. The question it is for: does the kept walk, which drives the 12 leg
joints and was trained with the arm in several poses and 8 g in the claw, keep walking and turning when the arm
holds a real item, and does the claw keep the item?

It is `Scorbi-Velocity-Flat-Remote` with three changes:
  - a 25 mm cube of 20 g is in every world, and every try starts with it between the fingers, the arm in the hand
    test's pose (pointing straight down in front of the standing body, the cube 30 mm over the floor);
  - the simulator's friction cone is the grab's (elliptic, impratio 100), without which no pinch holds (research 0046),
    and the cube's friction is the soft tip's 1.5;
  - the robot starts where its world starts, level and facing +x, so that the cube can be put in its claw.

The arm and the claw are held by the walk's own action term (`arm_target`), which the test sets.
"""

import isaaclab.sim as sim_utils
from isaaclab.assets import RigidObjectCfg
from isaaclab.managers import EventTermCfg as EventTerm
from isaaclab.utils import configclass

from .grab import ARM_AND_CLAW, HOLD_FRICTION, ITEM_MASS, ITEM_SIZE, items_spawn, reset_in_hand, round_spawn, twist_contacts
from .production import RemoteEnvCfg


@configclass
class CarryEnvCfg(RemoteEnvCfg):
    """Task ``Scorbi-Carry``: Flat-Remote with a 25 mm cube that starts in the claw, in the simulator that holds a pinch."""

    def __post_init__(self):
        super().__post_init__()
        self.scene.item = RigidObjectCfg(
            prim_path="{ENV_REGEX_NS}/Item",
            spawn=sim_utils.CuboidCfg(
                size=(ITEM_SIZE, ITEM_SIZE, ITEM_SIZE),
                rigid_props=sim_utils.UsdPhysicsRigidBodyCfg(),
                mass_props=sim_utils.MassCfg(mass=ITEM_MASS),
                collision_props=sim_utils.UsdPhysicsCollisionCfg(),
                physics_material=sim_utils.RigidBodyMaterialCfg(static_friction=HOLD_FRICTION, dynamic_friction=HOLD_FRICTION),
                visual_material=sim_utils.PreviewSurfaceCfg(diffuse_color=(1.0, 0.45, 0.40)),
            ),
            init_state=RigidObjectCfg.InitialStateCfg(pos=(0.15, 0.0, ITEM_SIZE / 2)),
        )
        self.sim.physics.solver_cfg.cone = "elliptic"
        self.sim.physics.solver_cfg.impratio = 100.0
        self.events.reset_base.params["pose_range"] = {}
        self.events.item_in_hand = EventTerm(func=reset_in_hand, mode="reset", params={"share": 1.0, "asset_cfg": ARM_AND_CLAW})


@configclass
class CarryItemsEnvCfg(CarryEnvCfg):
    """Task ``Scorbi-Carry-Items``: Carry with the grab's eight boxes, handed out as the grab's tasks hand them out, and contacts
    on them that resist a twist (research 0067). No try starts with the item in the claw: `check_carry.py --from_state` puts
    every robot and item where a grab's test left them (research 0069)."""

    def __post_init__(self):
        super().__post_init__()
        self.scene.item.spawn = items_spawn()
        twist_contacts(self.scene.item.spawn)
        self.events.item_in_hand = None


@configclass
class CarryRoundEnvCfg(CarryItemsEnvCfg):
    """Task ``Scorbi-Carry-Round``: the same with the grab's eight round items."""

    def __post_init__(self):
        super().__post_init__()
        self.scene.item.spawn = round_spawn()
        twist_contacts(self.scene.item.spawn)
