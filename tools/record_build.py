"""Record a complete simulated build for the home page animation.

Runs the project's own Executor on the MuJoCo twin (scan -> plan -> pick/place -> verify) and samples,
at a fixed rate of simulated time, the arm joints, the gripper fingers and every block pose.
Also exports the visual geometry of the robot (decimated) and the kinematic chain, so the page can
replay the motion with forward kinematics instead of storing a pose per link per frame.

usage: python record_build.py <project dir> <preset> <out dir>
"""
import base64
import json
import os
import sys

proj, preset, out = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, proj)
os.chdir(proj)
from domino import scene as S  # noqa: E402

S.setup_gl()
import mujoco  # noqa: E402
import numpy as np  # noqa: E402

from domino import assembly as A, generator as Gn, simsetup  # noqa: E402
from domino.backends.sim import SimRobot  # noqa: E402
from domino.config import Config  # noqa: E402
from domino.executor import Executor  # noqa: E402

RATE = float(os.environ.get("RATE", "12"))      # samples per simulated second
SEED = int(os.environ.get("SEED", "1"))
os.makedirs(out, exist_ok=True)

cfg = Config.load()
s = Gn.preset(preset, cfg)
target_kinds = [b.kind or cfg.default_kind for b in s.blocks]
# more stock on the table than the design uses, as in the lab
n_supply = int(os.environ.get("SUPPLY", len(target_kinds)))
kinds = simsetup.supply_kinds(cfg, n_supply, SEED, target_kinds)
supply = simsetup.random_supply(cfg, len(kinds), SEED, kinds=kinds)
sim = SimRobot(cfg, supply, block_kinds=kinds)
m, d = sim.m, sim.d

arm_bodies = [b for b in range(1, m.nbody) if not m.body(b).name.startswith("block_")]
block_bodies = [b for b in range(m.nbody) if m.body(b).name.startswith("block_")]

frames = []
next_t = [0.0]
orig_step = sim._step


def step():
    orig_step()
    if d.time >= next_t[0]:
        next_t[0] += 1.0 / RATE
        row = [float(d.time)]
        for b in arm_bodies:
            j = m.body_jntadr[b]
            row.append(float(d.qpos[m.jnt_qposadr[j]]) if m.body_jntnum[b] == 1 else 0.0)
        for b in block_bodies:
            row += [float(v) for v in d.xpos[b]] + [float(v) for v in d.xquat[b]]
        frames.append(row)


sim._step = step
stages = []
ex = Executor(cfg, sim, log=lambda msg: stages.append((float(d.time), msg)), verify=True)
rep = ex.run(s)
sim.wait(1.0)
errs = simsetup.placement_errors(A.target_poses(s, cfg), sim.block_poses(), target_kinds, kinds)
print("ok", rep.ok, "robot time", round(rep.robot_time, 1), "frames", len(frames),
      "worst mm", max(e["pos_mm"] or 0 for e in errs), rep.error)

# ---- kinematic chain of the arm (world frame == base_link), MuJoCo conventions (quat w x y z)
chain = []
for b in arm_bodies:
    j = m.body_jntadr[b]
    jt = None
    if m.body_jntnum[b] == 1:
        jt = {"type": "hinge" if m.jnt_type[j] == mujoco.mjtJoint.mjJNT_HINGE else "slide",
              "axis": [float(v) for v in m.jnt_axis[j]], "pos": [float(v) for v in m.jnt_pos[j]]}
    chain.append({"name": m.body(b).name, "parent": arm_bodies.index(m.body_parentid[b]) if m.body_parentid[b] in arm_bodies else -1,
                  "pos": [float(v) for v in m.body_pos[b]], "quat": [float(v) for v in m.body_quat[b]], "joint": jt})

# ---- visual geometry per body (group 2), decimated meshes and primitives as triangle soups
try:
    import fast_simplification
except ImportError:
    fast_simplification = None


def rgba_of(g):
    mid = m.geom_matid[g]
    c = m.mat_rgba[mid] if mid >= 0 else m.geom_rgba[g]
    return [round(float(x), 3) for x in c[:3]]


