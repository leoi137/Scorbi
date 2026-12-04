"""Bought parts as simple solids, for fit and collision checks and for the pictures, plus (v0.6) keep-clear envelopes for
plugs and cables and the paths of the wires. Millimetres, robot frame (X right, Y forward, Z up)."""
import os
from prim import *
from parts import *
import math
import numpy as np
from body import (RADXA, ADAPTER, REG_B, IMU, IMU_ALONG_Y, SPK_Z, PACK_Z, HUB, HUB_Z, HUB_BAY, HUB_T, HUB_FLOOR, WAGO,
                  SHELF_Z, MIC, SWITCH, SWITCH_PANEL_Y, CAM_YF, CAM_FLIP, ADAPTER_DY, SHELF_DY, HUB_DY, REG_DX, JUMP_X, CAM_X, SOUND_RUN_Y, CAM_SHIM)
import radxa_cam as RC

def motor():
    """Feetech HD-1910-C001 in its own frame: shaft along z, driven horn at +z, idler horn at -z, head end at +y.
    Case, both horns and their screw heads, the two socket notches on the idler face, and a stub where each plug and its wires sit."""
    case = box(-MW / 2, MW / 2, -TAIL, HEAD, -FACE, FACE)
    p = [cyl('z', 0, 0, HORN_R, FACE - 0.01, FACE + HORN_T), cyl('z', 0, 0, HORN_R, -FACE - HORN_T, -FACE + 0.01),
         cyl('z', 0, 0, 2.5, FACE + HORN_T - 0.01, FACE + HORN_T + 0.8), cyl('z', 0, 0, 2.5, -FACE - HORN_T - 0.4, -FACE - HORN_T + 0.01)]
    for s in (1, -1):
        x0, x1 = sorted((s * PLUG_X0, s * (PLUG_X1 + 0.1)))
        case = case.cut(box(x0, x1, PLUG_Y0, PLUG_Y1, -FACE - 0.1, -FACE + PLUG_DEEP))                 # notch, open to the side and to the idler face
        a, b = sorted((s * 5.1, s * 8.7))
        p.append(box(a, b, -12.65, -4.85, -FACE + 2.55, -FACE + PLUG_DEEP + 0.1))                       # socket, mouth 2.55 mm inside the face
        a, b = sorted((s * 5.6, s * 8.4))
        p.append(box(a, b, -12.2, -6.3, -FACE - 2.9, -FACE + 2.6))                                      # plug and the bend of its wires: keep this clear
    return union(case, *p)

STEP_PATH = os.environ.get('HD1910_STEP', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'HD-1910-C001-20260902.stp'))   # Feetech's file: download it from their wiki and put it here
def motor_real():
    """Feetech's own STEP model, moved into the motor frame above (their origin is 8 mm toward the horn from mid-depth). None if the file is not there."""
    if not os.path.exists(STEP_PATH): return None
    return cq.importers.importStep(STEP_PATH).translate((0, 0, 8.0))

# The bought parts of v0.6, in grams. Maker figures where they exist; "assumed" marks a figure that needs a measurement.
MASS = dict(motor=21.0, pack=108.0, radxa=16.0, adapter=16.0, reg_b=10.0, imu=1.5, camera=8.0, speaker=15.0,
            sound_card=20.0, fuses=30.0, hub=30.0, switch=25.0, main_fuse=10.0, alarm=8.0, uu=4.0)
# v0.7: camera 8 g (Radxa Camera 8M 219, seller figure; was 3 g for the Pi Camera 2). sound_card 20 g (aluminium case, assumed; v0.5 had 8 g for a smaller guess) and uu 4 g are not maker figures. No usb_hub in v0.6
PACK = (38.0, 72.0, 19.4)        # ZOHD Lionpack 2S 3500 mAh: width, length, height (ReadyMadeRC; other sellers say 70 long). The bay takes up to 43 x 74 x 24
PACK_ALT = (37.0, 71.0, 19.0)    # Admiral 3500 mAh 2S, checked too
REG_SIZE = (51.0, 17.0, 8.5)     # Hobbywing UBEC 3A: along, across, height. Maker gives 43 x 17 x 7 and 51 x 16.6 x 8.5: the larger is drawn
SWITCH_BODY = (16.6, 25.0, 22.0) # Cole Hersee 5582 behind the panel: across, depth, height, with its two screw terminals (guess, as v0.5)
ZT = Z_LIDBASE                   # deck top

