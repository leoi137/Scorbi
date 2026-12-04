"""Body of the scorpion spider v0.6: rounded chassis, battery door, deck, hub tray, fuse shelf, pebble head shell, eyes.
Robot frame, millimetres.

What changed from v0.4 (build-pack/, "Findings"): a ready-made 2S pack in a longer bay, charged outside the robot, so the
charge board, its shelf and its USB-C hole are gone; the battery door is held by flat-head M3 screws into captive nuts;
eight more deck screws beside the hips; a new deck layout, with the camera rails, a hub tray of lever connectors and a
fuse shelf on it; captive nuts for the head-shell screws; and a toggle switch with a battery rating on the back.

What changed from v0.5 (v0.6: no USB hub; the bus adapter takes 5 V into its own USB-C socket and talks to the brain's
UART by three jumper wires; parts drawn at their real sizes, see vendor.py):
- bus adapter turned 180 degrees on the same four posts: its USB-C, DC jack and screw terminal face the back, its motor
  sockets and UART pins the front
- fuse shelf: a notch over the adapter's front edge, so the motor plug and the three jumper plugs stand up through it;
  the 5 V converter now lies on the shelf's left half (where the USB hub was), with U+ and U- on top of it
- hub tray 3 mm higher (HUB_Z), so straight USB-C plugs and their cables pass under it
- motion sensor moved to the deck's left, long side front to back, out of the path of the brain's USB-C cables
- the tray's left front pad moved in to (-15.5, 2.5); the switch-wire slot (PASS) moved right, out from under the adapter's
  USB-C cable; the deck's converter tie slots are gone (the converter is on the shelf)

What changed in v0.8 (the Radxa Camera 8M 219 completely inside the head, no hood; see v08cam/cad_report_v08.md):
- head shell: the v0.6 outside is kept exactly; only the lens hole grows from 7.5 to 15 across (same centre). The v0.7 hood is gone.
  Inside, four M2 screw posts (14.8 long, 45 degree gussets) hold the camera with its lens front flush with the outside of the face
- the middle of the deck moves 7.6 mm toward the back to make room behind the camera: the bus adapter (and its plugs and jumpers),
  the fuse shelf with the converter, U+/U- and fuse bundle, and the hub tray; their posts on the deck move with them
- shelf: the notch is 0.5 mm wider on the left; its back-left post moves to (-53.8, 21.5), out of the brain's sound lead; the converter
  (and U+/U-) moves 4.3 mm right, clear of that post's screw head, and its tie slots follow
- cables re-routed: the brain's sound lead runs left at y 13 (R 15), the power lead goes straight over to U+/U-, the UART jumpers run
  back at x 4, and the camera ribbon goes up out of the socket, back over the fuse bundle and down at the right
"""
import math
from prim import *
from parts import *

SQ = math.sqrt(2) - 1

def octagon(inset=0.0):
    """Outline of the chassis: the head-shell rectangle with its four corners cut off square to each hip."""
    bx, by, c = BODY_X - inset, BODY_Y - inset, (C_FACE - inset) / N45
    q = [(bx, c - bx), (c - by, by)]
    return q + [(-x, y) for x, y in reversed(q)] + [(-x, -y) for x, y in q] + [(x, -y) for x, y in reversed(q)]

def in_hip(sx, sy, solid, z=0.0):
    """Place a solid drawn in a hip frame (x out along the diagonal, y across, z up from the floor)."""
    return place(solid, T(sx * HIP_X, sy * HIP_Y, z) @ Rz(math.atan2(sy, sx)))

def hip_point(sx, sy, x, y):
    """A point given in a hip frame, in robot coordinates (x, y)."""
    a = math.atan2(sy, sx)
    return (sx * HIP_X + x * math.cos(a) - y * math.sin(a), sy * HIP_Y + x * math.sin(a) + y * math.cos(a))

def panel_cuts(inset=0.0, z0=-10.0, z1=300.0):
    """Tools: everything outside the two flat eye panels (moved in by 'inset')."""
    out = []
    for s in (1, -1):
        n, d, P = panel(s)
        F = frame(((d - inset) * n[0], (d - inset) * n[1], 0), (n[0], n[1], 0), (-n[1], n[0], 0))
        out.append(place(box(0, 200, -200, 200, z0, z1), F))
    return out

def _loop(z):
    return cq.selectors.BoxSelector((-400, -400, z - 0.05), (400, 400, z + 0.05))

def chassis_block(inset, h, ch, fr, r=TUB_R):
    """Rounded octagon, standing on z = 0, with a 45 degree edge round the bottom and a round above that."""
    b = cq.Workplane("XY").polyline(octagon(inset)).close().extrude(h).edges("|Z").fillet(r)
    b = b.faces("<Z").edges().chamfer(ch)
    return b.edges(_loop(ch)).fillet(fr)

def pebble(inset, h, ch, fr):
    """Head shape: rounded in plan; the top edge starts at 45 degrees (it prints roof down) and then rounds into the wall."""
    b = cq.Workplane("XY").rect(2 * (BODY_X - inset), 2 * (BODY_Y - inset)).extrude(h).edges("|Z").fillet(R_CORNER - inset)
    b = b.faces(">Z").edges().chamfer(ch)
    return b.edges(_loop(h - ch)).fillet(fr)

# deck layout (robot x, y) -------------------------------------------------------------
# v0.8: the middle of the deck moves straight back (toward the tail) to make room for the camera behind the face. Each group keeps its own
# shape; only its position (and its posts on the deck) changes. 0.0 everywhere gives the v0.6/v0.7 layout.
ADAPTER_DY = 7.6                 # bus adapter, its 4 posts, its motor plugs and UART jumpers, and the shelf notch they stand up through
ADAPTER_DX = 0.0                 # (sideways move of the adapter; not used in v0.8)
SOUND_RUN_Y = 13.0               # v0.8: the brain's sound lead runs left under the hub tray at y 13 (v0.6: 14), bent R 15 (v0.6: R 16), so it stays
                                 # 1.0 mm clear of the adapter's DC jack, which has moved back with the adapter
SHELF_DY = 7.6                   # fuse shelf and its 4 posts, with the converter, U+/U- and the fuse bundle on it
HUB_DY = 7.6                     # hub tray with its connectors and capacitors, its 2 screw posts and its right pad (the left pad stays where
                                 # it is: it sits between the brain's two USB-C plugs)