def geom_tris(g):
    t = int(m.geom_type[g])
    sz = m.geom_size[g]
    if t == int(mujoco.mjtGeom.mjGEOM_MESH):
        mi = m.geom_dataid[g]
        va, vn = m.mesh_vertadr[mi], m.mesh_vertnum[mi]
        fa, fn = m.mesh_faceadr[mi], m.mesh_facenum[mi]
        V = m.mesh_vert[va:va + vn].astype(np.float32)
        F = m.mesh_face[fa:fa + fn].astype(np.int32)
        # MuJoCo stores these meshes as triangle soups: weld shared corners before simplifying
        _, first, inv = np.unique(np.round(V, 6), axis=0, return_index=True, return_inverse=True)
        V, F = V[first], inv.reshape(-1)[F]
        F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
        if fast_simplification is not None and len(F) > 600:
            V, F = fast_simplification.simplify(V.astype(np.float32), F.astype(np.int32), target_reduction=0.85)
        return V, F
    if t == int(mujoco.mjtGeom.mjGEOM_BOX):
        x, y, z = sz
        V = np.array([[sx * x, sy * y, sz_ * z] for sx in (-1, 1) for sy in (-1, 1) for sz_ in (-1, 1)], np.float32)
        F = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1],
                      [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]], np.int32)
        return V, F
    if t in (int(mujoco.mjtGeom.mjGEOM_CYLINDER), int(mujoco.mjtGeom.mjGEOM_CAPSULE)):
        r, h = sz[0], sz[1]
        n = 28
        ring = [(r * np.cos(2 * np.pi * k / n), r * np.sin(2 * np.pi * k / n)) for k in range(n)]
        V = [[x, y, -h] for x, y in ring] + [[x, y, h] for x, y in ring] + [[0, 0, -h], [0, 0, h]]
        F = []
        for k in range(n):
            a, b = k, (k + 1) % n
            F += [[a, b, n + b], [a, n + b, n + a], [2 * n, b, a], [2 * n + 1, n + a, n + b]]
        return np.array(V, np.float32), np.array(F, np.int32)
    return None


def to_body(g, V):
    R = np.zeros(9)
    mujoco.mju_quat2Mat(R, m.geom_quat[g])
    return V @ R.reshape(3, 3).T + m.geom_pos[g]


geo = []
for b in arm_bodies:
    parts = []
    for g in range(m.ngeom):
        if m.geom_bodyid[g] != b or m.geom_group[g] != 2:
            continue
        tri = geom_tris(g)
        if tri is None:
            continue
        V, F = tri
        V = to_body(g, V).astype(np.float32)
        parts.append({"color": rgba_of(g),
                      "v": base64.b64encode(V.tobytes()).decode(),
                      "f": base64.b64encode(F.astype(np.uint32).tobytes()).decode()})
    geo.append(parts)

block_dims = [[float(v) for v in m.geom_size[m.body_geomadr[b]] * 2] for b in block_bodies]
ws = cfg["workspace"]
meta = {
    "rate": RATE, "preset": preset, "robot_time": rep.robot_time, "kinds": kinds, "block_dims": block_dims,
    "table_z": float(cfg.table_z), "build": {k: ws["build"][k] for k in ws["build"] if k in ("center", "size", "yaw_deg")},
    "supply": {k: ws["supply"][k] for k in ws["supply"] if k in ("center", "size", "yaw_deg")},
    "chain": chain, "geometry": geo,
    "stages": [(t, msg) for t, msg in stages if msg.startswith(("Step", "step", "build order", "Done", "check"))][:80],
}
# frames: quantise to keep the file small; joint angles 1e-4 rad, positions 0.1 mm, quaternions 1e-4
F = np.array(frames, np.float64)
meta["frames"] = [[round(v, 4) for v in row] for row in F.tolist()]
with open(f"{out}/{preset}.json", "w") as fh:
    json.dump(meta, fh, separators=(",", ":"))
print("bytes", os.path.getsize(f"{out}/{preset}.json"))
sim.close()