# ---- brain: Radxa ZERO 3W, 65 x 30 on 4.0 mm posts, board 1.2 mm (assumed)
RB_Z0 = ZT + 4.0; RB_Z1 = RB_Z0 + 1.2
RB_BACK, RB_FRONT = RADXA[1] - 15.0, RADXA[1] + 15.0
def hdr_x(col): return -24.13 + (col - 1) * 2.54                    # 40-pin header: pin 1 column at the left end, 2.54 mm apart toward +x
HDR_ROW_OUT, HDR_ROW_IN = RB_BACK + 2.23, RB_BACK + 4.77              # even pins (2, 4 .. 40) are the outer row
USBC1_X, USBC2_X, HDMI_X = -23.2, -7.8, 21.1                          # front-edge sockets, measured on Radxa's picture (+-1.5)
USBC_Z = RB_Z1 + 1.7                                                  # socket centre 1.7 mm above the board's top face (assumed)
# ---- bus adapter: Waveshare Bus Servo Adapter (A), 42 x 33 on 3.0 mm posts, board 1.6 mm (assumed). Turned 180 degrees in v0.6:
# board coordinates u (mm from the left edge) and v (mm from the top, motor-socket edge) map to x = u - 21, y = 56 - v
AD_Z0 = ZT + 3.0; AD_Z1 = AD_Z0 + 1.6
def ad_xy(u, v): return (ADAPTER[0] - 21.0 + u, ADAPTER[1] + 16.5 - v)
UART_U = (33.1 - 2.54, 33.1, 33.1 + 2.54)                             # TX, RX, GND (Waveshare's picture: 30.6, 33.1, 35.7), on the 2.54 pitch
UART_V = 1.3
AD_USBC = (ad_xy(32.4, 0)[0], ad_xy(0, 34.0)[1], AD_Z1 + 1.6)          # adapter USB-C: centre x, socket face y (overhangs 1 mm), centre z
DUP_H, DUP_W, WIRE_UP = 14.0, 2.54, 8.0                               # jumper plug housing on a header pin; then 8 mm of wire before it bends
HDR_BASE = 2.54
# ---- USB-C plug keep-clear (assumed, no seller states plug sizes): rigid 12.5 x 7.0 x 25 from the socket face, then a 4 mm cable, bend radius 10
UC_W, UC_T, UC_L, CABLE_R, BEND_R = 12.5, 7.0, 25.0, 2.0, 10.0
# ---- sound card: Waveshare USB TO AUDIO, case 53.0 x 23.5 x 14.6, a USB-A plug built into one end (19 x 12 x 4.5), speaker header
# and the two microphones at the other end. Taped under the roof with 1.0 mm foam. A USB-A socket (16 x 8 x 35, assumed) goes onto the plug,
# 12 mm of the plug inside it. SOUND = (centre x, centre y, long axis 'x' or 'y', +1/-1: the plug end points to +axis or -axis)
SOUND = (12.0, -25.0, 'x', -1)     # v0.6: under the RIGHT group of sound holes, plug pointing left (toward the brain's lead); best found, see report
SC_L, SC_W, SC_H, SC_TAPE = 53.0, 23.5, 14.6, 1.0
SC_PLUG = (19.0, 12.0, 4.5); SC_SOCK = (35.0, 16.0, 8.0); SC_INSERT = 12.0
MIC_IN = 6.0                     # microphones: about this far in from the header end, on the middle line (assumed)
# ---- hub: two 1000 uF capacitors (Rubycon 25ZLJ1000M10X20: 10 mm across, 20 mm tall, 22 max, legs 5.0 mm apart). Their legs go into the P and G
# connectors next to the G-P wall (x = 16.1) as in v0.5, can 2 mm above the connectors. v0.6: a 22 mm can standing straight over that wall would
# reach z = 133.8, 3.4 mm into the roof rib at x = 17 to 19 (in v0.5 it was 0.4 mm in). So each can leans, legs bent sideways: capacitor 1
# (P1/G1) stands over the G bay, capacitor 2 (P3/G3) over the P bay, clear of the rib, the cross rib and the shoulder-mount boss at (18, 13)
CAP_D, CAP_L = 10.0, 22.0
CAPS = [(10.5, 0.5 - HUB_DY), (28.0, 12.0 - HUB_DY)]   # can centres (x, y); v0.8: they move with the hub tray
# ---- U+ and U-: two 3-way lever connectors (Wago 221-413, 18.6 x 8.1 x 18.7) lying flat on top of the converter, U- under U+, wire holes
# to the back. Each now takes three wires: converter output, brain lead, adapter lead (v0.5 used 2-way ones)
UU_W, UU_T, UU_D = 18.6, 8.1, 18.7
UU_X = -33.0 + REG_DX            # middle of the pair, across (v0.8: moves with the converter)
UU_TAPE = 1.0                    # v0.7: U- is stuck to the converter, and U+ to U-, with 1.0 mm foam tape (VHB 4910); v0.6 drew them loose

def _sound_boxes(sound=None):
    """Card, its USB-A plug, the socket on that plug, and the microphone point, for a placement (cx, cy, axis, sign)."""
    cx, cy, ax, sg = sound or SOUND
    zt = Z_TOP - ROOF - SC_TAPE; zc = zt - SC_H / 2
    def bx(a0, a1, half_w, h):                                         # along-axis range, half width across, height centred on zc
        a0, a1 = sorted((a0, a1))
        if ax == 'x': return box(cx + a0, cx + a1, cy - half_w, cy + half_w, zc - h / 2, zc + h / 2)
        return box(cx - half_w, cx + half_w, cy + a0, cy + a1, zc - h / 2, zc + h / 2)
    card = bx(-SC_L / 2, SC_L / 2, SC_W / 2, SC_H)
    e = sg * SC_L / 2
    plug = bx(e, e + sg * SC_PLUG[0], SC_PLUG[1] / 2, SC_PLUG[2])
    s0 = e + sg * (SC_PLUG[0] - SC_INSERT)
    sock = bx(s0, s0 + sg * SC_SOCK[0], SC_SOCK[1] / 2, SC_SOCK[2])
    m = -sg * (SC_L / 2 - MIC_IN)
    mic = (cx + m, cy) if ax == 'x' else (cx, cy + m)
    end = s0 + sg * SC_SOCK[0]                                         # the socket's cable end, on the axis
    sock_end = ((cx + end, cy, zc) if ax == 'x' else (cx, cy + end, zc))
    return card, plug, sock, mic, sock_end