NOTCH_LEFT = -17.5               # left edge of the shelf notch (v0.6: -17.0): 1.5 mm clear of the camera board's edge (x -16) as the shell comes down
SHELF_POST_BL = (-53.8, 21.5)    # v0.8: the shelf's back-left post. Moved back with the shelf (to y 17.9) it would stand in the brain's sound lead
                                 # (which runs left at y 13 under the tray), so it goes 3.3 mm further out and 3.6 mm further forward, clear of the sound
                                 # lead (1.1), of the hip deck-screw head at (-55.2, 32.4) and of the deck's hip cut-out. None: moves with the shelf
REG_DX = 4.3                     # v0.8: the converter (and U+/U- on it) moves 4.3 mm to the right, 1.1 mm clear of that post's screw head
CONV_TIE_X = (-36.0, -22.0)      # x of the converter's two tie-slot pairs (v0.6: -40, -21); -22 keeps the front slot clear of the notch
JUMP_X = 4.0                     # x where the UART jumper wires run back between the converter and the fuse bundle (v0.6: 2.5)
RADXA = (0.0, -42.0)             # Radxa Zero 3W, 65 x 30, holes 58 x 23 (M2.5). Long side across, pin rows toward the back, USB sockets toward the front
ADAPTER = (ADAPTER_DX, 39.5 - ADAPTER_DY)            # Waveshare Bus Servo Adapter (A), 42 x 33, long side across. Holes 37 x 28 (M2). v0.6: turned 180 degrees,
                                 # motor sockets and UART pins at the front edge (y = 56), USB-C, DC jack and screw terminal at the back edge (y = 23)
REG_B = (-28.5 + REG_DX, 38.0 - SHELF_DY)            # Hobbywing UBEC 3A (the 5 V converter), v0.6: flat on the fuse shelf's left half, long side across, tied down
                                 # through the shelf's left pair of tie slots. On the deck (v0.5) its real 51 mm length met a hip screw head
IMU = (-50.0, -15.0)             # Adafruit LSM6DS3TR-C (4503), 25.3 x 17.8. v0.6: on the deck's left, long side FRONT TO BACK (IMU_ALONG_Y), so the
IMU_ALONG_Y = True               # brain's USB-C cables can run under the hub tray. Holes 20.32 x 12.7
PASS = (23.0, -20.0)             # slot that takes the switch's wires (5 and 7) down to the belly. v0.6: moved right, out from under the adapter's USB-C cable
PASS_HALF = (8.0, 5.0)           # half sizes of that slot (v0.5: 9 x 5)
HUB = (0.0, 6.5 - HUB_DY)                 # hub tray: middle of its bays
HUB_Z = Z_LIDBASE + 13.0         # underside of the hub tray. v0.6: 3 mm higher, so USB-C plugs and their cables pass under it
HUB_TABS = [(35.6, -12.6 - HUB_DY), (-35.6, -12.6 - HUB_DY)]   # the hub tray's two screw tabs, toward the back
HUB_PADS = [(35.6, 17.0 - HUB_DY), (-15.5, 2.5)]      # and the two pads it rests on. v0.6: the left one moved in from (-35.6, 17), where the brain's
                                             # USB-C cables now pass; it sits between their two bends, under the wall between the left and middle bays
SHELF_Y0 = (22.0, 58.5)          # v0.6 shape (the outline is drawn here, then moved back by SHELF_DY)
SHELF_Y = (22.0 - SHELF_DY, 58.5 - SHELF_DY)           # fuse shelf: back and front edge. It sits over the bus adapter
SHELF_X = 57.0                   # half width at the back edge; the front corners follow the eye panels
SHELF_Z = Z_LIDBASE + 20.5       # underside of the fuse shelf
SHELF_POSTS = [(26.5 + ADAPTER_DX, 55.0 - SHELF_DY), (-26.5, 55.0 - SHELF_DY), (50.5, 25.5 - SHELF_DY), SHELF_POST_BL or (-50.5, 25.5 - SHELF_DY)]
SHELF_NOTCH = [(17.2 + ADAPTER_DX, 52.4 - ADAPTER_DY), (8.0 + ADAPTER_DX, 52.4 - ADAPTER_DY), (8.0 + ADAPTER_DX, 48.5 - ADAPTER_DY), (NOTCH_LEFT, 48.5 - ADAPTER_DY)]   # v0.6: notch in the shelf's front edge, open to the front: the two motor
                                 # sockets (x -15.6 to 7.0) and the three UART pins (x 9.6 to 14.7) stand under it; it steps back only where the fuse bundle is not
SHELF_TIES = [(x, y - SHELF_DY) for x in CONV_TIE_X for y in (28.0, 48.0)]          # converter: two cable ties across it, front to back (slots long in x)
SHELF_TIES_X = [(x, y - SHELF_DY) for x, y in ((6.0, 33.0), (6.0, 44.0), (50.0, 33.0), (50.0, 44.0))]              # v0.7 fuse bundle: two ties across it, left to right (slots long in y),
                                 # just outside its 8..48 footprint. v0.6's fuse slots (x 11 / 46, y 28 / 48) sat 4 mm INSIDE the bundle's footprint
                                 # (y 24..52), so a tie could not go round it
SPK_CRADLE = True                # v0.7: a saddle on the deck under the speaker. The head shell's speaker grooves are open at the bottom, so without it
                                 # the speaker slides out (or drops 6.5 mm onto the deck); now it stands in the saddle and the rails slide down over it
TIE_SLOTS = []                   # v0.6: the deck no longer carries the converter
LID_SCREW_Y = (-12.0, 12.0)
# v0.7 camera: Radxa Camera 8M 219 (32 x 32 board, lens 15.98 in front of it, holes 2.0 on 28 x 28; see radxa_cam.py). It no longer stands in
# rails on the deck: four M2 x 6 pan-head tapping screws hold its board to four posts on the inside of the head shell's face, and its lens
# passes through a 15 mm square opening in the face into a short hood. The board sits as far forward as the parts behind it allow:
# its socket (top edge, camera turned 180 degrees) and its back screw heads stay 1.0 mm in front of the motor plugs and UART jumper plugs (y = 56.0)
CAM_RAILS = False                # v0.6 deck rails for the Pi Camera 2: removed
CAM_FACE = 'v08'                 # v0.8 work: which camera face the head shell gets. 'v06': the v0.6 face (7.5 mm lens hole at CAM_Z, nothing inside);
                                 # 'v07': posts, 15 mm square opening and hood (v0.7); 'v08': see below
