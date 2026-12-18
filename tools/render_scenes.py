"""Still renders from the MuJoCo twin for the overview figure: the loose supply, and the finished structure.

usage: python render_scenes.py <project dir> <preset> <out dir>
"""
import os
import sys

proj, preset, out = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, proj)
os.chdir(proj)
from domino import scene as S  # noqa: E402

S.setup_gl()
import cv2  # noqa: E402
import mujoco  # noqa: E402
import numpy as np  # noqa: E402

from domino import assembly as A, generator as Gn, simsetup  # noqa: E402
from domino.backends.sim import SimRobot  # noqa: E402
from domino.config import Config  # noqa: E402

os.makedirs(out, exist_ok=True)
cfg = Config.load()
s = Gn.preset(preset, cfg)
target_kinds = [b.kind or cfg.default_kind for b in s.blocks]
kinds = simsetup.supply_kinds(cfg, 14, 1, target_kinds)
sim = SimRobot(cfg, simsetup.random_supply(cfg, len(kinds), 1, kinds=kinds), block_kinds=kinds)
m, d = sim.m, sim.d
r = mujoco.Renderer(m, 900, 1200)


def shot(lookat, dist, az, el, name):
    cam = mujoco.MjvCamera()
    cam.lookat[:] = lookat
    cam.distance, cam.azimuth, cam.elevation = dist, az, el
    opt = mujoco.MjvOption()
    r.update_scene(d, cam, opt)
    img = r.render()
    cv2.imwrite(f"{out}/{name}.jpg", cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])


sup = cfg["workspace"]["supply"]["center"]
bld = cfg["workspace"]["build"]["center"]
shot([sup[0], sup[1], 0.02], 0.62, 180, -62, "scene_supply")
# finished structure: put the target kinds' blocks at their target poses
targets = A.target_poses(s, cfg)
used = set()
for T, kind in zip(targets, target_kinds):
    i = next(j for j, k in enumerate(kinds) if k == kind and j not in used)
    used.add(i)
    sim.sc.set_block(d, i, T)
for j in range(len(kinds)):
    if j not in used:
        sim.sc.set_block(d, j, np.array([[1, 0, 0, 2.0 + j], [0, 1, 0, 2.0], [0, 0, 1, 0.01], [0, 0, 0, 1]], float))
q = np.array(cfg.seed_q, float).copy()
q[0] += np.radians(150)        # swing the arm out of the picture
sim.sc.set_arm(d, q)
mujoco.mj_forward(m, d)
shot([bld[0], bld[1], 0.07], 0.5, 160, -20, "scene_built")
sim.close()