def electronics(e=None):
    """name -> solid in the robot frame. The bought parts only; plugs and cables are in keep_clear().
    'e' lets a caller pass its own dict (to record how each part is built)."""
    zt = ZT
    e = {} if e is None else e
    w, l, h = PACK
    e['pack'] = box(-w / 2, w / 2, -l / 2, l / 2, PACK_Z, PACK_Z + h)
    # brain: board, heatsink, 40-pin header (base + pins 8.5 high), Qwiic SHIM on pins 1-6 (size assumed), sockets on the front edge, camera socket underneath
    e['radxa'] = union(box(RADXA[0] - 32.5, RADXA[0] + 32.5, RB_BACK, RB_FRONT, RB_Z0, RB_Z1),
                       box(RADXA[0] - 7, RADXA[0] + 7, RADXA[1] - 4, RADXA[1] + 10, RB_Z1, RB_Z1 + 6.0),
                       box(hdr_x(1) - 1.27, hdr_x(20) + 1.27, HDR_ROW_OUT - 1.27, HDR_ROW_IN + 1.27, RB_Z1, RB_Z1 + 8.5),
                       box(hdr_x(1) - 2.4, hdr_x(3) + 2.2, RB_BACK - 0.5, HDR_ROW_IN + 5.5, RB_Z1 + HDR_BASE, RB_Z1 + HDR_BASE + 4.5),
                       box(USBC1_X - 4.45, USBC1_X + 4.45, RB_FRONT - 7.3, RB_FRONT, USBC_Z - 1.6, USBC_Z + 1.6),
                       box(USBC2_X - 4.45, USBC2_X + 4.45, RB_FRONT - 7.3, RB_FRONT, USBC_Z - 1.6, USBC_Z + 1.6),
                       box(HDMI_X - 3.75, HDMI_X + 3.75, RB_FRONT - 6.0, RB_FRONT, RB_Z1, RB_Z1 + 3.5),
                       box(RADXA[0] + 26.5, RADXA[0] + 32.5, RADXA[1] - 7.0, RADXA[1] + 7.0, RB_Z0 - 1.2, RB_Z0))
    # bus adapter (turned): board, two motor sockets (front), UART header base (front right), DC jack, screw terminal and USB-C (back), mode jumper block
    def ab(u0, u1, v0, v1, h):
        (x0, y1), (x1, y0) = ad_xy(u0, v0), ad_xy(u1, v1)
        return box(x0, x1, y0, y1, AD_Z1 - 0.01, AD_Z1 + h)
    e['adapter'] = union(box(ADAPTER[0] - 21, ADAPTER[0] + 21, ADAPTER[1] - 16.5, ADAPTER[1] + 16.5, AD_Z0, AD_Z1),
                         ab(5.4, 15.8, 0.0, 6.0, 6.0), ab(17.4, 28.0, 0.0, 6.0, 6.0),
                         ab(UART_U[0] - 1.27, UART_U[2] + 1.27, UART_V - 1.27, UART_V + 1.27, HDR_BASE),
                         ab(5.7, 15.6, 33.0 + 1.0 - 14.0, 33.0 + 1.0, 11.0), ab(17.2, 25.0, 33.0 - 9.0, 33.0, 10.0),
                         ab(28.2, 37.0, 33.0 + 1.0 - 7.5, 33.0 + 1.0, 3.2), ab(30.0, 37.0, 13.0, 22.0, 9.0))
    # 5 V converter on the shelf's left half, long side across
    a, b, c = REG_SIZE
    e['reg_b'] = box(REG_B[0] - a / 2, REG_B[0] + a / 2, REG_B[1] - b / 2, REG_B[1] + b / 2, SHELF_Z + 2.0, SHELF_Z + 2.0 + c)
    uz = SHELF_Z + 2.0 + c + UU_TAPE
    e['uu'] = union(box(UU_X - UU_W / 2, UU_X + UU_W / 2, REG_B[1] - UU_D / 2, REG_B[1] + UU_D / 2, uz, uz + UU_T),
                    box(UU_X - UU_W / 2, UU_X + UU_W / 2, REG_B[1] - UU_D / 2, REG_B[1] + UU_D / 2, uz + UU_T + UU_TAPE, uz + 2 * UU_T + UU_TAPE))
    hx, hy = (8.9, 12.65) if IMU_ALONG_Y else (12.65, 8.9)
    e['imu'] = box(IMU[0] - hx, IMU[0] + hx, IMU[1] - hy, IMU[1] + hy, zt + 2.5, zt + 2.5 + 4.6)            # Adafruit 4503: 25.3 x 17.8 x 4.6, on 2.5 mm posts
    # hub tray: D1 and D2 (left bay), G1 to G3 (middle), P1, P2 and P3 (right), standing wire holes up; two capacitors standing on their legs
    bx, by = HUB_BAY
    L = 3 * bx + 4 * HUB_T
    zb = HUB_Z + HUB_FLOOR
    blocks = []
    for k, ways in enumerate(((5, 3), (5, 5, 5), (5, 5, 3))):
        x0 = -L / 2 + HUB_T + k * (bx + HUB_T) + 0.3
        y = HUB[1] - by / 2 + 0.3
        for n in ways:
            ww, tt, dd = WAGO[n]
            blocks.append(box(x0, x0 + ww, y, y + tt, zb, zb + dd)); y += tt
    for x, y in CAPS:
        blocks.append(cyl('z', x, y, CAP_D / 2, zb + 20.7, zb + 20.7 + CAP_L))
    e['hub'] = union(*blocks)
    e['fuses'] = box(8.0, 48.0, 24.0 - SHELF_DY, 52.0 - SHELF_DY, SHELF_Z + 2.0, SHELF_Z + 20.0)                                 # five chain fuse holders tied three under two (guess, as v0.5)
    yi = BODY_Y - LW
    # v0.7: Radxa Camera 8M 219 (Radxa's drawing, see radxa_cam.py), turned 180 degrees (socket at the top edge), board front face on the four
    # posts of the head shell at y = CAM_YF, lens through the face. Board, holder base with ears, holder, lens, socket, the holder's two screw
    # heads on the back (assumed 4.0 x 1.6) and the four M2 pan heads that hold it (envelope 4.0 x 1.6; the bought Elecrow M2 x 6 head is about 3.4)
    C = RC.cam(CAM_YF - CAM_SHIM, CAM_Z, CAM_FLIP, CAM_X, lens_h=RC.CAM_LENS_H + CAM_SHIM)
    yb = CAM_YF - CAM_SHIM - RC.CAM_T
    e['camera'] = union(C['board'], C['base'], C['holder'], C['lens'], C['socket'], C['screws'],
                        *[cyl('y', CAM_X + sx * RC.CAM_HOLES, CAM_Z + sz * RC.CAM_HOLES, 2.0, yb - 1.6, yb + 0.01) for sx in (1, -1) for sz in (1, -1)])
    yb = -BODY_Y + LW
    e['speaker'] = cyl('y', 0, SPK_Z, 14.0, yb + 1.2, yb + 1.2 + 5.2)                                    # Same Sky CMS-28528N-L152: 28 x 5.2
    card, plug, _s, _m, _e = _sound_boxes()
    e['sound_card'] = union(card, plug)
    sw, sd, sh = SWITCH_BODY
    e['switch'] = union(box(SWITCH[0] - sw / 2, SWITCH[0] + sw / 2, SWITCH_PANEL_Y, SWITCH_PANEL_Y + sd, SWITCH[1] - sh / 2, SWITCH[1] + sh / 2),
                        cyl('y', SWITCH[0], SWITCH[1], 5.9, -BODY_Y - 4.0, SWITCH_PANEL_Y + 0.1))
    zf = Z_BELLY + WALL
    e['main_fuse'] = box(-60.0, -36.0, -21.0, 21.0, zf, zf + 10.0)
    e['alarm'] = box(38.0, 58.0, -20.0, 20.0, zf, zf + 10.0)
    return e