CAM_X = 0.0                      # v0.8: lens centre across (the v0.6 lens hole's centre) ...
CAM_LENS_Y = BODY_Y              # ... and the lens front: flush with the OUTSIDE of the face (nothing sticks out)
CAM_YF = CAM_LENS_Y - 15.98      # y of the camera board's FRONT face (= the posts' ends): 53.02. (v0.7: 62.6, with the lens 9.6 mm out in a hood)
CAM_HOLE_R = 7.5                 # v0.8 lens opening: round, 15 across (lens 14 + 0.5 each side), centred on the v0.6 7.5 mm hole
CAM_SHIM = 0.0                   # build fallback only (nominal 0): if the real lens stands d mm proud of the face (its front more than 15.98 above the
                                 # board's front face), put shims d thick between each post end and the board; the camera then sits d further back
CAM_FLIP = True                  # turned 180 degrees: ribbon socket at the TOP edge (picture turned 180 in software)
CAM_OPEN = 15.0                  # square opening in the face: 13.2 holder + 0.9 each side, 14 lens + 0.5 each side
CAM_POST_R = 2.4                 # the four screw posts, at +-14, +-14 round the lens centre (Radxa's 28 x 28 hole square)
HOOD_W = 18.0                    # lens hood: outside width and height (1.5 mm walls round the opening)
HOOD_RECESS = 1.0                # the lens front sits this far inside the hood's front edge
BROW_ANG = 50.0                  # the hood's top slopes back to the face at this angle from horizontal (45 is the print limit; 5 degrees of margin)
SPK_TAB = True                   # v0.7 check: a tab on the inside of the back wall, 0.3 mm over the speaker's top, so it cannot lift out of its saddle
NUT25_AF, NUT25_T = 5.0, 2.0     # M2.5 nut for the head-shell screws
# eight more deck screws, beside the hips (v0.5): two per hip, either side of the turn motor's tail
HIP_POSTS = [hip_point(sx, sy, -18.0, s * 14.0) for sx, sy in LEGS for s in (1, -1)]
TUB_BOSS = [(BODY_X - WALL - 3.1, 0), (-(BODY_X - WALL - 3.1), 0), (20.0, 64.3), (-20.0, 64.3), (20.0, -64.3), (-20.0, -64.3)] + HIP_POSTS
# battery bay: takes a ready-made 2S pack up to 74 x 43 x 24 mm (ZOHD Lionpack 3500 mAh is 72 x 38 x 19.5)
DOOR_GAP = 0.5                   # the door is this much smaller than the opening, all round
TRAY = (21.5, 37.0, 10.4)        # cradle for the pack: half width, half length between its end lips, wall height
DOOR = (TRAY[0] + 2.0, 45.5)     # half width, half length of the door plate
BATT_OPEN = (DOOR[0] + DOOR_GAP, DOOR[1] + DOOR_GAP)   # half width, half length of the battery opening in the belly
BAR_Y = (TRAY[1] + 1.4 + 0.3, 48.7)   # two bars cross the opening inside the chassis, one at each end; the door screws into nuts in them
BAR_Z = (1.2, 7.8)               # bar: gap above the door plate (2.8 mm above the print bed), and its top, both measured from the belly floor.
                                 # Pads on the door fill the gap, so the door stops flush when its screws are tight
NUT_Z = 2.6                      # M3 nut slot in each bar, from the belly floor
NUT_AF, NUT_T = 5.5, 2.4         # M3 nut: across flats, thickness. NUT_AF is the width of every M3 nut slot (raise it by 0.2 if a nut will not go in)
M3_CLEAR = 1.7                   # M3 clearance radius
CSK3_R = 2.85                    # countersink for a flat-head M3 (5.6 head)
DOOR_SCREWS = [(12.0, 41.7), (-12.0, 41.7), (12.0, -41.7), (-12.0, -41.7)]   # M3 x 8 flat-head machine screws, from below, into M3 nuts
PACK_Z = Z_BELLY + WALL + 0.2    # underside of the pack, in the door's cradle
TIE_BRIDGES = [(sx * 31.0, sy * 12.0) for sx in (1, -1) for sy in (1, -1)]   # belly floor: the main fuse is tied at the left, the alarm at the right
SMILE = (0.0, 92.0, 10.0, 48.0, 1.6)   # centre x, centre z, radius, half angle, slot width

