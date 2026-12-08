"""Radxa Camera 8M 219 (IMX219) as simple solids, from Radxa's own dimension drawing (docs.radxa.com, 'Physical specifications',
image camera-8m-219-05; a copy is in v07cam/evidence/). Read numbers: board 32 x 32 (+-0.2), PCB 1.6, lens holder 13.2 x 13.2,
holder screws 18 apart, lens 14 across, lens front 15.98 (+-0.2) in front of the board's front face, 4 holes 2.0 (+-0.1) on a
28 x 28 (+-0.1) square, 15-pin 1.0 mm flip-lid FPC socket on the BACK face at one edge, centred. Scaled from the drawing (not
dimensioned there, +-0.3): holder base 4.1 deep, holder body 5.0 deep, lens barrel 6.9, base 17.1 tall, ears 21.9 wide;
socket 21.4 wide, 5.6 in from the edge, 2.0 proud of the back face. ASSUMED (measure on arrival): back screw heads 4.0 across,
1.6 tall; other parts on the back 1.0 tall.

Local frame used by cam(): board centred on (x = 0, z = zc), lens pointing +y, board FRONT face at y = yf.
flip=False: socket at the bottom edge (as Radxa's drawing, image upright); flip=True: turned 180 degrees about the lens axis,
socket at the top edge (picture turned 180 in software). x0 moves the camera sideways.
v0.8 uses cam(BODY_Y - CAM_LENS_H, CAM_Z, flip=True): lens front flush with the outside of the face, at the v0.6 lens hole."""
from prim import *

CAM_W = 32.0            # board, square
CAM_T = 1.6             # PCB
CAM_HOLES = 14.0        # holes at +-14, +-14 (28 x 28 square)
CAM_HOLE_D = 2.0
CAM_BASE = (21.9, 17.1, 4.1)    # holder base with its two screw ears: width (x), height (z), depth (y). The 17.1 is the side view's base outline (conservative)
CAM_EAR_H = 4.2                 # the ears are this tall (top view)
CAM_HOLDER = (13.2, 5.0)        # square holder body: side, depth
CAM_LENS_D = 14.0               # lens barrel diameter (Radxa's drawing: 14)
CAM_LENS_H = 15.98              # lens front, from the board's front face (+-0.2)
CAM_GLASS_D = 8.4               # front glass (inner circle in the top view, scaled)
CAM_SOCK = (21.4, 5.6, 2.0)     # FPC socket on the back: width (x), from the edge (z), proud of the back face
CAM_SCREW = (9.0, 2.0, 1.6)     # holder screw heads on the back: x = +-9, radius 2.0, height 1.6 (ASSUMED)
CAM_BACK_PARTS = 1.0            # small parts on the back (ASSUMED)
FOV = dict(D=74.0, H=62.0, V=49.0)   # Radxa page, degrees
RIBBON_W, RIBBON_R = 16.0, 3.0  # 15-pin 1.0 mm ribbon is about 16 wide; first bend radius at least 3

def cam(yf, zc, flip=False, x0=0.0, lens_h=None):
    """dict name -> solid: board, base, holder, lens, socket, screws (back screw heads), back_parts, ribbon_bend (keep-clear for the
    ribbon leaving the socket over the board edge and turning back with a 3 mm bend)."""
    s = -1.0 if not flip else 1.0                     # side of the socket edge: -1 bottom, +1 top
    h = CAM_W / 2
    d = {}
    d['board'] = box(x0 - h, x0 + h, yf - CAM_T, yf, zc - h, zc + h)
    bw, bh, bd = CAM_BASE
    d['base'] = union(box(x0 - bh / 2, x0 + bh / 2, yf, yf + bd, zc - bh / 2, zc + bh / 2),
                      box(x0 - bw / 2, x0 + bw / 2, yf, yf + bd, zc - CAM_EAR_H / 2, zc + CAM_EAR_H / 2))
    a, hd = CAM_HOLDER
    d['holder'] = box(x0 - a / 2, x0 + a / 2, yf + bd - 0.01, yf + bd + hd, zc - a / 2, zc + a / 2)
    d['lens'] = cyl('y', x0, zc, CAM_LENS_D / 2, yf + bd + hd - 0.01, yf + (CAM_LENS_H if lens_h is None else lens_h))
    yb = yf - CAM_T
    sw, se, sp = CAM_SOCK
    z0, z1 = sorted((zc + s * h, zc + s * (h - se)))
    d['socket'] = box(x0 - sw / 2, x0 + sw / 2, yb - sp, yb + 0.01, z0, z1)
    sx, sr, sh = CAM_SCREW
    d['screws'] = union(cyl('y', x0 + sx, zc, sr, yb - sh, yb + 0.01), cyl('y', x0 - sx, zc, sr, yb - sh, yb + 0.01))
    d['back_parts'] = box(x0 - 12.0, x0 + 12.0, yb - CAM_BACK_PARTS, yb + 0.01, zc - 12.0, zc + 12.0)
    # the ribbon leaves the socket past the board edge, then turns back (-y) round a 3 mm bend: keep 2 R + 1 beyond the edge
    e0, e1 = sorted((zc + s * h, zc + s * (h + 2 * RIBBON_R + 1.0)))
    d['ribbon_bend'] = box(x0 - RIBBON_W / 2 - 0.5, x0 + RIBBON_W / 2 + 0.5, yb - sp - 2 * RIBBON_R, yb + 0.5, e0, e1)
    return d

def cam_union(yf, zc, flip=False, keys=('board', 'base', 'holder', 'lens', 'socket', 'screws', 'back_parts')):
    d = cam(yf, zc, flip)
    return union(*[d[k] for k in keys])

def picam2(yf, zc):
    """Raspberry Pi Camera Module 2 as v0.6 drew it (board 25 x 23.86 x 1.0, lens block 8.5 square, ~5 mm), board FRONT face at yf;
    lens 9.5 above the board's lower edge as in the v0.6 rails."""
    return dict(board=box(-12.5, 12.5, yf - 1.0, yf, zc - 9.5, zc + 14.36), lens=box(-4.25, 4.25, yf, yf + 5.0, zc - 4.25, zc + 4.25))