# ---------------------------------------------------------------- v0.6 keep-clear envelopes and wire paths
def fillet_path(wps, radii, step=1.0):
    """Centre line through waypoints, each inner corner rounded with its radius (one radius, or one per corner). Returns an (n, 3) array."""
    P = [np.array(p, float) for p in wps]
    if not isinstance(radii, (list, tuple)): radii = [radii] * (len(P) - 2)
    out = [P[0]]
    for k in range(1, len(P) - 1):
        a = P[k] - P[k - 1]; a /= np.linalg.norm(a); b = P[k + 1] - P[k]; b /= np.linalg.norm(b)
        ca = float(np.clip(a @ b, -1, 1)); phi = math.acos(ca); R = radii[k - 1]
        if phi < 1e-6 or R <= 0: out.append(P[k]); continue
        t = R * math.tan(phi / 2)
        assert t <= np.linalg.norm(P[k] - P[k - 1]) + 1e-6 and t <= np.linalg.norm(P[k + 1] - P[k]) + 1e-6, ('corner too tight', k, wps[k], t)
        S = P[k] - a * t; nh = b - ca * a; nh /= np.linalg.norm(nh); C = S + R * nh
        n = max(2, int(math.ceil(R * phi / step)))
        for th in np.linspace(0, phi, n + 1):
            out.append(C + R * (-nh * math.cos(th) + a * math.sin(th)))
        assert np.linalg.norm(out[-1] - (P[k] + b * t)) < 1e-6
    out.append(P[-1])
    q = [out[0]]
    for p in out[1:]:
        if np.linalg.norm(p - q[-1]) > 1e-6: q.append(p)
    return np.array(q)

def path_length(pts): return float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum())