def tub(inside=True):
    """Chassis. Rounded belly, four pads that seat the hip turn motors, 14 posts for the deck screws, open top. Prints belly down.
    inside=False leaves out what the closed robot hides (posts, bars, tie bridges): a lighter mesh for the website."""
    h = Z_DECK - Z_BELLY
    outer = cut(chassis_block(0, h, TUB_CH, TUB_FR), *panel_cuts(0)).translate((0, 0, Z_BELLY))
    inner = cut(chassis_block(WALL, h, TUB_CH - WALL + WALL * SQ, TUB_FR - WALL, r=TUB_R - WALL), *panel_cuts(WALL)).translate((0, 0, Z_BELLY + WALL))
    shell = outer.cut(inner)
    adds, tools = [], []
    for sx, sy in LEGS:
        for y0, y1 in ((4.4, MW / 2 + 0.6), (-MW / 2 - 0.6, -4.4)):                  # two rails, one under each screw
            adds.append(in_hip(sx, sy, box(-TAIL - 1.5, -SETBACK, y0, y1, Z_BELLY + 0.5, HIP_Z - FACE)))
        tools.append(in_hip(sx, sy, box(-SETBACK - WALL - 2, HEAD + 6, -MW / 2 - 0.3, MW / 2 + 0.3, HIP_Z - FACE, Z_DECK + 1)))   # slot for the motor case
        for y in (HOLE_X, -HOLE_X):
            tools.append(in_hip(sx, sy, cyl('z', -HOLE_TAIL, y, M2_CLEAR, Z_BELLY - 1, HIP_Z - FACE + 0.1)))
            tools.append(in_hip(sx, sy, cyl('z', -HOLE_TAIL, y, 2.3, Z_BELLY - 1, HIP_Z - FACE - 3.0)))                         # deep counterbore: 3 mm left under the motor, so an M2 x 6 goes 3.0 mm in
    battery_opening = box(-BATT_OPEN[0], BATT_OPEN[0], -BATT_OPEN[1], BATT_OPEN[1], Z_BELLY - 1, Z_BELLY + WALL + 1)
    if not inside:
        return cut(union(shell, *adds).intersect(outer), *tools, battery_opening)
    for x, y in TUB_BOSS:
        adds.append(cyl('z', x, y, 3.5, Z_BELLY + 0.5, Z_DECK))
        tools.append(cyl('z', x, y, M25_PILOT, Z_DECK - 10, Z_DECK + 0.1))
    zf = Z_BELLY + WALL                                                             # belly floor, inside
    for s in (1, -1):                                                              # two bars across the battery opening: the door screws into nuts in them
        y0, y1 = sorted((s * BAR_Y[0], s * BAR_Y[1]))
        adds.append(box(-BATT_OPEN[0] - 4, BATT_OPEN[0] + 4, y0, y1, zf + BAR_Z[0], zf + BAR_Z[1]))
        for sx in (1, -1):
            x0, x1 = sorted((sx * (BATT_OPEN[0] + 0.2), sx * (BATT_OPEN[0] + 4)))
            adds.append(box(x0, x1, y0, y1, zf - 0.1, zf + BAR_Z[0] + 0.1))             # feet at the sides of the opening
        f0, f1 = sorted((s * (BATT_OPEN[1] + 0.2), s * BAR_Y[1]))
        adds.append(box(-BATT_OPEN[0] - 4, BATT_OPEN[0] + 4, f0, f1, zf - 0.1, zf + BAR_Z[0] + 0.1))   # foot beyond the end of the opening
    for x, y in DOOR_SCREWS:
        tools.append(cyl('z', x, y, M3_CLEAR, zf + BAR_Z[0] - 0.1, zf + BAR_Z[1] + 0.1))
        s = 1 if y > 0 else -1
        y0, y1 = sorted((s * (BAR_Y[0] - 0.1), y + s * (NUT_AF / math.sqrt(3) + 0.2)))
        tools.append(box(x - NUT_AF / 2, x + NUT_AF / 2, y0, y1, zf + NUT_Z, zf + NUT_Z + NUT_T + 0.2))   # nut slot, open to the battery opening
    for x, y in TIE_BRIDGES:                                                        # little bridges a cable tie passes under
        adds.append(box(x - 1.5, x + 1.5, y - 4.0, y + 4.0, zf - 0.1, zf + 3.0))
        tools.append(box(x - 1.6, x + 1.6, y - 2.2, y + 2.2, zf - 0.2, zf + 1.6))
    tools.append(battery_opening)
    return cut(union(shell, *adds).intersect(outer), *tools)

def deck(inside=True):
    """Flat plate over the chassis. Clamps the four hip turn motors from above and carries the electronics. Prints flat.
    inside=False is just the plate, as seen from outside the closed robot: a lighter mesh for the website."""
    z0, z1 = Z_DECK, Z_LIDBASE
    plate = cq.Workplane("XY").polyline(octagon()).close().extrude(z1 - z0).edges("|Z").fillet(TUB_R)
    plate = cut(plate, *panel_cuts(0)).translate((0, 0, z0))
    adds, tools = [], []
    for sx, sy in LEGS:
        tools.append(in_hip(sx, sy, box(PLUG_END, HEAD + 6, -MW / 2 - 4, MW / 2 + 4, z0 - 1, z1 + 1)))                       # keep clear of the idler horn, the fork and the two sockets on top of the motor
        for y in (HOLE_X, -HOLE_X):
            tools.append(in_hip(sx, sy, cyl('z', -HOLE_TAIL, y, M2_CLEAR, z0 - 1, z1 + 1)))                                 # M2 x 6 pan-head: 4.0 mm into the motor
    if not inside:
        return cut(plate, *tools)
    for x, y in TUB_BOSS:
        tools.append(cyl('z', x, y, M25_CLEAR, z0 - 1, z1 + 1))
    def post(x, y, r, h, pilot, r_top=None):
        if r_top is None:
            adds.append(cyl('z', x, y, r, z1 - 0.1, z1 + h))
        else:                                                                      # tall posts flare out at the foot
            adds.append(cq.Workplane("XY").add(cq.Solid.makeCone(r, r_top, h + 0.1, cq.Vector(x, y, z1 - 0.1), cq.Vector(0, 0, 1))))
        if pilot:                                                                  # short posts: the pilot goes on through the deck, so the screw never meets solid plastic
            tools.append(cyl('z', x, y, pilot, z1 - 2.5 if h < 9.0 else z1 + h - 9.0, z1 + h + 0.1))
    for sx in (29.0, -29.0):                                                       # brain: M2.5 x 6
        for sy in (11.5, -11.5):
            post(RADXA[0] + sx, RADXA[1] + sy, 3.0, 4.0, M25_PILOT)
    for sx in (18.5, -18.5):                                                       # bus adapter: M2 x 6
        for sy in (14.0, -14.0):
            post(ADAPTER[0] + sx, ADAPTER[1] + sy, 2.4, 3.0, M2_PILOT)
    hx, hy = (6.35, 10.16) if IMU_ALONG_Y else (10.16, 6.35)                     # motion sensor's hole pattern, half sizes in x and y
    for k, (sx, sy) in enumerate(((1, 1), (-1, -1), (1, -1), (-1, 1))):            # motion sensor: four posts, M2 x 6 into two opposite corners
        post(IMU[0] + sx * hx, IMU[1] + sy * hy, 1.8, 2.5, M2_PILOT if k < 2 else None)
    for x, y in HUB_TABS:                                                           # hub tray: two posts (M2.5 x 6) and two pads
        post(x, y, 3.0, HUB_Z - z1, M25_PILOT)
    for x, y in HUB_PADS:
        post(x, y, 3.0, HUB_Z - z1, None)
    for x, y in SHELF_POSTS:                                                        # fuse shelf: four tall posts (M2.5 x 8)
        post(x, y, 5.0, SHELF_Z - z1, M25_PILOT, r_top=3.2)
    for x, y in TIE_SLOTS:
        tools.append(box(x - 0.8, x + 0.8, y - 2.0, y + 2.0, z0 - 1, z1 + 1))
    tools.append(box(PASS[0] - PASS_HALF[0], PASS[0] + PASS_HALF[0], PASS[1] - PASS_HALF[1], PASS[1] + PASS_HALF[1], z0 - 1, z1 + 1))
    if SPK_CRADLE:                                                                 # v0.7 speaker saddle: the speaker's lower rim sits in it, 0.3 clear
        ys0 = -BODY_Y + LW + 1.2                                                   # speaker front... back face 1.2 from the back wall, 5.2 thick
        adds.append(box(-6.0, 6.0, ys0, ys0 + 5.2 + 1.2, z1 - 0.1, SPK_Z - 14.0 + 3.5))
        tools.append(cyl('y', 0, SPK_Z, 14.3, ys0 - 0.1, ys0 + 5.2 + 0.2))
    if CAM_RAILS:                                                                  # v0.6 camera rails (Pi Camera 2). v0.7: off, the camera is screwed to the head shell
        yi = BODY_Y - LW                                                          # inner face of the head shell's front wall
        for s in (1, -1):
            x0, x1 = sorted((s * 11.3, s * 14.3))
            adds.append(box(x0, x1, yi - 8.0, yi - 0.6, z1 - 0.1, CAM_Z + 16.0))
            g0, g1 = sorted((s * 11.2, s * 12.8))
            tools.append(box(g0, g1, yi - 6.95, yi - 5.45, CAM_Z - 9.5, CAM_Z + 16.1))                            # groove for the 25 mm wide, 1.0 mm thick board: 0.25 each side
            f0, f1 = sorted((s * 11.3, s * 16.5))                                                                 # stops short of the deck screw heads at x = +-20
            adds.append(cq.Workplane("XZ").polyline([(f0, z1 - 0.1), (f1, z1 - 0.1), (f0, z1 + 7.0)]).close().extrude(-5.0).translate((0, yi - 6.4, 0)) if s > 0
                        else cq.Workplane("XZ").polyline([(f1, z1 - 0.1), (f0, z1 - 0.1), (f1, z1 + 7.0)]).close().extrude(-5.0).translate((0, yi - 6.4, 0)))   # gusset on the outside of each rail
    for s in (1, -1):                                                              # blocks the head shell screws into: an M2.5 nut drops into each from the top
        for y in LID_SCREW_Y:
            xo = s * (BODY_X - LW - 0.3)
            x0, x1 = sorted((xo, xo - s * 8.0))
            adds.append(box(x0, x1, y - 4, y + 4, z1 - 0.1, z1 + 9))
            tools.append(cyl('x', y, z1 + 4.5, M25_CLEAR, x0 - 0.1, x1 + 0.1))
            xn = xo - s * 3.5
            tools.append(box(xn - NUT25_T / 2 - 0.15, xn + NUT25_T / 2 + 0.15, y - NUT25_AF / math.sqrt(3) - 0.2, y + NUT25_AF / math.sqrt(3) + 0.2,
                             z1 + 4.5 - NUT25_AF / 2 - 0.1, z1 + 9.1))
    return cut(union(plate, *adds), *tools)

