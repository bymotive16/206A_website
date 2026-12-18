"""Figures for the Perception page, from the project's own simulator and detector.

Renders one wrist RGB-D frame of a simulated supply area (RealSense depth model with stereo
artefacts), runs domino.perception.detect_blocks on it, and saves the intermediate stages:
colour, depth, height map, the per-pose height layers and the detection overlay.

usage: python perception_figs.py <project dir> <output dir>
"""
import os
import sys

proj, out = sys.argv[1], sys.argv[2]
sys.path.insert(0, proj)
os.chdir(proj)
from domino import scene as S  # noqa: E402

S.setup_gl()
import cv2  # noqa: E402
import numpy as np  # noqa: E402

from domino import perception as pc, simsetup  # noqa: E402
from domino.backends.sim import SimRobot  # noqa: E402
from domino.config import Config  # noqa: E402
from domino.executor import Executor  # noqa: E402

os.makedirs(out, exist_ok=True)
cfg = Config.load()
orients = ["upright", "upright", "side", "flat", "flat", "upright", "side", "flat"]
kinds = ["thick", "thin", "thin", "thin", "thick", "thick", "thick", "thin"]
seed = int(os.environ.get("SEED", "4"))
sim = SimRobot(cfg, simsetup.random_supply(cfg, len(kinds), seed, orients=orients, kinds=kinds), block_kinds=kinds)
ex = Executor(cfg, sim, log=lambda m: None, verify=False)
centre = np.array(cfg["workspace"]["supply"]["center"], float)
frame, Tbc = ex.look(centre, float(os.environ.get("H", "0.40")), None, "figure")

cv2.imwrite(f"{out}/p_rgb.png", cv2.cvtColor(frame.color, cv2.COLOR_RGB2BGR))
d = frame.depth.astype(np.float32)
valid = d > 0
lo, hi = np.percentile(d[valid], [1, 99])
dn = np.clip((d - lo) / (hi - lo), 0, 1)
dimg = cv2.applyColorMap((255 * (1 - dn)).astype(np.uint8), cv2.COLORMAP_BONE)
dimg[~valid] = (255, 255, 255)
cv2.imwrite(f"{out}/p_depth.png", dimg)

# height above the fitted table plane, shown in the camera's own pixels so the panels line up
# (the detector itself resamples these heights into a top-down grid with 1 mm cells)
Pc, pix = pc.deproject(frame.depth, frame.K)
P = Pc @ Tbc[:3, :3].T + Tbc[:3, 3]
table = pc.fit_table(P, z_guess=cfg.table_z)
hh = np.full(frame.depth.shape, np.nan, np.float32)
hh[pix[:, 0], pix[:, 1]] = table.height(P)
hmed = cv2.medianBlur(np.nan_to_num(hh, nan=0.0).astype(np.float32), 5)
ramp = np.clip(hmed / 0.055, 0, 1)
g0, g1 = np.array([244, 246, 248], float), np.array([27, 29, 33], float)
himg = (g0 + (g1 - g0) * ramp[..., None]).astype(np.uint8)
himg[np.isnan(hh)] = (255, 255, 255)
cv2.imwrite(f"{out}/p_height.png", cv2.cvtColor(himg, cv2.COLOR_RGB2BGR))

# the height bands of detect_blocks: standing (~50 mm), on edge 25 mm / thick flat 20 mm, thin flat 10 mm
bands = [(0.0375, 0.07, (42, 94, 166)), (0.015, 0.0375, (138, 91, 59)), (0.004, 0.015, (94, 98, 105))]
lay = np.full(hmed.shape + (3,), 255, np.uint8)
for a_, b_, col in bands:
    lay[(hmed > a_) & (hmed <= b_)] = col
cv2.imwrite(f"{out}/p_layers.png", cv2.cvtColor(lay, cv2.COLOR_RGB2BGR))

dets, dbg, _, info = pc.detect_blocks(frame, Tbc, cfg)
cv2.imwrite(f"{out}/p_detect.png", cv2.cvtColor(dbg, cv2.COLOR_RGB2BGR))
truth = list(zip(kinds, orients))
print("detected:", sorted((d.kind, d.orient) for d in dets))
print("truth:   ", sorted(truth))
print("table tilt deg", info.get("table_tilt_deg"), "warnings", info["warnings"])
sim.close()
