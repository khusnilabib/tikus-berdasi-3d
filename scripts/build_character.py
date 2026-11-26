#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_character.py
Membangun karakter "tikus berdasi" (kepala tikus + anggota badan manusia + dasi
merah) secara prosedural, lalu mengekspornya sebagai GLB siap pakai untuk
Babylon.js.

Pemakaian:
    pip install trimesh numpy matplotlib
    python scripts/build_character.py

Output:
    assets/mouse_character.glb  -> aset game (glTF 2.0 biner)
    docs/preview.png            -> pratinjau render cepat (matplotlib)
"""
import json
import math
import os
import struct

import numpy as np
import trimesh
from trimesh.transformations import rotation_matrix as rotm
from trimesh.visual import TextureVisuals
from trimesh.visual.material import PBRMaterial

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
GLB_PATH = os.path.join(ROOT, "assets", "mouse_character.glb")
PNG_PATH = os.path.join(ROOT, "docs", "preview.png")

# ---------------------------------------------------------------------------
# Palet warna (RGBA, 0-255)
# ---------------------------------------------------------------------------
FUR     = (158, 158, 170, 255)   # bulu abu-abu
CREAM   = (235, 229, 218, 255)   # moncong krem
EAR_IN  = (243, 166, 186, 255)   # dalam telinga pink
NOSE    = (214, 92, 118, 255)    # hidung pink
SHIRT   = (250, 250, 246, 255)   # kemeja putih
TIE     = (198, 58, 55, 255)     # dasi merah
PANTS   = (56, 74, 94, 255)      # celana navy
SHOE    = (88, 58, 40, 255)      # sepatu coklat
EYE     = (24, 24, 26, 255)      # mata
GLINT   = (255, 255, 255, 255)   # kilau mata
WHISKER = (70, 70, 74, 255)      # kumis
TAIL    = (214, 142, 142, 255)   # ekor pink

scene = trimesh.Scene()


def add(name, mesh, color, pos=None, rots=None, scale=None, double=False):
    """Terapkan scale -> rotasi (derajat, sumbu) -> translasi, lalu tambahkan."""
    if scale is not None:
        mesh.apply_scale(scale)
    for ang, axis in (rots or []):
        mesh.apply_transform(rotm(math.radians(ang), axis))
    if pos is not None:
        mesh.apply_translation(pos)
    mesh.visual = TextureVisuals(material=PBRMaterial(
        baseColorFactor=color, metallicFactor=0.0, roughnessFactor=0.85,
        doubleSided=double))
    scene.add_geometry(mesh, node_name=name, geom_name=name)
    return mesh


def sphere(r, subdiv=3):
    return trimesh.creation.icosphere(subdivisions=subdiv, radius=r)


def capsule_y(r, seg):
    """Kapsul dengan sumbu panjang vertikal (Y). Tinggi total = seg + 2*r."""
    c = trimesh.creation.capsule(radius=r, height=seg)
    if c.extents[2] > c.extents[1]:  # sumbu panjang masih di Z -> putar ke Y
        c.apply_transform(rotm(math.radians(-90), [1, 0, 0]))
    return c


def collar_mesh(major=0.105, minor=0.035):
    """Torus kerah berdiri (lubang sejajar sumbu Y)."""
    t = trimesh.creation.torus(major, minor)
    if t.extents[1] < 0.5 * t.extents[0]:  # sudah berdiri tegak
        return t
    t.apply_transform(rotm(math.radians(90), [1, 0, 0]))
    return t


def limb(name, color, r, seg, root, splay_deg):
    """Lengan/kaki menggantung dari titik root dengan sudut sebar (bidang XY)."""
    cap = capsule_y(r, seg)
    cap.apply_translation((0.0, -(seg / 2.0 + r), 0.0))  # pangkal tepat di origin
    add(name, cap, color, rots=[(splay_deg, [0, 0, 1])], pos=root)
    return seg + 2.0 * r


def tie_blade_mesh(w=0.034, h_knot=0.115, h_tip=0.26, t=0.011):
    """Prisma berlian (belah ketupat memanjang) untuk badan dasi."""
    ring = [(0.0, 0.0), (w, -h_knot), (0.0, -h_tip), (-w, -h_knot)]
    verts = [(x, y, t) for x, y in ring] + [(x, y, -t) for x, y in ring]

    def quad(a, b, c, d):
        return [(a, b, c), (a, c, d)]

    faces = []
    faces += quad(0, 1, 2, 3)          # sisi depan
    faces += quad(7, 6, 5, 4)          # sisi belakang
    for i in range(4):
        j = (i + 1) % 4
        faces += quad(i, j, j + 4, i + 4)
    return trimesh.Trimesh(vertices=verts, faces=faces, process=True)


# ---------------------------------------------------------------------------
# Kepala tikus
# ---------------------------------------------------------------------------
add("Head", sphere(0.30, 4), FUR, pos=(0, 1.06, 0.02), scale=(1, 0.95, 1))
add("Muzzle", sphere(0.13, 3), CREAM, pos=(0, 0.985, 0.27), scale=(1.2, 0.75, 1.0))
add("Nose", sphere(0.05, 3), NOSE, pos=(0, 1.025, 0.40))
for s, tag in ((1, "L"), (-1, "R")):
    add(f"Eye{tag}", sphere(0.047, 2), EYE, pos=(s * 0.11, 1.14, 0.28))
    add(f"Glint{tag}", sphere(0.014, 1), GLINT,
        pos=(s * 0.135, 1.16, 0.322))
    add(f"Ear{tag}", sphere(0.135, 3), FUR, rots=[(s * 22, [0, 0, 1])],
        pos=(s * 0.19, 1.31, 0.02), scale=(1, 1, 0.35))
    add(f"EarInner{tag}", sphere(0.095, 3), EAR_IN, rots=[(s * 22, [0, 0, 1])],
        pos=(s * 0.205, 1.302, 0.062), scale=(1, 1, 0.30))
    for i, fan in enumerate((-18.0, 0.0, 18.0), start=1):
        w = trimesh.creation.cylinder(radius=0.006, height=0.17, sections=6)
        add(f"Whisker{tag}{i}", w, WHISKER,
            rots=[(90, [0, 1, 0]), (-25, [0, 1, 0]), (s * fan, [0, 0, 1])],
            pos=(s * 0.16, 0.97, 0.30), double=True)

# ---------------------------------------------------------------------------
# Badan manusia (kemeja + kerah)
# ---------------------------------------------------------------------------
add("Torso", capsule_y(0.145, 0.12), SHIRT, pos=(0, 0.585, 0), scale=(1, 1, 0.85))
add("Collar", collar_mesh(), SHIRT, pos=(0, 0.775, 0))

# ---------------------------------------------------------------------------
# Dasi merah (simpul + badan dasi)
# ---------------------------------------------------------------------------
add("TieKnot", trimesh.creation.box((0.052, 0.052, 0.045)), TIE,
    rots=[(45, [0, 0, 1])], pos=(0, 0.775, 0.155))
add("TieBlade", tie_blade_mesh(), TIE, rots=[(-6, [1, 0, 0])],
    pos=(0, 0.75, 0.15), double=True)

# ---------------------------------------------------------------------------
# Lengan + tangan (pose A ringan)
# ---------------------------------------------------------------------------
for s, tag in ((1, "L"), (-1, "R")):
    L = limb(f"Arm{tag}", FUR, 0.048, 0.17, (s * 0.165, 0.72, 0), s * 18)
    end = (s * (0.165 + L * math.sin(math.radians(18))),
           0.72 - L * math.cos(math.radians(18)), 0.0)
    add(f"Hand{tag}", sphere(0.055, 2), FUR, pos=end)

# ---------------------------------------------------------------------------
# Celana + kaki + sepatu
# ---------------------------------------------------------------------------
add("Pants", trimesh.creation.box((0.25, 0.13, 0.19)), PANTS, pos=(0, 0.44, 0))
for s, tag in ((1, "L"), (-1, "R")):
    limb(f"Leg{tag}", PANTS, 0.056, 0.18, (s * 0.085, 0.42, 0), s * 3)
    add(f"Shoe{tag}", sphere(0.085, 2), SHOE,
        pos=(s * 0.10, 0.064, 0.05), scale=(1.05, 0.75, 1.55))

# ---------------------------------------------------------------------------
# Ekor tikus (rantai bola rapat di bidang YZ, melengkung seperti huruf J)
# ---------------------------------------------------------------------------
_n = 14
_ts = np.linspace(0.0, 1.0, _n)
for i, t in enumerate(_ts, start=1):
    ty = 0.46 - 0.37 * t + 0.02 * t * t
    tz = -0.08 - 0.22 * math.sin(math.pi * t)
    tr = 0.036 - 0.016 * t
    add(f"Tail{i}", sphere(tr, 2), TAIL, pos=(0.0, ty, tz))

# ---------------------------------------------------------------------------
# Ekspor GLB + validasi struktur glTF
# ---------------------------------------------------------------------------
os.makedirs(os.path.dirname(GLB_PATH), exist_ok=True)
scene.export(GLB_PATH)
print(f"GLB tersimpan: {GLB_PATH}")

with open(GLB_PATH, "rb") as f:
    magic, version, _length = struct.unpack("<4sII", f.read(12))
    assert magic == b"glTF" and version == 2, "Header GLB tidak valid"
    chunk_len, _ = struct.unpack("<I4s", f.read(8))
    doc = json.loads(f.read(chunk_len))
print(f"glTF {doc['asset']['version']} | node: {len(doc['nodes'])} | "
      f"mesh: {len(doc['meshes'])} | material: {len(doc['materials'])}")

check = trimesh.load(GLB_PATH)
total_tris = sum(len(m.faces) for m in check.geometry.values())
lo, hi = check.bounds
print(f"Geometri: {len(check.geometry)} bagian | {total_tris} segitiga | "
      f"bbox: {hi[0]-lo[0]:.2f} x {hi[1]-lo[1]:.2f} x {hi[2]-lo[2]:.2f}")


# ---------------------------------------------------------------------------
# Pratinjau render cepat (matplotlib)
# ---------------------------------------------------------------------------
def render_preview(glb_path, out_path):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    except Exception as exc:  # matplotlib opsional
        print(f"Preview dilewati ({exc})")
        return
    model = trimesh.load(glb_path)
    light = np.array([0.35, 0.75, 0.55])
    light /= np.linalg.norm(light)
    fig = plt.figure(figsize=(11, 6), facecolor="#f3f5f9", constrained_layout=True)
    for k, (judul, azim) in enumerate((("Tampak depan", 90), ("Tampak 3/4", 55)), 1):
        ax = fig.add_subplot(1, 2, k, projection="3d")
        ax.set_facecolor("#f3f5f9")
        for mesh in model.geometry.values():
            tri = mesh.vertices[mesh.faces][:, :, [0, 2, 1]]  # (x, depan, atas)
            nrm = mesh.face_normals[:, [0, 2, 1]]
            mat = getattr(mesh.visual, "material", None)
            col = np.asarray(getattr(mat, "baseColorFactor", (255, 255, 255, 255)),
                             dtype=float) / 255.0
            inten = 0.52 + 0.48 * np.clip(nrm @ light, 0.0, 1.0)
            fc = np.clip(col[:3][None, :] * inten[:, None], 0.0, 1.0)
            fc = np.column_stack([fc, np.full((len(fc), 1), col[3])])
            ax.add_collection3d(Poly3DCollection(tri, facecolors=fc, edgecolors="none"))
        ax.set_xlim(-0.5, 0.5)
        ax.set_ylim(-0.55, 0.60)
        ax.set_zlim(-0.10, 1.50)
        ax.set_box_aspect((1.0, 1.15, 1.6))
        ax.view_init(elev=9, azim=azim)
        ax.set_axis_off()
        ax.set_title(judul, fontsize=11, color="#2a3242")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    fig.savefig(out_path, dpi=115, facecolor=fig.get_facecolor())
    print(f"Preview tersimpan: {out_path}")


render_preview(GLB_PATH, PNG_PATH)