# hub tray: eight lever connectors (Wago 221) stand in three bays, wire holes up ------------------
WAGO = {2: (13.1, 8.1, 18.7), 3: (18.6, 8.1, 18.7), 5: (29.8, 8.1, 18.7)}   # width, thickness, depth (Wago 221-412/413/415)
HUB_BAY = (31.0, 25.0)           # inside of one bay: across, front to back (three 5-way side by side)
HUB_T, HUB_FLOOR, HUB_H = 1.2, 1.6, 14.0
HUB_STUB = 4.0                   # the walls between bays are stubs this long at the front and back: they keep each bay's connectors apart

def hub_tray():
    """Three bays side by side: data (left), ground (middle), plus (right); two screw tabs at the back.
    A window under each bay saves plastic. Prints flat plate down, walls up."""
    bx, by = HUB_BAY
    n = 3
    L = n * bx + (n + 1) * HUB_T
    yc = HUB[1]
    y0, y1 = yc - by / 2 - HUB_T, yc + by / 2 + HUB_T
    p = [box(-L / 2, L / 2, y0, y1, HUB_Z, HUB_Z + HUB_H)]
    tools = [box(-L / 2 + HUB_T, L / 2 - HUB_T, yc - by / 2, yc + by / 2, HUB_Z + HUB_FLOOR, HUB_Z + HUB_H + 0.1)]
    for k in range(1, n):                                                          # stubs between the bays
        x = -L / 2 + HUB_T / 2 + k * (bx + HUB_T)
        for ya, yb in ((yc - by / 2 - 0.1, yc - by / 2 + HUB_STUB), (yc + by / 2 - HUB_STUB, yc + by / 2 + 0.1)):
            p.append(box(x - HUB_T / 2, x + HUB_T / 2, ya, yb, HUB_Z + HUB_FLOOR - 0.1, HUB_Z + HUB_H))
    for k in range(n):                                                             # a window under each bay
        xm = -L / 2 + HUB_T + k * (bx + HUB_T) + bx / 2
        tools.append(box(xm - 10.0, xm + 10.0, yc - 6.0, yc + 6.0, HUB_Z - 0.1, HUB_Z + HUB_FLOOR + 0.1))
    for x, y in HUB_TABS:
        p.append(box(x - 5, x + 5, y - 4, y0 + 0.1, HUB_Z, HUB_Z + HUB_FLOOR))
        tools.append(cyl('z', x, y, M25_CLEAR, HUB_Z - 0.1, HUB_Z + HUB_FLOOR + 0.1))
    body = cut(p[0], *tools[:1])
    return cut(union(body, *p[1:]), *tools[1:])

def shelf_outline(notch=False):
    """Plan of the fuse shelf: back edge across the deck, front corners cut along the eye panels (2 mm inside the head shell).
    notch=True adds the v0.6 notch in the front edge (SHELF_NOTCH). v0.8: the outline keeps its v0.6 shape and moves back by SHELF_DY."""
    n, d, _P = panel(1)
    dn = d - LW - 2.0
    y0, y1 = SHELF_Y0
    xf = (dn - n[1] * y1) / n[0]                                                   # front corner, on the panel line (v0.6 place)
    ys = (dn - n[0] * SHELF_X) / n[1]                                              # where the panel line meets the side
    nt = [(x, y + SHELF_DY) for x, y in SHELF_NOTCH]                               # notch in the shelf's own (v0.6) coordinates
    front = [(xf, y1)] + ([(nt[0][0], y1)] + nt + [(nt[-1][0], y1)] if notch else []) + [(-xf, y1)]
    pts = [(-SHELF_X, y0), (SHELF_X, y0), (SHELF_X, ys)] + front + [(-SHELF_X, ys)]
    return [(x, y - SHELF_DY) for x, y in pts]