def wire_paths():
    """name -> dict(points (n, 3), radius of the cable, start, end, note). Centre lines; corners use each cable's least bend radius."""
    z1, za = USBC_Z, AD_USBC[2]
    uz = SHELF_Z + 2.0 + REG_SIZE[2] + UU_TAPE + UU_T + UU_TAPE / 2  # between U- (below) and U+ (above)
    uy = REG_B[1] - UU_D / 2                                           # their wire holes face the back
    up, um = UU_X - 6.2, UU_X + 6.2                                    # wire hole used by the brain lead (left) and by the adapter lead (right)
    P = {}
    # 1. brain USB-C 1 (power in) lead: plug forward under the hub tray, cable turns left under the tray, rises at the left, over to U+ / U-
    if SHELF_DY == 0.0:
        w = [(USBC1_X, RB_FRONT + UC_L, z1), (USBC1_X, 8.0, z1), (-56.5, 8.0, z1), (-56.5, 8.0, uz), (-56.5, 20.0, uz), (up, 20.0, uz), (up, uy, uz)]; rr = [BEND_R] * 4 + [5.0]
    else:                                                              # v0.8: U+/U- moved back; the lead rises at the same place and runs straight over to them
        w = [(USBC1_X, RB_FRONT + UC_L, z1), (USBC1_X, 8.0, z1), (-56.5, 8.0, z1), (-56.5, 8.0, uz), (up, uy - 11.0, uz), (up, uy, uz)]; rr = [BEND_R] * 3 + [5.0]
    P['lead_brain_usbc1'] = dict(points=fillet_path(w, rr), radius=CABLE_R, plug=UC_L,
                                 note='USB-C power lead (wire 46): brain USB-C 1 to U+ (red, upper) and U- (black, lower); the split wires add about 5 mm')
    # 2. adapter USB-C lead (new): plug points back under the tray, cable rises behind the tray, over the tray's middle bay to U+ / U-
    yr = min(-17.2 - HUB_DY, AD_USBC[1] - UC_L - BEND_R - 0.01)       # where it rises behind the tray (v0.8: at least one bend radius behind the plug)
    w = [(AD_USBC[0], AD_USBC[1] - UC_L, za), (AD_USBC[0], yr, za), (AD_USBC[0], yr, 113.0), (um, 12.0 - HUB_DY, 113.0), (um, uy, uz)]
    P['lead_adapter_usbc'] = dict(points=fillet_path(w, [BEND_R, BEND_R, BEND_R]), radius=CABLE_R, plug=UC_L,
                                  note='USB-C to bare wire lead (new in v0.6): adapter USB-C to U+ (red, upper) and U- (black, lower); the split wires add about 5 mm')
    # 3. sound lead: brain USB-C 2 forward under the tray, turns left (outside the power lead), rises at the left, back to the socket on the sound card's plug
    _c, _p, _s, _m, se = _sound_boxes()
    ry = SOUND_RUN_Y; r1 = 16.0 if ry >= 14.0 else ry + 2.0             # v0.8: y 13, R 15 (v0.6: y 14, R 16)
    w = [(USBC2_X, RB_FRONT + UC_L, z1), (USBC2_X, ry, z1), (-61.5, ry, z1), (-61.5, ry, 105.0), (se[0] - 10.0, se[1], 105.0), (se[0] - 10.0, se[1], se[2]), se]
    P['lead_sound'] = dict(points=fillet_path(w, [r1, BEND_R, BEND_R, BEND_R, BEND_R]), radius=CABLE_R, plug=UC_L,
                           note='lead from brain USB-C 2 to the USB-A socket on the sound card (USB-C plug to USB-A socket lead, or an OTG adapter and the card\'s own 20 cm cable)')
    # 4. jumper wires: adapter UART pins up through the shelf notch, left over the motor plug, back along the gap between converter and fuse bundle,
    #    over the hub tray's middle bay (above the adapter lead), down to brain pins 14 (GND), 16 (RX), 18 (TX)
    zt_a = AD_Z1 + HDR_BASE + DUP_H; zt_b = RB_Z1 + HDR_BASE + DUP_H
    ax, ay = ad_xy(UART_U[1], UART_V)
    w = [(ax, ay, zt_a), (ax, ay, 108.0), (JUMP_X, ay, 108.0), (JUMP_X, 22.0 - SHELF_DY, 110.0), (0.0, 14.0 - HUB_DY, 119.0), (-4.0, -4.0 - HUB_DY, 119.0),
         (hdr_x(8), HDR_ROW_OUT, zt_b + WIRE_UP), (hdr_x(8), HDR_ROW_OUT, zt_b)]
    P['jumpers_uart'] = dict(points=fillet_path(w, 0.0), radius=0.8, plug=DUP_H,
                             note='three female-female jumpers, adapter TX/RX/GND to brain pins 16/18/14 (RX to TX); length between the two plug housings')
    # 5. camera ribbon (22-pin 0.5 to 15-pin 1.0, same side; 300 mm). v0.8: modelled as its real flat band, 16 wide (ribbon_band); this is its
    #    centre line at rest: up out of the socket, first bend R 3 back at z 121, folded over the fuse bundle to the right side, a service
    #    loop hanging right of the hub tray (it holds the spare and pays out when the head shell is lifted), back and down behind the tray
    #    at x 41, along the deck into the brain's socket under its right end
    rb = ribbon_band(0.0)
    P['camera_ribbon'] = dict(points=rb['points'], radius=0.15, plug=0.0, width=RIB_W, band_segments=rb['segments'], loop_bottom=rb['loop_bottom'],
                              note='flat ribbon 16 wide (12.5 at the brain end, assumed), drawn as a band in ribbon_band(); 300 mm, '
                                   f"{RIB_SLACK:.0f} mm left loose; the spare hangs as a service loop right of the hub tray (bottom at z {rb['loop_bottom']:.1f} at rest)")
    # 6. motion sensor cable (Qwiic, 100 mm): from the SHIM's socket (front side of the SHIM, assumed) to the sensor's back socket
    sx, sy = hdr_x(2), HDR_ROW_IN + 5.5
    ib = IMU[1] - (12.65 if IMU_ALONG_Y else 8.9)
    w = [(sx, sy, RB_Z1 + HDR_BASE + 2.5), (sx, sy + 6.0, RB_Z1 + HDR_BASE + 2.5), (IMU[0], ib - 10.0, ZT + 2.5 + 3.0), (IMU[0], ib - 4.0, ZT + 2.5 + 3.0)]
    P['qwiic_sensor'] = dict(points=fillet_path(w, 0.0), radius=0.6, plug=4.0, note='4-wire sensor cable, small 4-pin plugs both ends')
    return P

