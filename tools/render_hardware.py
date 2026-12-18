"""Renders for the Hardware page, from MuJoCo.

  blocks.png   the two block types in their three resting poses (standalone scene, block sizes from the config)
  wrist.png    close-up of the UR7e wrist with the Hand-E gripper, the camera bracket and the camera (project scene)

usage: python render_hardware.py <project dir> <out dir>
"""
import os
import sys

proj, out = sys.argv[1], sys.argv[2]
sys.path.insert(0, proj)
os.chdir(proj)
from domino import scene as S  # noqa: E402

S.setup_gl()
import cv2  # noqa: E402
import mujoco  # noqa: E402
import numpy as np  # noqa: E402

from domino import simsetup  # noqa: E402
from domino.backends.sim import SimRobot  # noqa: E402
from domino.config import Config  # noqa: E402

os.makedirs(out, exist_ok=True)
cfg = Config.load()
sets = cfg["block_sets"]


def save(img, name, crop=None):
    if crop is not None:
        y0, y1, x0, x1 = crop
        img = img[y0:y1, x0:x1]
    cv2.imwrite(f"{out}/{name}", cv2.cvtColor(img, cv2.COLOR_RGB2BGR))


# ---------- blocks: thin and thick, upright / side / flat ----------
def block_xml():
    bodies = []
    x = -0.165
    for kind in ("thin", "thick"):
        b = sets[kind]
        L, W, T = b["L"], b["W"], b["T"]
        rgba = " ".join(f"{c:.3f}" for c in b["color"]) + " 1"
        # half sizes along x, y, z for each resting pose (upright stands on W x T, side on L x T, flat on L x W)
        poses = [("upright", (W / 2, T / 2, L / 2)), ("side", (L / 2, T / 2, W / 2)), ("flat", (L / 2, W / 2, T / 2))]
        for name, (hx, hy, hz) in poses:
            bodies.append(f'<body pos="{x:.4f} 0 {hz:.4f}" euler="0 0 -25"><geom type="box" size="{hx} {hy} {hz}" rgba="{rgba}" '
                          f'material="pla"/></body>')
            x += 0.066
        x += 0.012
    return f"""<mujoco>
  <visual><headlight ambient="0.42 0.42 0.42" diffuse="0.5 0.5 0.5" specular="0.05 0.05 0.05"/>
    <quality shadowsize="4096"/><rgba haze="0.955 0.962 0.972 1" fog="0.955 0.962 0.972 1"/><global offwidth="1800" offheight="900"/></visual>
  <asset><material name="pla" specular="0.25" shininess="0.35" reflectance="0"/>
    <material name="floor" rgba="0.955 0.962 0.972 1" specular="0" reflectance="0"/></asset>
  <worldbody>
    <light pos="0.25 -0.35 0.9" dir="-0.25 0.35 -0.9" diffuse="0.55 0.55 0.55" castshadow="true"/>
    <light pos="-0.4 -0.2 0.6" dir="0.4 0.2 -0.6" diffuse="0.2 0.2 0.22" castshadow="false"/>
    <geom type="plane" size="5 5 0.01" material="floor"/>
    {''.join(bodies)}
  </worldbody>
</mujoco>"""


m = mujoco.MjModel.from_xml_string(block_xml())
d = mujoco.MjData(m)
mujoco.mj_forward(m, d)
r = mujoco.Renderer(m, 900, 1800)
cam = mujoco.MjvCamera()
cam.lookat[:] = [0.0, 0.0, 0.018]
cam.distance, cam.azimuth, cam.elevation = 0.36, 90, -22
r.update_scene(d, cam)
img = r.render()
save(img, "blocks.png", crop=(300, 590, 150, 1650))
print("blocks.png")
r.close()
del r

# ---------- wrist close-up from the project scene ----------
kinds = simsetup.supply_kinds(cfg, 6, 1, ["thin"] * 3 + ["thick"] * 2)
sim = SimRobot(cfg, simsetup.random_supply(cfg, len(kinds), 1, kinds=kinds), block_kinds=kinds)
m, d = sim.m, sim.d
names = cfg["robot"]["joint_names"]
q = np.radians([20.0, -75.0, 95.0, -110.0, -90.0, 20.0])
for n, v in zip(names, q):
    j = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n)
    d.qpos[m.jnt_qposadr[j]] = v
mujoco.mj_forward(m, d)
b = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "wrist_3_link")
p = d.xpos[b].copy()
m.vis.global_.offwidth, m.vis.global_.offheight = 1400, 1000
r = mujoco.Renderer(m, 1000, 1400)
cam = mujoco.MjvCamera()
cam.lookat[:] = p + np.array([0.0, 0.0, -0.095])
cam.distance, cam.azimuth, cam.elevation = 0.40, 140, -6
opt = mujoco.MjvOption()
r.update_scene(d, cam, opt)
save(r.render(), "wrist.png")
print("wrist.png", p)

# ---------- the work cell: robot, supply area and build area ----------
sup = np.asarray(cfg.supply_polygon(0.0))[:, :2].mean(0)
bld = np.asarray(cfg.build_polygon(0.0))[:, :2].mean(0)
q = np.radians([0.0, -100.0, 110.0, -100.0, -90.0, 0.0])
for n, v in zip(names, q):
    j = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n)
    d.qpos[m.jnt_qposadr[j]] = v
mujoco.mj_forward(m, d)
cam = mujoco.MjvCamera()
c = (sup + bld) / 2
cam.lookat[:] = [c[0] * 0.75, c[1] * 0.75, 0.12]
cam.distance, cam.azimuth, cam.elevation = 1.45, 215, -32
r.update_scene(d, cam, opt)
save(r.render(), "cell.png")
print("cell.png", sup, bld)