def shelf():
    """Fuse shelf on four tall posts over the bus adapter: the five chain fuses tied on the right half, the 5 V converter
    (with U+ and U- on it) on the left half. A notch in the front edge lets the adapter's motor plug and its three UART
    jumper plugs stand up through the shelf. Prints flat plate down, rim up."""
    pts = shelf_outline()
    z0 = SHELF_Z
    plate = cq.Workplane("XY").polyline(shelf_outline(notch=True)).close().extrude(2.0).translate((0, 0, z0))
    inner = cq.Workplane("XY").polyline(pts).close().offset2D(-1.6).extrude(3.1).translate((0, 0, z0 + 2.0))
    rim = cq.Workplane("XY").polyline(pts).close().extrude(3.0).translate((0, 0, z0 + 2.0)).cut(inner)
    (xr, yr), (_x, _y), (_x2, _y2), (xl, yb) = SHELF_NOTCH
    rim = rim.cut(box(xl, xr, yb - 0.1, SHELF_Y[1] + 1, z0 + 1.9, z0 + 5.1))       # the rim opens over the notch...
    adds = [box(xl - 1.6, xl, yb - 0.01, SHELF_Y[1] - 0.8, z0 + 1.9, z0 + 5.0),        # ...and runs down both sides of it, so each front finger stays stiff
            box(xr, xr + 1.6, yr - 0.01, SHELF_Y[1] - 0.8, z0 + 1.9, z0 + 5.0)]
    tools = [cyl('z', x, y, M25_CLEAR, z0 - 0.1, z0 + 5.1) for x, y in SHELF_POSTS]
    tools += [cyl('z', x, y, 3.0, z0 + 2.0, z0 + 5.1) for x, y in SHELF_POSTS]    # the rim stops round each screw, so its head seats on the plate
    for x, y in SHELF_TIES:                                                        # pairs of slots for cable ties
        tools.append(box(x - 2.0, x + 2.0, y - 0.8, y + 0.8, z0 - 0.1, z0 + 2.1))
    for x, y in SHELF_TIES_X:                                                      # v0.7: fuse bundle ties, left to right
        tools.append(box(x - 0.8, x + 0.8, y - 2.0, y + 2.0, z0 - 0.1, z0 + 2.1))
    for x in (-4.0, 4.0):                                                          # gaps in the back rim for the leads
        tools.append(box(x - 3.0, x + 3.0, SHELF_Y[0] - 0.1, SHELF_Y[0] + 1.7, z0 + 2.0, z0 + 5.1))
    return cut(union(plate, rim, *adds), *tools)