RIB_Z = 121.0                    # v0.8: height of the ribbon's first bend (R 3), above the fuse bundle (top z 117)
RIB_W, RIB_W_BRAIN, RIB_T = 16.0, 12.5, 0.6   # band width at the camera end, at the brain end (22 x 0.5 mm, assumed), and thickness drawn (0.3 x 2: folds)
RIB_LEN = 300.0                  # the bought ribbon (Buy list): 300 mm
RIB_SLACK = 3.0                  # left loose in the run (length tolerance)
RIB_RUN_X = 58.2                 # x of the run down the right side, and of the service loop (band 50.2 .. 66.2: 1.3 clear of the hub tray)
RIB_LOOP_Y = (6.5, 0.5)          # the service loop's two legs (y): it hangs between the two head-shell screw blocks, right of the hub tray
RIB_DROP = (41.0, -42.0)         # where the band comes down to the brain (x, y centre): behind the hub tray, beside the sound card

def _frame(u, w):
    u = np.asarray(u, float); u = u / np.linalg.norm(u); w = np.asarray(w, float); w = w - (w @ u) * u; w = w / np.linalg.norm(w)
    n = np.cross(u, w); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = u, w, n; return M

_RIB_LOG = None
def _strip(p0, p1, w, width, t=RIB_T, e0=0.0, e1=0.0, off=0.0):
    """Flat band from p0 to p1 (centre line), width along w, thickness t, extended e0 / e1 past its ends (folds), offset off along its normal."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float); L = float(np.linalg.norm(p1 - p0))
    M = _frame(p1 - p0, w); M[:3, 3] = p0 + M[:3, 2] * off
    if _RIB_LOG is not None:
        _RIB_LOG.append(dict(p0=[round(float(c), 3) for c in p0], p1=[round(float(c), 3) for c in p1], width_dir=[round(float(c), 4) for c in M[:3, 1]],
                             width=width, thickness=t, extend=[e0, e1]))
    return place(box(-e0, L + e1, -width / 2, width / 2, -t / 2, t / 2), M)

def _arc(c, a0, a1, axis_w, R, width, n=8, via=None):
    """Band bent round an axis along axis_w (in the band plane), centre c, from unit direction a0 to a1 (seen from the centre), radius R.
    via: a direction the arc passes through (needed for a half turn)."""
    c = np.asarray(c, float); a0 = np.asarray(a0, float); a1 = np.asarray(a1, float)
    ang = math.acos(float(np.clip(a0 @ a1, -1, 1)))
    perp = np.asarray(via, float) if via is not None else a1 - (a1 @ a0) * a0
    perp = perp / np.linalg.norm(perp)
    pts = [c + R * (math.cos(t) * a0 + math.sin(t) * perp) for t in np.linspace(0, ang, n + 1)]
    return [_strip(pts[i], pts[i + 1], axis_w, width, e0=0.15, e1=0.15) for i in range(n)], pts

def ribbon_band(lift=0.0, loop_bottom=None):
    """v0.8 camera ribbon as a flat 16 mm band, with the head shell (and the camera) lifted 'lift' mm above its seat.
    Route: straight up out of the socket (top edge, back face), first bend R 3 toward the back at z 121, back to y 28, folded to run
    right (+x) over the fuse bundle, folded to run back (-y) down the right side at x 58.2, a service loop hanging in the free corner
    right of the hub tray and behind the shelf (legs at y 6.5 and 0.5; its bottom rises as the shell lifts), on back to y -42, folded to
    run left, down behind the hub tray at x 41 (beside the sound card), and along the deck into the brain's socket under its right end.
    Returns dict(pieces=[(name, solid)], points=centre line (n, 3), length, loop_bottom)."""
    global _RIB_LOG
    _RIB_LOG = []
    h = float(lift); X, ys = CAM_X, CAM_YF - CAM_SHIM - RC.CAM_T - 1.0          # the band runs 1.0 behind the board's back face, past its top edge
    zt = CAM_Z + RC.CAM_W / 2                                         # board top edge
    ex, ey = np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
    rx, ly1, ly2 = RIB_RUN_X, RIB_LOOP_Y[0], RIB_LOOP_Y[1]
    dx, dy = RIB_DROP
    zr, zc, ze = 120.4, 119.8, 119.2                                  # heights of the three flat runs (layers stack at the folds)
    # fixed (deck-side) part lengths, so the loop takes up the rest
    pieces, P = [], []
    def add(name, s): pieces.append((name, s))
    # A: up out of the socket; B: first bend R 3 toward the back
    pA0, pA1 = np.array([X, ys, zt + h]), np.array([X, ys, RIB_Z - 3.0 + h])
    add('exit_up', _strip(pA0, pA1, ex, RIB_W))
    s, pts = _arc((X, ys - 3.0, RIB_Z - 3.0 + h), ey, (0, 0, 1.0), ex, 3.0, RIB_W); [add('first_bend', q) for q in s]; P += [pA0] + pts
    # C1: back (-y) to the first fold at y 28 (slopes down when the shell is up)
    c1a, c1m, c1b = np.array([X, ys - 3.0, RIB_Z + h]), np.array([X, 28.0 + RIB_W / 2, zr + 0.6]), np.array([X, 28.0, zr + 0.6])
    add('run_back', _strip(c1a, c1m, ex, RIB_W))                     # slopes down to the fold when the shell is up; the fold itself lies flat
    add('fold_1', _strip(c1m, c1b, ex, RIB_W, e1=RIB_W / 2)); P += [c1m, c1b]
    # C2: right (+x) over the fuse bundle
    c2a, c2b = np.array([X, 28.0, zr]), np.array([rx, 28.0, zr])
    add('over_fuses', _strip(c2a, c2b, ey, RIB_W, e0=RIB_W / 2, e1=RIB_W / 2)); P += [c2b]
    # C3: back (-y) down the right side to the loop
    c3a, c3b = np.array([rx, 28.0, zc]), np.array([rx, ly1 + 3.0, zc])
    add('right_side', _strip(c3a, c3b, ex, RIB_W, e0=RIB_W / 2)); P += [c3b]
    # E: after the loop, back to the drop, fold left (-x), bend down, down behind the tray, bend onto the deck, into the brain
    e1a, e1b = np.array([rx, ly2 - 3.0, zc]), np.array([dx + 9.0, dy, zc])
    e2a, e2b = np.array([dx + 9.0, dy, ze]), np.array([dx + 3.0, dy, ze])
    vz0, vz1 = ze - 3.0, ZT + 0.5 + 3.0
    g0, g1 = np.array([dx - 3.0, dy, ZT + 0.5]), np.array([RADXA[0] + 32.5, dy, RB_Z0 - 0.6])
    L_fix_after = (np.linalg.norm(e1b - e1a) + np.linalg.norm(e2b - e2a) + 2 * (math.pi / 2 * 3.0) + (vz0 - vz1) + np.linalg.norm(g1 - g0))
    L_before = (np.linalg.norm(pA1 - pA0) + math.pi / 2 * 3.0 + np.linalg.norm(c1m - c1a) + np.linalg.norm(c1b - c1m) + np.linalg.norm(c2b - c2a) + np.linalg.norm(c3b - c3a))
    loop_top = zc - 3.0
    L_loop = RIB_LEN - RIB_SLACK - 3.0 - L_before - L_fix_after          # 3.0: the end pushed into the brain's socket
    # loop: arc down (R 3), leg down at ly1, bottom bend (R 3) to ly2, leg up, arc to -y: length = 2 (pi/2 3) + pi 3 + 2 (loop_top - (zb + 3))
    r_b0 = abs(ly1 - ly2) / 2
    zb = loop_top - r_b0 - (L_loop - 2 * (math.pi / 2 * 3.0) - math.pi * r_b0) / 2 if loop_bottom is None else loop_bottom
    ez = np.array([0, 0, 1.0])
    s, pts = _arc((rx, ly1 + 3.0, loop_top), ez, -ey, ex, 3.0, RIB_W); [add('loop_top_1', q) for q in s]; P += pts
    add('loop_leg_1', _strip((rx, ly1, loop_top), (rx, ly1, zb + 3.0), ex, RIB_W))
    r_b = abs(ly1 - ly2) / 2
    s, pts = _arc((rx, (ly1 + ly2) / 2, zb + 3.0), ey, -ey, ex, r_b, RIB_W, n=12, via=-ez); [add('loop_bottom', q) for q in s]; P += pts
    add('loop_leg_2', _strip((rx, ly2, zb + 3.0), (rx, ly2, loop_top), ex, RIB_W))
    s, pts = _arc((rx, ly2 - 3.0, loop_top), ey, ez, ex, 3.0, RIB_W); [add('loop_top_2', q) for q in s]; P += pts
    d1 = e1b - e1a; wv = np.cross([0, 0, 1.0], d1)
    add('back_right', _strip(e1a, e1b, wv, RIB_W, e1=RIB_W / 2)); P += [e1b]
    add('to_drop', _strip(e2a, e2b, ey, RIB_W, e0=RIB_W / 2)); P += [e2b]
    s, pts = _arc((dx + 3.0, dy, vz0), ez, -ex, ey, 3.0, RIB_W); [add('drop_bend', q) for q in s]; P += pts
    add('drop', _strip((dx, dy, vz0), (dx, dy, vz1), ey, RIB_W)); P += [np.array([dx, dy, vz1])]
    s, pts = _arc((dx - 3.0, dy, vz1), ex, -ez, ey, 3.0, RIB_W_BRAIN); [add('deck_bend', q) for q in s]; P += pts
    add('into_brain', _strip(g0, g1, ey, RIB_W_BRAIN)); P += [g1]
    pts = np.array(P, float)
    segs, _RIB_LOG = _RIB_LOG, None
    return dict(pieces=pieces, points=pts, segments=segs, loop_bottom=round(zb, 2), loop_length=round(L_loop, 1),
                length_fixed=round(L_before + L_fix_after, 1), lift=h)

def ribbon_exit_boxes():
    """v0.8 ribbon keep-clear as two boxes: the band straight up from the socket (top edge) to RIB_Z, and the R 3 bend toward the back."""
    yb = CAM_YF - CAM_SHIM - RC.CAM_T; ze = CAM_Z + RC.CAM_W / 2; hw = RC.RIBBON_W / 2 + 0.5
    return [box(CAM_X - hw, CAM_X + hw, yb - RC.CAM_SOCK[2] + 0.4, yb - 0.4, ze, RIB_Z),
            box(CAM_X - hw, CAM_X + hw, yb - RC.CAM_SOCK[2] - 2 * RC.RIBBON_R - 2.0, yb - 0.4, RIB_Z - RC.RIBBON_R, RIB_Z + RC.RIBBON_R + 0.5)]

def keep_clear(k=None):
    """name -> solid: room that plugs, their wires and cables need. Not bought parts: kept out of electronics() so the
    repo's own overlap checks stay about parts. Cables are checked as tubes round wire_paths()."""
    k = {} if k is None else k
    zt_a = AD_Z1 + HDR_BASE
    k['jumpers_on_adapter'] = union(*[box(ad_xy(u, 0)[0] - DUP_W / 2, ad_xy(u, 0)[0] + DUP_W / 2, ad_xy(0, UART_V)[1] - DUP_W / 2, ad_xy(0, UART_V)[1] + DUP_W / 2,
                                          zt_a, zt_a + DUP_H + WIRE_UP) for u in UART_U])
    zt_b = RB_Z1 + HDR_BASE
    k['jumpers_on_brain'] = union(*[box(hdr_x(c) - DUP_W / 2, hdr_x(c) + DUP_W / 2, HDR_ROW_OUT - DUP_W / 2, HDR_ROW_OUT + DUP_W / 2,
                                        zt_b, zt_b + DUP_H + WIRE_UP) for c in (7, 8, 9)])
    def sock_top(u0, u1):
        (x0, y1), (x1, y0) = ad_xy(u0, 0.0), ad_xy(u1, 6.0)
        return box(x0, x1, y0, y1, AD_Z1 + 6.0, AD_Z1 + 6.0 + 10.0 + WIRE_UP)
    k['motor_plugs'] = union(sock_top(5.4, 15.8), sock_top(17.4, 28.0))   # a 10 mm plug on each motor socket and 8 mm of its wires
    k['usbc_plug_brain1'] = box(USBC1_X - UC_W / 2, USBC1_X + UC_W / 2, RB_FRONT, RB_FRONT + UC_L, USBC_Z - UC_T / 2, USBC_Z + UC_T / 2)
    k['usbc_plug_brain2'] = box(USBC2_X - UC_W / 2, USBC2_X + UC_W / 2, RB_FRONT, RB_FRONT + UC_L, USBC_Z - UC_T / 2, USBC_Z + UC_T / 2)
    k['usbc_plug_adapter'] = box(AD_USBC[0] - UC_W / 2, AD_USBC[0] + UC_W / 2, AD_USBC[1] - UC_L, AD_USBC[1], AD_USBC[2] - UC_T / 2, AD_USBC[2] + UC_T / 2)
    _c, _p, sock, _m, _e = _sound_boxes()
    k['sound_socket'] = sock
    ib = IMU[1] - (12.65 if IMU_ALONG_Y else 8.9)
    k['qwiic_plug_sensor'] = box(IMU[0] - 3.0, IMU[0] + 3.0, ib - 6.0, ib, ZT + 2.5 + 1.0, ZT + 2.5 + 5.0)
    # v0.7 camera: small parts on the board's back (1.0 tall, assumed) and the ribbon leaving the socket straight up past the top edge
    # (the socket holds it parallel to the board), 16 wide, 6 mm of it before its first bend (R 3 or more) toward the back
    C = RC.cam(CAM_YF - CAM_SHIM, CAM_Z, CAM_FLIP, CAM_X)
    k['camera_back'] = C['back_parts']
    # v0.7 check: foam pads (1.0 mm, VHB 4910) on the speaker's rim, outside the grille holes (r 11 to 14), between the speaker and the back wall
    yb_s = -BODY_Y + LW
    k['speaker_pads'] = cyl('y', 0, SPK_Z, 14.0, yb_s + 0.2, yb_s + 1.2).cut(cyl('y', 0, SPK_Z, 11.0, yb_s, yb_s + 1.4))
    yb = CAM_YF - RC.CAM_T
    ze = CAM_Z + (RC.CAM_W / 2 if CAM_FLIP else -RC.CAM_W / 2)
    hw = RC.RIBBON_W / 2 + 0.5
    if CAM_FLIP:                                                      # v0.8: up from the socket to z 121, then the R 3 bend toward the back
        k['camera_ribbon_exit'] = union(*ribbon_exit_boxes())
    else:
        z0, z1 = sorted((ze, ze - 6.0))
        k['camera_ribbon_exit'] = box(CAM_X - hw, CAM_X + hw, yb - RC.CAM_SOCK[2] + 0.4, yb - 0.4, z0, z1)
    return k