def lid():
    """Head shell: a pebble with two flat eye panels, the roof that carries the shoulder, and arches over the four hips.
    Prints roof down, no supports."""
    h = Z_TOP - Z_LIDBASE
    outer = cut(pebble(0, h, TOP_CH, TOP_R), *panel_cuts(0)).translate((0, 0, Z_LIDBASE))
    inner = cut(pebble(LW, h - ROOF, TOP_CH - ROOF + LW * SQ, TOP_R - LW), *panel_cuts(LW)).translate((0, 0, Z_LIDBASE))
    shell = outer.cut(inner)
    adds, tools = [], []
    for sx, sy in LEGS:                                                            # arch over each hip
        tools.append(place(box(C_FACE, 160, -90, 90, Z_LIDBASE - 1, Z_NOTCH), Rz(math.atan2(sy, sx))))
    yf, yb = BODY_Y, -BODY_Y
    # face: a shallow seat for each eye, and (v0.7) the camera's posts, opening and hood
    for s in (1, -1):
        tools.append(place(cyl('z', 0, 0, 20.7, -0.4, 2.0), panel_frame(s, EYE_Z)))
    yi_f = yf - LW
    hood = None
    if CAM_FACE == 'v06':                                                          # v0.6: the Pi Camera 2 stood in rails on the deck; a 7.5 mm hole
        tools.append(cyl('y', 0, CAM_Z, 3.75, yf - LW - 1, yf + 1))
    if CAM_FACE == 'v07':
        # v0.7 camera: four screw posts on the inside of the face, each with a 45 degree gusset on its upper side (the shell prints roof down, so
        # that side faces the bed); a square opening through the face; the hood is added after the outside trim (below)
        for sx in (1, -1):
            for sz in (1, -1):
                px, pz = sx * 14.0, CAM_Z + sz * 14.0
                adds.append(cyl('y', px, pz, CAM_POST_R, CAM_YF, yi_f + 0.3))
                run = yi_f + 0.3 - CAM_YF
                adds.append(cq.Workplane("YZ").polyline([(CAM_YF, pz), (CAM_YF, pz + CAM_POST_R), (yi_f + 0.3, pz + CAM_POST_R + run), (yi_f + 0.3, pz)]).close()
                            .extrude(2 * CAM_POST_R).translate((px - CAM_POST_R, 0, 0)))
                tools.append(cyl('y', px, pz, M2_PILOT, CAM_YF - 0.1, yi_f))                     # M2 x 6 tapping: 1.6 board + 4.4 into the post; stops at the wall
        hood_front = CAM_YF + 15.98 + HOOD_RECESS
        ho = HOOD_W / 2; ht = CAM_Z + ho
        hood = union(box(-ho, ho, yi_f + 0.2, hood_front, CAM_Z - ho, ht),
                     cq.Workplane("YZ").polyline([(yi_f + 0.2, ht - 0.1), (hood_front, ht - 0.1), (yi_f + 0.2, ht + (hood_front - yi_f - 0.2) * math.tan(math.radians(BROW_ANG)))]).close()
                     .extrude(2 * ho).translate((-ho, 0, 0)))                                     # brow: the hood's top slopes back to the face at BROW_ANG
        co = CAM_OPEN / 2
        tools.append(box(-co, co, yi_f - 0.5, hood_front + 1, CAM_Z - co, CAM_Z + co))           # opening: a 15 mm bridge in print, no support
    if CAM_FACE == 'v08':
        # v0.8 camera: the v0.6 face is kept; only its lens hole grows from 7.5 to 15 across (same centre). Inside, four M2 screw posts reach
        # back from the face to the camera board (14.8 long), each with a 45 degree gusset on its upper side (the shell prints roof down)
        for sx in (1, -1):
            for sz in (1, -1):
                px, pz = CAM_X + sx * 14.0, CAM_Z + sz * 14.0
                adds.append(cyl('y', px, pz, CAM_POST_R, CAM_YF, yi_f + 0.3))
                run = yi_f + 0.3 - CAM_YF
                adds.append(cq.Workplane("YZ").polyline([(CAM_YF, pz), (CAM_YF, pz + CAM_POST_R), (yi_f + 0.3, pz + CAM_POST_R + run), (yi_f + 0.3, pz)]).close()
                            .extrude(2 * CAM_POST_R).translate((px - CAM_POST_R, 0, 0)))
                tools.append(cyl('y', px, pz, M2_PILOT, CAM_YF - 0.1, CAM_YF + 6.0))           # M2 x 6 tapping: 1.6 board + 4.4 into the post (pilot 6.0 deep)
        tools.append(cyl('y', CAM_X, CAM_Z, CAM_HOLE_R, yi_f - 1, yf + 1))
    def ease(x0, x1, ywall, depth, zend, inward):
        """Cut the roof-side end of a rail at 45 degrees so it prints without support (the shell prints roof down)."""
        yin = ywall + inward * (depth + 0.1)
        tri = cq.Workplane("YZ").polyline([(yin, zend + 0.1), (yin, zend - depth - 0.1), (ywall, zend + 0.1)]).close().extrude(x1 - x0 + 0.2).translate((x0 - 0.1, 0, 0))
        tools.append(tri)
    for s in (1, -1):
        ease(*sorted((s * 15.3, s * 17.8)), yb + LW, 9.0, 112.0, 1)
    # the switch sits where the back wall starts to curve: a boss inside and a flat facet outside give its nut a square seat
    sx, sz, _sr = SWITCH
    adds.append(box(sx - 10.5, sx + 10.5, yb, SWITCH_PANEL_Y, sz - 12.0, sz + 14.0))
    ease(sx - 10.5, sx + 10.5, yb + LW, SWITCH_PANEL_Y - (yb + LW), sz + 14.0, 1)
    cx, cy = BODY_X - R_CORNER, BODY_Y - R_CORNER
    xe = abs(sx) + SWITCH_SEAT
    y_face = -(cy + math.sqrt(R_CORNER ** 2 - (xe - cx) ** 2)) if xe > cx else yb
    tools.append(cyl('y', sx, sz, SWITCH_SEAT, yb - 5, y_face))
    # roof: shoulder mount bosses, cable hole, sound holes over the two microphones
    zr = Z_TOP - ROOF
    for x, y in SH_MOUNT:
        adds.append(cyl('z', x, SH_Y + y, 3.4, zr - 6.0, zr + 0.1))
        tools.append(cyl('z', x, SH_Y + y, M25_PILOT, zr - 6.1, Z_TOP + 1))
    for s in (1, -1):
        for dx, dy in ((0, 0), (3, 0), (-3, 0), (0, 3), (0, -3)):
            tools.append(cyl('z', s * MIC[0] + dx, MIC[1] + dy, 0.8, zr - 1, Z_TOP + 1))
    tools.append(cyl('z', 0, SH_Y - 37.0, 4.5, zr - 1, Z_TOP + 1))
    for s in (1, -1):                                                              # ribs under the roof, from the shoulder screws toward the face
        adds.append(box(s * 18.0 - 1.0, s * 18.0 + 1.0, SH_Y - 52.0, BODY_Y - 15.5, zr - 6.0, zr + 0.1))
    adds.append(box(-19.0, 19.0, SH_Y - 28.0, SH_Y - 26.0, zr - 6.0, zr + 0.1))
    # back wall: speaker rails and grille, the switch's round hole
    yi = yb + LW
    for s in (1, -1):
        x0, x1 = sorted((s * 15.3, s * 17.8))
        adds.append(box(x0, x1, yi - 0.6, yi + 9.0, Z_LIDBASE + 8, 112.0))
        g0, g1 = sorted((s * 14.0, s * 16.2))
        tools.append(box(g0, g1, yi + 1.0, yi + 7.6, Z_LIDBASE + 7, 111.0))
    if SPK_TAB:                                                                    # speaker hold-down: 0.3 above the speaker's top, 45 degree gusset above it
        zt0 = SPK_Z + 14.0 + 0.3; dep = 7.6
        adds.append(cq.Workplane("YZ").polyline([(yi - 0.3, zt0), (yi + dep, zt0), (yi + dep, zt0 + 1.5), (yi - 0.3, zt0 + 1.5 + dep + 0.3)]).close()
                    .extrude(8.0).translate((-4.0, 0, 0)))
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i) + abs(j) <= 3:
                tools.append(cyl('y', i * 4.2, SPK_Z + j * 4.2, 1.1, yb - 1, yb + LW + 1))
    tools.append(cyl('y', SWITCH[0], SWITCH[1], SWITCH[2], yb - 3, SWITCH_PANEL_Y + 1))   # toggle switch: its threaded neck comes through from inside
    # sides: screws into the nuts in the deck, vents
    for s in (1, -1):
        for y in LID_SCREW_Y:
            tools.append(cyl('x', y, Z_LIDBASE + 4.5, M25_CLEAR, BODY_X - LW - 1, BODY_X + 1) if s > 0 else cyl('x', y, Z_LIDBASE + 4.5, M25_CLEAR, -BODY_X - 1, -BODY_X + LW + 1))
        for k in range(4):
            y = -20.0 + k * 7.0
            tools.append(box(BODY_X - LW - 1, BODY_X + 1, y - 1.0, y + 1.0, 96.0, 110.0) if s > 0 else box(-BODY_X - 1, -BODY_X + LW + 1, y - 1.0, y + 1.0, 96.0, 110.0))
    body = union(shell, *adds).intersect(outer)
    return cut(union(body, hood) if hood is not None else body, *tools)

SPK_Z = 97.0                     # speaker centre height on the back wall
MIC = (29.0, -22.0)              # the two groups of five sound holes in the roof (x is +-); the sound card is taped under the left one
SWITCH = (-30.0, 104.0, 6.1)     # toggle switch (Cole Hersee 5582): x, height, radius of its hole. The switch's neck is 15/32 in (11.9 mm)
SWITCH_SEAT = 9.0                # radius of the flat facet its nut and lock washer seat on
SWITCH_PANEL_Y = -63.0           # inner face of the boss the switch body presses against: the panel is about 4.4 mm thick (the switch takes up to 6.35)
BLUSH = (4.4, 2.2)               # cheek: half width, half height
BLUSH_Z, BLUSH_S = 82.5, -17.0   # height, and how far it sits toward the nose from the middle of the eye panel

def eye(r=EYE_R, sink=EYE_SINK, lip=0.4):
    """Glossy black dome. Flat back sits in the seat on the head shell. Local frame: dome along +z. Prints flat side down."""
    rb = math.sqrt(r * r - sink * sink)
    m = (math.atan2(sink, rb) + math.pi / 2) / 2
    prof = (cq.Workplane("XY").moveTo(0, -lip).lineTo(rb, -lip).lineTo(rb, 0)
            .threePointArc((r * math.cos(m), -sink + r * math.sin(m)), (0, r - sink)).close())
    return prof.revolve(360, (0, 0, 0), (0, 1, 0)).rotate((0, 0, 0), (1, 0, 0), 90)

def battery_door():
    """Belly door and cradle for a ready-made 2S pack. It goes in from below and four flat-head M3 screws hold it to nuts in
    the two bars in the chassis. Prints plate down, no supports."""
    z0, zf = Z_BELLY, Z_BELLY + WALL
    hx, hy = DOOR
    p = [cq.Workplane("XY").rect(2 * hx, 2 * hy).extrude(WALL).edges("|Z").fillet(1.5).translate((0, 0, z0))]
    w, l, h = TRAY
    for s in (1, -1):
        x0, x1 = sorted((s * w, s * (w + 1.6)))
        p.append(box(x0, x1, -l - 1.4, l + 1.4, zf - 0.1, zf + h))                    # side walls
        y0, y1 = sorted((s * l, s * (l + 1.4)))
        p.append(box(-w - 1.6, w + 1.6, y0, y1, zf - 0.1, zf + h))                    # end lips, just inside the chassis bars
    for x, y in DOOR_SCREWS:                                                          # pads under the bars: the door stops flush, and the countersinks have plastic under them
        p.append(cyl('z', x, y, 3.6, zf - 0.1, zf + BAR_Z[0]))
    tools = []
    for x, y in DOOR_SCREWS:
        tools += [cyl('z', x, y, M3_CLEAR, z0 - 0.1, zf + 0.1), cone('z', x, y, CSK3_R, M3_CLEAR, z0 - 0.01, z0 + CSK3_R - M3_CLEAR)]
    for s in (1, -1):                                                                 # slots for a cable tie round the pack
        x0, x1 = sorted((s * (w - 2.6), s * (w - 0.4)))
        tools.append(box(x0, x1, -6, 6, z0 - 0.1, zf + 0.1))
    tools.append(box(-6, 6, l - 0.1, l + 1.5, zf + 2.5, zf + h + 0.1))                 # gap in one end lip for the pack's leads
    return cut(union(*p), *tools)

# ------------------------------------------------------------------ test piece (print this first)
TP_L, TP_W, TP_T = 75.0, 39.0, 2.0   # base plate: length, width, thickness

def test_piece():
    """Checks the fits that decide whether the rest will work, with one motor, before anything else is printed:
    a motor pocket (CHK_IN and its countersunk M2 holes), a fork (ARM_IN and the raised screw seats), an M2 and an M2.5
    pilot hole, and an M3 nut in its slot with a flat-head screw from below (the battery door's fixing). Prints flat base down.
    Frame: base plate on z = 0, from x = 0 to TP_L and y = 0 to TP_W."""
    yc = TP_W / 2
    p = [box(0, TP_L, 0, TP_W, 0, TP_T)]
    tools = []
    # screw block (back) and nut block (front), at the left end
    p.append(box(3, 14, 25, 36, TP_T - 0.1, TP_T + 11))
    tools += [cyl('z', 6.5, 30.5, M2_PILOT, TP_T + 2, TP_T + 11.1), cyl('z', 10.5, 30.5, M25_PILOT, TP_T + 2, TP_T + 11.1)]
    p.append(box(3, 14, 3, 14, TP_T - 0.1, TP_T + 9))
    tools += [cyl('z', 8.5, 8.5, M3_CLEAR, -0.1, TP_T + 9.1),
              cone('z', 8.5, 8.5, CSK3_R, M3_CLEAR, -0.01, CSK3_R - M3_CLEAR),
              box(2.9, 8.5 + NUT_AF / math.sqrt(3) + 0.2, 8.5 - NUT_AF / 2, 8.5 + NUT_AF / 2, TP_T + 3.0, TP_T + 3.0 + NUT_T + 0.2)]   # nut slot, open to the left
    # fork gauge: two arms as on every fork, shaft across the plate (y) at height za. The motor's case points up or to the right
    xa, za = 30.0, TP_T + 14.5
    arms = []
    for s in (1, -1):
        y0, y1 = sorted((s * ARM_IN, s * ARM_OUT))
        arms += [cyl('y', xa, za, DISC_R, y0, y1), box(xa - DISC_R, xa + DISC_R, y0, y1, TP_T - 0.1, za)]
    p.append(cut(union(*arms, *arm_domes('y', xa, za)), *arm_holes('y', xa, za)).translate((0, yc, 0)))
    # pocket gauge: the two walls of a motor pocket. As in every pocket they hold the motor's tail end only, and stop short of
    # its horns and sockets (14.4 mm from the shaft). The motor lies on the plate, tail first between the walls, tail end at xt.
    xt = 47.0
    for s in (1, -1):
        y0, y1 = sorted((yc + s * CHK_IN, yc + s * CHK_OUT))
        p.append(box(xt - 1.0, xt + TAIL + PLUG_END, y0, y1, TP_T - 0.1, TP_T + CLR + MW + 2.0))
        for z in (-HOLE_X, HOLE_X):
            tools += [t.translate((0, yc, 0)) for t in cheek_hole('y', xt + TAIL - HOLE_TAIL, TP_T + CLR + MW / 2 + z, s * CHK_OUT, s)]
    return cut(union(*p), *tools)
