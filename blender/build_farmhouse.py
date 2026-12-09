"""
Parametric Blender Python (bpy) builder for Farmhouse 001 (日式庭園休閒農舍).
Reads dimensions from model_config.json and builds the complete 3D architecture,
garden, interior rooms, annex, sunken bath pool, PBR materials, lights, and cameras.
Saves output to blender/farmhouse.blend.
"""
import json
import math
import os
import sys

import bpy
import bmesh
from mathutils import Vector, Euler

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "model_config.json")
TEX_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "docs", "assets", "textures"))
BLEND_OUT = os.path.join(BASE_DIR, "farmhouse.blend")

with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    CFG = json.load(f)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0


def ensure_collection(name, parent=None):
    if name in bpy.data.collections:
        col = bpy.data.collections[name]
    else:
        col = bpy.data.collections.new(name)
        if parent is None:
            bpy.context.scene.collection.children.link(col)
        else:
            parent.children.link(col)
    return col


def link_to_collections(obj, col_names):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    for cname in col_names:
        col = ensure_collection(cname)
        if obj.name not in col.objects:
            col.objects.link(obj)


def make_empty(name, parent=None, location=(0, 0, 0), col_names=("SITE",)):
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_type = "PLAIN_AXES"
    empty.empty_display_size = 0.25
    empty.location = location
    if parent:
        empty.parent = parent
    link_to_collections(empty, col_names)
    return empty


def load_tex(filename):
    path = os.path.join(TEX_DIR, filename)
    if os.path.exists(path):
        img = bpy.data.images.load(path, check_existing=True)
        return img
    return None


def make_pbr_mat(
    name,
    base_color=(0.8, 0.8, 0.8, 1.0),
    roughness=0.5,
    metallic=0.0,
    tex_file=None,
    uv_scale=(1.0, 1.0),
    emission_color=None,
    emission_strength=0.0,
    alpha=1.0,
    transmission=0.0,
):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (450, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (150, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    if "Transmission Weight" in bsdf.inputs and transmission > 0:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if emission_color and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = emission_color
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    if alpha < 1.0:
        mat.blend_method = "BLEND"

    img = load_tex(tex_file) if tex_file else None
    if img:
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        tex_coord.location = (-600, 0)
        mapping = nt.nodes.new("ShaderNodeMapping")
        mapping.location = (-400, 0)
        mapping.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.location = (-160, 0)
        tex.image = img
        tex.projection = "BOX"
        tex.projection_blend = 0.1
        nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
        nt.links.new(mapping.outputs["Vector"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = base_color

    return mat


def create_box(name, size, center, mat, parent=None, col_names=("SITE",), rot=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = center
    obj.rotation_euler = rot
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    link_to_collections(obj, col_names)
    return obj


def create_cylinder(name, radius, depth, center, mat, segments=20, parent=None, col_names=("SITE",), rot=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius,
        radius2=radius,
        depth=depth,
    )
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = center
    obj.rotation_euler = rot
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    link_to_collections(obj, col_names)
    return obj


def create_sphere(name, radius, center, mat, segments=16, rings=10, parent=None, col_names=("GARDEN",), scale=(1, 1, 1)):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=radius)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = center
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    link_to_collections(obj, col_names)
    return obj


def create_arc_slab(name, center_xy, r_inner, r_outer, z_bottom, height, a_start, a_end, steps, mat, parent=None, col_names=("FLOOR_02",)):
    """Create a curved arc wall or balcony floor slab."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    verts_bot_in = []
    verts_bot_out = []
    verts_top_in = []
    verts_top_out = []
    cx, cy = center_xy
    for i in range(steps + 1):
        ang = a_start + (a_end - a_start) * (i / steps)
        ca, sa = math.cos(ang), math.sin(ang)
        verts_bot_in.append(bm.verts.new((cx + r_inner * ca, cy + r_inner * sa, z_bottom)))
        verts_bot_out.append(bm.verts.new((cx + r_outer * ca, cy + r_outer * sa, z_bottom)))
        verts_top_in.append(bm.verts.new((cx + r_inner * ca, cy + r_inner * sa, z_bottom + height)))
        verts_top_out.append(bm.verts.new((cx + r_outer * ca, cy + r_outer * sa, z_bottom + height)))

    for i in range(steps):
        bm.faces.new((verts_bot_in[i], verts_bot_out[i], verts_bot_out[i + 1], verts_bot_in[i + 1]))
        bm.faces.new((verts_top_in[i], verts_top_in[i + 1], verts_top_out[i + 1], verts_top_out[i]))
        bm.faces.new((verts_bot_out[i], verts_top_out[i], verts_top_out[i + 1], verts_bot_out[i + 1]))
        bm.faces.new((verts_bot_in[i], verts_bot_in[i + 1], verts_top_in[i + 1], verts_top_in[i]))
    bm.faces.new((verts_bot_in[0], verts_top_in[0], verts_top_out[0], verts_bot_out[0]))
    bm.faces.new((verts_bot_in[-1], verts_bot_out[-1], verts_top_out[-1], verts_top_in[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    link_to_collections(obj, col_names)
    return obj


def create_wall_with_opening(name, p1, p2, z_bottom, height, thickness, openings, mat, parent=None, col_names=("EXTERIOR_WALLS",)):
    """
    Build a straight wall segment from p1=(x1,y1) to p2=(x2,y2) with rectangular openings.
    openings: list of (u0, u1, z0_rel, z1_rel) where u in [0, wall_length] and z_rel in [0, height].
    """
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    length = math.hypot(dx, dy)
    if length < 1e-4:
        return None
    angle = math.atan2(dy, dx)

    # Sort openings along u
    openings_sorted = sorted(openings, key=lambda o: o[0])
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()

    def add_seg(u0, u1, z0, z1):
        if u1 - u0 < 0.01 or z1 - z0 < 0.01:
            return
        res = bmesh.ops.create_cube(bm, size=1.0)
        verts = res["verts"]
        sx = u1 - u0
        sy = thickness
        sz = z1 - z0
        cx_local = (u0 + u1) * 0.5
        cz_local = z_bottom + (z0 + z1) * 0.5
        for v in verts:
            v.co.x = v.co.x * sx + cx_local
            v.co.y = v.co.y * sy
            v.co.z = v.co.z * sz + cz_local

    cur_u = 0.0
    for (ou0, ou1, oz0, oz1) in openings_sorted:
        ou0 = max(0.0, min(length, ou0))
        ou1 = max(ou0, min(length, ou1))
        if ou0 > cur_u:
            add_seg(cur_u, ou0, 0.0, height)
        if oz0 > 0.0:
            add_seg(ou0, ou1, 0.0, oz0)
        if oz1 < height:
            add_seg(ou0, ou1, oz1, height)
        cur_u = ou1
    if cur_u < length:
        add_seg(cur_u, length, 0.0, height)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = (p1[0], p1[1], 0.0)
    obj.rotation_euler = (0.0, 0.0, angle)
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    link_to_collections(obj, col_names)
    return obj


def create_window_unit(name, center, width, height, rot_z, frame_mat, glass_mat, parent=None, col_names=("EXTERIOR_WALLS",), panes=2):
    grp = make_empty(name, parent=parent, location=center, col_names=col_names)
    grp.rotation_euler = (0, 0, rot_z)
    ft = 0.05
    fd = 0.08
    create_box(name + "_Top", (width, fd, ft), (0, 0, height * 0.5 - ft * 0.5), frame_mat, grp, col_names)
    create_box(name + "_Bot", (width, fd, ft), (0, 0, -height * 0.5 + ft * 0.5), frame_mat, grp, col_names)
    create_box(name + "_Left", (ft, fd, height), (-width * 0.5 + ft * 0.5, 0, 0), frame_mat, grp, col_names)
    create_box(name + "_Right", (ft, fd, height), (width * 0.5 - ft * 0.5, 0, 0), frame_mat, grp, col_names)
    if panes >= 2:
        for i in range(1, panes):
            x_off = -width * 0.5 + width * (i / panes)
            create_box(f"{name}_Mullion_{i}", (ft * 0.8, fd * 0.8, height - ft * 2), (x_off, 0, 0), frame_mat, grp, col_names)
    create_box(name + "_Glass", (width - ft * 1.5, 0.02, height - ft * 1.5), (0, 0, 0), glass_mat, grp, col_names)
    return grp


def build_materials():
    return {
        "driveway": make_pbr_mat("Mat_Driveway_Paver", (0.5, 0.5, 0.5, 1), 0.82, 0.0, "driveway_paver.jpg", (0.5, 0.5)),
        "grass": make_pbr_mat("Mat_Grass_Lawn", (0.28, 0.48, 0.18, 1), 0.9, 0.0, "grass_lawn.jpg", (0.35, 0.35)),
        "soil": make_pbr_mat("Mat_Soil_Base", (0.24, 0.21, 0.17, 1), 0.95),
        "stone_wall": make_pbr_mat("Mat_Stone_Wall", (0.38, 0.36, 0.34, 1), 0.88, 0.0, "stone_wall.jpg", (0.45, 0.45)),
        "gate_stone": make_pbr_mat("Mat_Gate_Pillar_Stone", (0.76, 0.70, 0.59, 1), 0.8, 0.0, "gate_pillar_stone.jpg", (0.6, 0.6)),
        "concrete": make_pbr_mat("Mat_Concrete_Gray", (0.72, 0.71, 0.68, 1), 0.78),
        "iron_black": make_pbr_mat("Mat_Iron_Black", (0.10, 0.10, 0.11, 1), 0.38, 0.85),
        "steel_dark": make_pbr_mat("Mat_Steel_Dark", (0.18, 0.20, 0.22, 1), 0.42, 0.82),
        "stainless": make_pbr_mat("Mat_Stainless_Steel", (0.76, 0.78, 0.80, 1), 0.25, 0.92),
        "corrugated": make_pbr_mat("Mat_Corrugated_Metal", (0.68, 0.71, 0.74, 1), 0.42, 0.72, "corrugated_metal.jpg", (0.4, 0.4)),
        "facade_tile": make_pbr_mat("Mat_Facade_White_Tile", (0.91, 0.88, 0.84, 1), 0.45, 0.0, "facade_white_tile.jpg", (0.8, 0.8)),
        "white_wall": make_pbr_mat("Mat_Interior_White_Wall", (0.94, 0.93, 0.90, 1), 0.72),
        "white_tile": make_pbr_mat("Mat_White_Wall_Tile", (0.94, 0.94, 0.92, 1), 0.25, 0.0, "white_wall_tile.jpg", (0.8, 0.8)),
        "terrazzo": make_pbr_mat("Mat_Terrazzo_Floor", (0.75, 0.74, 0.72, 1), 0.28, 0.0, "terrazzo_floor.jpg", (0.6, 0.6)),
        "wood": make_pbr_mat("Mat_Wood_Plank", (0.65, 0.40, 0.20, 1), 0.42, 0.0, "wood_plank.jpg", (0.5, 0.5)),
        "wood_dark": make_pbr_mat("Mat_Wood_Dark", (0.36, 0.18, 0.09, 1), 0.42),
        "pergola_wood": make_pbr_mat("Mat_Pergola_Wood", (0.38, 0.25, 0.15, 1), 0.78),
        "sofa_black": make_pbr_mat("Mat_Sofa_Leather_Black", (0.09, 0.09, 0.10, 1), 0.42),
        "bed_fabric": make_pbr_mat("Mat_Bed_Fabric", (0.82, 0.78, 0.72, 1), 0.85),
        "bed_blanket": make_pbr_mat("Mat_Bed_Blanket", (0.45, 0.54, 0.60, 1), 0.85),
        "kitchen_teal": make_pbr_mat("Mat_Kitchen_Teal", (0.32, 0.50, 0.54, 1), 0.35),
        "ceramic_white": make_pbr_mat("Mat_Ceramic_White", (0.96, 0.96, 0.96, 1), 0.15),
        "glass": make_pbr_mat("Mat_Window_Glass", (0.72, 0.86, 0.92, 1), 0.05, 0.0, alpha=0.35, transmission=0.65),
        "window_frame": make_pbr_mat("Mat_Window_Frame", (0.28, 0.28, 0.30, 1), 0.35, 0.6),
        "foliage_dark": make_pbr_mat("Mat_Foliage_Dark", (0.14, 0.32, 0.11, 1), 0.85),
        "foliage_bright": make_pbr_mat("Mat_Foliage_Bright", (0.25, 0.48, 0.16, 1), 0.82),
        "rock_gray": make_pbr_mat("Mat_Landscape_Rock", (0.45, 0.44, 0.41, 1), 0.88),
        "pool_tile": make_pbr_mat("Mat_Pool_Tile", (0.78, 0.82, 0.85, 1), 0.25, 0.0, "pool_tile.jpg", (0.8, 0.8)),
        "water": make_pbr_mat("Mat_Pool_Water", (0.30, 0.68, 0.78, 1), 0.05, 0.0, alpha=0.58, transmission=0.6),
        "lamp_glow": make_pbr_mat("Mat_Lamp_Glow", (1.0, 0.88, 0.65, 1), 0.2, emission_color=(1.0, 0.82, 0.45, 1.0), emission_strength=6.0),
        "red_mat": make_pbr_mat("Mat_Welcome_Mat", (0.62, 0.14, 0.14, 1), 0.9),
    }


def build_site_and_garden(mats):
    site_root = make_empty("SITE", col_names=("SITE",))
    garden_root = make_empty("GARDEN", col_names=("GARDEN",))

    sw = CFG["site"]["width"]
    y0, y1 = CFG["site"]["y_min"], CFG["site"]["y_max"]
    sd = y1 - y0
    cy = (y0 + y1) * 0.5
    gt = CFG["site"]["ground_thickness"]

    # Base earth slab
    create_box("Site_Base_Ground", (sw + 0.6, sd + 0.6, gt), (0, cy, -gt * 0.5), mats["soil"], site_root, ("SITE",))

    # Main gray paver driveway (full front yard up to house, plus side walkway)
    create_box("Driveway_Main_Paver", (sw - 0.4, 21.8, 0.06), (0, -9.9, 0.03), mats["driveway"], site_root, ("SITE",))
    # Rear narrow service strip
    create_box("Site_Rear_Paving", (sw - 0.4, 21.8, 0.04), (0, 11.9, 0.02), mats["concrete"], site_root, ("SITE",))

    # Perimeter stone masonry wall (Left, Right, Rear, and Front flanking gate)
    wh = CFG["perimeter_wall"]["height"]
    wt = CFG["perimeter_wall"]["thickness"]
    # Left wall (X = -sw/2)
    create_box("Perimeter_Wall_Left", (wt, sd, wh), (-sw * 0.5, cy, wh * 0.5), mats["stone_wall"], site_root, ("SITE",))
    # Right wall (X = +sw/2)
    create_box("Perimeter_Wall_Right", (wt, sd, wh), (sw * 0.5, cy, wh * 0.5), mats["stone_wall"], site_root, ("SITE",))
    # Rear wall
    create_box("Perimeter_Wall_Rear", (sw, wt, wh), (0, y1 - wt * 0.5, wh * 0.5), mats["stone_wall"], site_root, ("SITE",))

    # Wall concrete pillars along Left & Right walls
    for py in range(int(y0 + 2), int(y1), 4):
        create_box(f"Wall_Pillar_L_{py}", (0.38, 0.38, wh + 0.18), (-sw * 0.5, py, (wh + 0.18) * 0.5), mats["concrete"], site_root, ("SITE",))
        create_box(f"Wall_Pillar_R_{py}", (0.38, 0.38, wh + 0.18), (sw * 0.5, py, (wh + 0.18) * 0.5), mats["concrete"], site_root, ("SITE",))

    # Front Gate (Culture stone pillars + black wrought iron double gate)
    gy = CFG["gate"]["y"]
    gw = CFG["gate"]["driveway_width"]
    ps = CFG["gate"]["pillar_size"]
    ph = CFG["gate"]["pillar_height"]
    # Flanking front walls
    flank_w = (sw - gw - ps * 2) * 0.5
    create_box("Front_Wall_Left", (flank_w, wt, wh), (-sw * 0.5 + flank_w * 0.5, gy, wh * 0.5), mats["stone_wall"], site_root, ("SITE",))
    create_box("Front_Wall_Right", (flank_w, wt, wh), (sw * 0.5 - flank_w * 0.5, gy, wh * 0.5), mats["stone_wall"], site_root, ("SITE",))

    for side, sx in [("Left", -gw * 0.5 - ps * 0.5), ("Right", gw * 0.5 + ps * 0.5)]:
        create_box(f"Gate_Pillar_{side}", (ps, ps, ph), (sx, gy, ph * 0.5), mats["gate_stone"], site_root, ("SITE",))
        create_box(f"Gate_Pillar_Cap_{side}", (ps + 0.24, ps + 0.24, 0.22), (sx, gy, ph + 0.11), mats["concrete"], site_root, ("SITE",))
        create_sphere(f"Gate_Pillar_Lamp_{side}", 0.12, (sx, gy, ph + 0.32), mats["lamp_glow"], parent=site_root, col_names=("SITE", "LIGHTING"))

    # Double iron gate leaves (slightly open inward for welcoming view)
    leaf_w = gw * 0.48
    gh = CFG["gate"]["gate_height"]
    for side, hx, ang in [("L", -gw * 0.5, 0.38), ("R", gw * 0.5, -0.38)]:
        leaf_grp = make_empty(f"Gate_Leaf_{side}", site_root, (hx, gy, 0.08), ("SITE",))
        leaf_grp.rotation_euler = (0, 0, ang)
        dir_s = 1.0 if side == "L" else -1.0
        # Outer frame
        create_box(f"Gate_Frame_Bot_{side}", (leaf_w, 0.05, 0.06), (dir_s * leaf_w * 0.5, 0, 0.12), mats["iron_black"], leaf_grp, ("SITE",))
        create_box(f"Gate_Frame_Top_{side}", (leaf_w, 0.05, 0.06), (dir_s * leaf_w * 0.5, 0, gh), mats["iron_black"], leaf_grp, ("SITE",))
        create_box(f"Gate_Frame_Mid_{side}", (leaf_w, 0.04, 0.05), (dir_s * leaf_w * 0.5, 0, gh * 0.45), mats["iron_black"], leaf_grp, ("SITE",))
        # Vertical bars
        for i in range(9):
            bx = dir_s * (0.08 + i * (leaf_w - 0.16) / 8.0)
            create_box(f"Gate_Bar_{side}_{i}", (0.025, 0.025, gh), (bx, 0, gh * 0.5), mats["iron_black"], leaf_grp, ("SITE",))

    # --- GARDEN ---
    # Left front lawn strip (curbed green area with pergola)
    create_box("Lawn_Left_Front", (4.8, 17.2, 0.08), (-5.4, -10.5, 0.07), mats["grass"], garden_root, ("GARDEN",))
    create_box("Lawn_Curb_Left", (0.12, 17.2, 0.13), (-3.0, -10.5, 0.09), mats["concrete"], garden_root, ("GARDEN",))
    # Right side narrow lawn strip along driveway
    create_box("Lawn_Right_Strip", (1.45, 19.0, 0.08), (7.05, -10.0, 0.07), mats["grass"], garden_root, ("GARDEN",))
    create_box("Lawn_Curb_Right", (0.10, 19.0, 0.12), (6.30, -10.0, 0.09), mats["concrete"], garden_root, ("GARDEN",))

    # Wooden Pergola (休閒涼亭) on Left Lawn
    pg = CFG["pergola"]
    px, py_c = pg["center_x"], pg["center_y"]
    pw, pd, ph_g = pg["width"], pg["depth"], pg["height"]
    perg_grp = make_empty("Garden_Pergola", garden_root, (px, py_c, 0.0), ("GARDEN",))
    # Circular/oval stone base platform
    create_cylinder("Pergola_Stone_Platform", 2.05, 0.10, (0, 0, 0.12), mats["concrete"], 28, perg_grp, ("GARDEN",))
    # 4 corner timber posts
    for dx in (-pw * 0.42, pw * 0.42):
        for dy in (-pd * 0.42, pd * 0.42):
            create_box(f"Pergola_Post_{dx:.1f}_{dy:.1f}", (0.16, 0.16, ph_g), (dx, dy, ph_g * 0.5 + 0.12), mats["pergola_wood"], perg_grp, ("GARDEN",))
    # Main cross beams
    for dy in (-pd * 0.42, pd * 0.42):
        create_box(f"Pergola_BeamY_{dy:.1f}", (pw + 0.6, 0.12, 0.18), (0, dy, ph_g + 0.08), mats["pergola_wood"], perg_grp, ("GARDEN",))
    # Slatted pergola rafters
    for i in range(9):
        rx = -pw * 0.48 + i * (pw * 0.96 / 8.0)
        create_box(f"Pergola_Rafter_{i}", (0.07, pd + 0.7, 0.12), (rx, 0, ph_g + 0.22), mats["pergola_wood"], perg_grp, ("GARDEN",))
    # Stone Table & 5 Stone Stools
    create_cylinder("Pergola_Stone_Table_Top", pg["table_radius"], 0.10, (0, 0, 0.82), mats["rock_gray"], 24, perg_grp, ("GARDEN",))
    create_cylinder("Pergola_Stone_Table_Leg", 0.24, 0.65, (0, 0, 0.47), mats["rock_gray"], 16, perg_grp, ("GARDEN",))
    for k in range(pg["stool_count"]):
        ang = 2 * math.pi * k / pg["stool_count"]
        sx_s = 1.08 * math.cos(ang)
        sy_s = 1.08 * math.sin(ang)
        create_cylinder(f"Pergola_Stool_{k}", 0.21, 0.42, (sx_s, sy_s, 0.38), mats["rock_gray"], 14, perg_grp, ("GARDEN",))

    # Three-head classic garden lamp near pergola
    lamp_grp = make_empty("Garden_Classic_Lamp", garden_root, (-6.2, -10.8, 0.1), ("GARDEN", "LIGHTING"))
    create_cylinder("Garden_Lamp_Pole", 0.06, 2.3, (0, 0, 1.15), mats["white_wall"], 12, lamp_grp, ("GARDEN", "LIGHTING"))
    for lx in (-0.28, 0.0, 0.28):
        create_sphere(f"Garden_Lamp_Bulb_{lx:.2f}", 0.11, (lx, 0, 2.42), mats["lamp_glow"], parent=lamp_grp, col_names=("GARDEN", "LIGHTING"))

    # Low pathway bollard lights
    for by in (-15.5, -11.5, -6.5, -2.5):
        create_cylinder(f"Bollard_L_{by}", 0.08, 0.48, (-3.25, by, 0.34), mats["iron_black"], 10, garden_root, ("GARDEN", "LIGHTING"))
        create_cylinder(f"Bollard_L_Glow_{by}", 0.075, 0.10, (-3.25, by, 0.56), mats["lamp_glow"], 10, garden_root, ("GARDEN", "LIGHTING"))

    # Shrubs, manicured Japanese pines, landscape rocks, and right-side tree row
    shrub_coords = [
        (-4.6, -15.5, 0.7), (-5.8, -14.2, 0.9), (-4.2, -13.2, 0.65),
        (-6.2, -16.8, 1.1), (-5.2, -3.5, 0.75), (-6.3, -2.0, 0.85),
        (-4.2, -1.2, 0.55), (6.9, -18.5, 0.7), (6.9, -15.5, 0.75),
    ]
    for idx, (sx_t, sy_t, sr) in enumerate(shrub_coords):
        create_sphere(f"Garden_Shrub_{idx}", sr, (sx_t, sy_t, sr * 0.65 + 0.08),
                      mats["foliage_bright"] if idx % 2 == 0 else mats["foliage_dark"],
                      parent=garden_root, col_names=("GARDEN",), scale=(1.1, 1.1, 0.78))

    # Row of small trees along right lawn strip (confirmed by aerial photo)
    for idx, ty in enumerate(range(-17, 1, 3)):
        tx = 7.05
        create_cylinder(f"Right_Tree_Trunk_{idx}", 0.08, 1.1, (tx, ty, 0.65), mats["pergola_wood"], 8, garden_root, ("GARDEN",))
        create_sphere(f"Right_Tree_Crown_{idx}", 0.68, (tx, ty, 1.65), mats["foliage_dark"], parent=garden_root, col_names=("GARDEN",), scale=(0.95, 0.95, 1.2))

    # Hero Japanese Pine near front-left gate
    create_cylinder("Pine_Trunk", 0.14, 1.8, (-6.5, -14.0, 1.0), mats["pergola_wood"], 10, garden_root, ("GARDEN",))
    for k, (px_o, py_o, pz_o, pr_o) in enumerate([(0, 0, 2.2, 0.9), (-0.6, 0.3, 1.85, 0.7), (0.6, -0.2, 1.95, 0.65)]):
        create_sphere(f"Pine_Pad_{k}", pr_o, (-6.5 + px_o, -14.0 + py_o, pz_o), mats["foliage_dark"], parent=garden_root, col_names=("GARDEN",), scale=(1.3, 1.2, 0.45))

    # Landscape rocks
    for idx, (rx, ry, rs) in enumerate([(-6.0, -10.0, 0.45), (-3.8, -12.0, 0.35), (-5.5, -4.5, 0.42)]):
        create_sphere(f"Landscape_Rock_{idx}", rs, (rx, ry, rs * 0.45 + 0.08), mats["rock_gray"], 10, 6, garden_root, ("GARDEN",), scale=(1.3, 1.0, 0.65))

    return site_root, garden_root


def build_floor_01(mats):
    mh = CFG["main_house"]
    x0, x1 = mh["x_min"], mh["x_max"]
    y0, y1 = mh["y_min"], mh["y_max"]
    z0 = mh["base_z"]
    h1 = mh["floor_1_height"]
    wt = mh["wall_thickness"]
    it = mh["interior_wall_thickness"]

    f1 = make_empty("FLOOR_01", col_names=("FLOOR_01",))
    f1_slab = make_empty("F1_SLAB", f1, col_names=("FLOOR_01",))
    f1_ext = make_empty("F1_EXTERIOR_WALLS", f1, col_names=("FLOOR_01", "EXTERIOR_WALLS"))
    f1_int = make_empty("F1_INTERIOR_WALLS", f1, col_names=("FLOOR_01", "INTERIOR_WALLS"))
    f1_furn = make_empty("F1_FURNITURE", f1, col_names=("FLOOR_01", "FURNITURE"))

    # Floor slabs (Right-front Living room: warm wood; rest: terrazzo; front porch)
    # Main terrazzo slab
    create_box("F1_Slab_Main", (x1 - x0, y1 - y0, 0.18), (0, (y0 + y1) * 0.5, z0 - 0.09), mats["terrazzo"], f1_slab, ("FLOOR_01",))
    # Living room wood flooring overlay (X: 0.2..5.9, Y: 2.2..6.8)
    create_box("F1_Living_Wood_Floor", (5.6, 4.6, 0.02), (3.0, 4.5, z0 + 0.01), mats["wood"], f1_slab, ("FLOOR_01",))
    # Front entrance porch floor & red welcome mat
    create_box("F1_Porch_Floor", (5.4, 1.9, 0.16), (3.1, 1.3, z0 - 0.08), mats["terrazzo"], f1_slab, ("FLOOR_01",))
    create_box("F1_Welcome_Mat", (1.2, 0.65, 0.015), (3.1, 1.95, z0 + 0.01), mats["red_mat"], f1_furn, ("FLOOR_01", "FURNITURE"))

    # Exterior Walls (1F)
    # Left wall (X = x0): two windows (Bedroom 1 & Bedroom 2)
    create_wall_with_opening("F1_Wall_Left", (x0, y0), (x0, y1), z0, h1, wt,
                             [(2.2, 3.8, 0.9, 2.3), (7.0, 8.6, 0.9, 2.3)],
                             mats["facade_tile"], f1_ext, ("FLOOR_01", "EXTERIOR_WALLS"))
    create_window_unit("F1_Win_Left1", (x0, y0 + 3.0, z0 + 1.6), 1.6, 1.4, math.pi * 0.5, mats["window_frame"], mats["glass"], f1_ext, ("FLOOR_01", "EXTERIOR_WALLS"))
    create_window_unit("F1_Win_Left2", (x0, y0 + 7.8, z0 + 1.6), 1.6, 1.4, math.pi * 0.5, mats["window_frame"], mats["glass"], f1_ext, ("FLOOR_01", "EXTERIOR_WALLS"))

    # Right wall (X = x1): Living room windows + Dining/Kitchen window
    create_wall_with_opening("F1_Wall_Right", (x1, y0 + 1.7), (x1, y1), z0, h1, wt,
                             [(1.2, 2.8, 0.9, 2.3), (5.5, 7.1, 1.0, 2.3)],
                             mats["facade_tile"], f1_ext, ("FLOOR_01", "EXTERIOR_WALLS"))
    create_window_unit("F1_Win_Right1", (x1, y0 + 3.7, z0 + 1.6), 1.6, 1.4, math.pi * 0.5, mats["window_frame"], mats["glass"], f1_ext, ("FLOOR_01", "EXTERIOR_WALLS"))
    create_window_unit("F1_Win_Right2", (x1, y0 + 8.0, z0 + 1.65), 1.6, 1.3, math.pi * 0.5, mats["window_frame"], mats["glass"], f1_ext, ("FLOOR_01", "EXTERIOR_WALLS"))

    # Front wall Left half (X: -6.0 .. 0.3 at Y = y0): Bedroom 1 front window
    create_wall_with_opening("F1_Wall_Front_L", (x0, y0), (0.4, y0), z0, h1, wt,
                             [(1.8, 4.2, 0.9, 2.3)],
                             mats["facade_tile"], f1_ext, ("FLOOR_01", "EXTERIOR_WALLS"))
    create_window_unit("F1_Win_Front_L", (-3.0, y0, z0 + 1.6), 2.4, 1.4, 0.0, mats["window_frame"], mats["glass"], f1_ext, ("FLOOR_01", "EXTERIOR_WALLS"), panes=3)

    # Front porch recessed wall (X: 0.4 .. 6.0 at Y = 2.2): Large Living Room glass entrance doors
    create_wall_with_opening("F1_Wall_Front_Entrance", (0.4, 2.2), (x1, 2.2), z0, h1, wt,
                             [(0.6, 4.8, 0.0, 2.5)],
                             mats["facade_tile"], f1_ext, ("FLOOR_01", "EXTERIOR_WALLS"))
    create_window_unit("F1_Entrance_Glass_Doors", (3.1, 2.2, z0 + 1.25), 4.2, 2.5, 0.0, mats["window_frame"], mats["glass"], f1_ext, ("FLOOR_01", "EXTERIOR_WALLS"), panes=4)
    # Porch right column
    create_box("F1_Porch_Col_R", (0.45, 0.45, h1), (x1 - 0.22, y0 + 0.22, z0 + h1 * 0.5), mats["facade_tile"], f1_ext, ("FLOOR_01", "EXTERIOR_WALLS"))
    # Porch arch beam
    create_box("F1_Porch_Header", (5.6, 0.35, 0.55), (3.1, y0 + 0.18, z0 + h1 - 0.27), mats["facade_tile"], f1_ext, ("FLOOR_01", "EXTERIOR_WALLS"))

    # Rear wall (Y = y1) connecting to Annex: Kitchen door & window
    create_wall_with_opening("F1_Wall_Rear", (x0, y1), (x1, y1), z0, h1, wt,
                             [(8.2, 9.3, 0.0, 2.15), (9.8, 11.2, 1.0, 2.2)],
                             mats["white_wall"], f1_ext, ("FLOOR_01", "EXTERIOR_WALLS"))
    create_window_unit("F1_Kitchen_Rear_Win", (4.5, y1, z0 + 1.6), 1.4, 1.2, 0.0, mats["window_frame"], mats["glass"], f1_ext, ("FLOOR_01", "EXTERIOR_WALLS"))

    # --- Interior Walls (1F) ---
    # Living room wood paneling (X = 0.4 separating Living Room from Bedroom 1/Hallway)
    create_wall_with_opening("F1_Wall_Living_Left", (0.4, 2.2), (0.4, 6.8), z0, h1, it,
                             [(3.4, 4.3, 0.0, 2.1)], mats["wood"], f1_int, ("FLOOR_01", "INTERIOR_WALLS"))
    # Living room rear wall (Y = 6.8) with doorway to Stair Hall
    create_wall_with_opening("F1_Wall_Living_Rear", (0.4, 6.8), (x1, 6.8), z0, h1, it,
                             [(0.4, 1.5, 0.0, 2.15)], mats["wood"], f1_int, ("FLOOR_01", "INTERIOR_WALLS"))
    # Wood wave ceiling coving in Living Room (simplified aesthetic ribs)
    create_box("F1_Living_Wood_Ceiling_Trim", (5.3, 4.3, 0.12), (3.1, 4.5, z0 + h1 - 0.15), mats["wood"], f1_int, ("FLOOR_01", "INTERIOR_WALLS"))

    # Bedroom 1 (Front-left: X: -6.0..0.4, Y: 0.5..5.6) + Ensuite Bath
    create_wall_with_opening("F1_Wall_Bed1_Rear", (x0, 5.6), (0.4, 5.6), z0, h1, it,
                             [(4.6, 5.5, 0.0, 2.1)], mats["white_wall"], f1_int, ("FLOOR_01", "INTERIOR_WALLS"))
    # Ensuite bathroom inside Bedroom 1 rear-left (X: -6.0..-3.8, Y: 4.0..5.6)
    create_wall_with_opening("F1_Wall_Bath1_Front", (x0, 4.0), (-3.8, 4.0), z0, h1, it, [], mats["white_tile"], f1_int, ("FLOOR_01", "INTERIOR_WALLS"))
    create_wall_with_opening("F1_Wall_Bath1_Right", (-3.8, 4.0), (-3.8, 5.6), z0, h1, it,
                             [(0.3, 1.1, 0.0, 2.05)], mats["white_tile"], f1_int, ("FLOOR_01", "INTERIOR_WALLS"))

    # Bedroom 2 (Rear-left: X: -6.0..-1.2, Y: 7.2..11.5)
    create_wall_with_opening("F1_Wall_Bed2_Front", (x0, 7.2), (-1.2, 7.2), z0, h1, it,
                             [(3.5, 4.4, 0.0, 2.1)], mats["white_wall"], f1_int, ("FLOOR_01", "INTERIOR_WALLS"))
    create_wall_with_opening("F1_Wall_Bed2_Right", (-1.2, 7.2), (-1.2, y1), z0, h1, it, [], mats["white_wall"], f1_int, ("FLOOR_01", "INTERIOR_WALLS"))

    # Corridor Small Bath (Bath 2: X: -1.2..0.4, Y: 5.6..7.2)
    create_wall_with_opening("F1_Wall_Bath2_L", (-1.2, 5.6), (-1.2, 7.2), z0, h1, it,
                             [(0.3, 1.1, 0.0, 2.05)], mats["white_tile"], f1_int, ("FLOOR_01", "INTERIOR_WALLS"))

    # Under-stair Bath (Bath 3: X: 0.4..2.4, Y: 8.6..11.5)
    create_wall_with_opening("F1_Wall_Bath3_L", (0.4, 8.6), (0.4, y1), z0, h1, it, [], mats["white_tile"], f1_int, ("FLOOR_01", "INTERIOR_WALLS"))
    create_wall_with_opening("F1_Wall_Bath3_F", (0.4, 8.6), (2.4, 8.6), z0, h1, it,
                             [(0.2, 1.0, 0.0, 2.05)], mats["white_tile"], f1_int, ("FLOOR_01", "INTERIOR_WALLS"))
    create_wall_with_opening("F1_Wall_Bath3_R", (2.4, 8.6), (2.4, y1), z0, h1, it, [], mats["white_tile"], f1_int, ("FLOOR_01", "INTERIOR_WALLS"))

    # Staircase (Central Stair Hall: X: 0.4..2.0, Y: 6.8..10.2)
    steps = 15
    for i in range(steps):
        sy = 7.0 + i * 0.22
        sz = z0 + (i + 0.5) * (h1 / steps)
        create_box(f"F1_Stair_Step_{i}", (1.15, 0.24, h1 / steps), (1.1, sy, sz), mats["terrazzo"], f1_slab, ("FLOOR_01",))
    # Wood handrail
    create_box("F1_Stair_Handrail", (0.08, 3.4, 0.08), (1.65, 8.6, z0 + 2.1), mats["wood_dark"], f1_slab, ("FLOOR_01",), rot=(0.75, 0, 0))

    # --- 1F Furniture ---
    # Living Room: Black leather 3-seater + 2-seater + coffee table + office desk + wood TV wall
    create_box("F1_Sofa_3", (2.1, 0.85, 0.78), (3.4, 5.8, z0 + 0.39), mats["sofa_black"], f1_furn, ("FLOOR_01", "FURNITURE"))
    create_box("F1_Sofa_2", (0.85, 1.65, 0.78), (1.8, 4.4, z0 + 0.39), mats["sofa_black"], f1_furn, ("FLOOR_01", "FURNITURE"))
    create_box("F1_Coffee_Table", (1.25, 0.70, 0.42), (3.2, 4.4, z0 + 0.21), mats["wood_dark"], f1_furn, ("FLOOR_01", "FURNITURE"))
    create_box("F1_Office_Desk", (1.45, 0.75, 0.76), (1.5, 6.1, z0 + 0.38), mats["wood_dark"], f1_furn, ("FLOOR_01", "FURNITURE"))
    create_box("F1_TV_Cabinet", (0.50, 3.6, 2.2), (5.55, 4.4, z0 + 1.1), mats["wood"], f1_furn, ("FLOOR_01", "FURNITURE"))

    # Bedroom 1: Double bed + Wardrobe + Dressing table
    create_box("F1_Bed1_Base", (1.85, 2.05, 0.45), (-4.2, 1.8, z0 + 0.225), mats["wood"], f1_furn, ("FLOOR_01", "FURNITURE"))
    create_box("F1_Bed1_Mattress", (1.80, 1.98, 0.22), (-4.2, 1.8, z0 + 0.55), mats["bed_blanket"], f1_furn, ("FLOOR_01", "FURNITURE"))
    create_box("F1_Bed1_Wardrobe", (0.62, 2.2, 2.1), (-0.1, 3.2, z0 + 1.05), mats["wood"], f1_furn, ("FLOOR_01", "FURNITURE"))

    # Bedroom 2: Double bed + side table
    create_box("F1_Bed2_Base", (1.85, 2.05, 0.45), (-3.8, 9.6, z0 + 0.225), mats["wood"], f1_furn, ("FLOOR_01", "FURNITURE"))
    create_box("F1_Bed2_Mattress", (1.80, 1.98, 0.22), (-3.8, 9.6, z0 + 0.55), mats["bed_fabric"], f1_furn, ("FLOOR_01", "FURNITURE"))

    # 3 Bathrooms fixtures
    for bname, (bx, by) in [("Bath1", (-5.2, 4.8)), ("Bath2", (-0.5, 6.4)), ("Bath3", (1.4, 10.6))]:
        create_box(f"F1_{bname}_Toilet", (0.42, 0.65, 0.72), (bx, by, z0 + 0.36), mats["ceramic_white"], f1_furn, ("FLOOR_01", "FURNITURE"))
        create_box(f"F1_{bname}_Sink", (0.55, 0.45, 0.80), (bx + 0.7, by, z0 + 0.40), mats["ceramic_white"], f1_furn, ("FLOOR_01", "FURNITURE"))
    # Bath 3 bathtub
    create_box("F1_Bath3_Tub", (0.80, 1.55, 0.52), (0.85, 10.2, z0 + 0.26), mats["ceramic_white"], f1_furn, ("FLOOR_01", "FURNITURE"))

    # Dining & Kitchen (X: 2.4..5.9, Y: 6.8..11.5)
    create_cylinder("F1_Dining_Table", 0.72, 0.06, (4.0, 8.8, z0 + 0.75), mats["wood_dark"], 24, f1_furn, ("FLOOR_01", "FURNITURE"))
    create_cylinder("F1_Dining_Table_Pedestal", 0.22, 0.72, (4.0, 8.8, z0 + 0.36), mats["wood_dark"], 12, f1_furn, ("FLOOR_01", "FURNITURE"))
    for k in range(6):
        ang = 2 * math.pi * k / 6
        create_box(f"F1_Dining_Chair_{k}", (0.44, 0.44, 0.88), (4.0 + 1.02 * math.cos(ang), 8.8 + 1.02 * math.sin(ang), z0 + 0.44),
                   mats["wood_dark"], f1_furn, ("FLOOR_01", "FURNITURE"), rot=(0, 0, ang))
    # Teal Kitchen Counter along Right wall
    create_box("F1_Kitchen_Counter", (0.65, 3.8, 0.86), (5.55, 9.2, z0 + 0.43), mats["kitchen_teal"], f1_furn, ("FLOOR_01", "FURNITURE"))
    create_box("F1_Kitchen_RangeHood", (0.55, 0.90, 0.45), (5.55, 10.2, z0 + 2.05), mats["stainless"], f1_furn, ("FLOOR_01", "FURNITURE"))
    create_box("F1_Kitchen_Fridge", (0.75, 0.75, 1.78), (2.9, 7.3, z0 + 0.89), mats["concrete"], f1_furn, ("FLOOR_01", "FURNITURE"))

    return f1


def build_floor_02(mats):
    mh = CFG["main_house"]
    x0, x1 = mh["x_min"], mh["x_max"]
    y0, y1 = mh["y_min"], mh["y_max"]
    z1 = mh["base_z"] + mh["floor_1_height"]
    h2 = mh["floor_2_height"]
    wt = mh["wall_thickness"]
    it = mh["interior_wall_thickness"]

    f2 = make_empty("FLOOR_02", col_names=("FLOOR_02",))
    f2_slab = make_empty("F2_SLAB", f2, col_names=("FLOOR_02",))
    f2_ext = make_empty("F2_EXTERIOR_WALLS", f2, col_names=("FLOOR_02", "EXTERIOR_WALLS"))
    f2_int = make_empty("F2_INTERIOR_WALLS", f2, col_names=("FLOOR_02", "INTERIOR_WALLS"))
    f2_furn = make_empty("F2_FURNITURE", f2, col_names=("FLOOR_02", "FURNITURE"))

    # 2F Floor Slab (with stair cutout)
    create_box("F2_Slab_Left", (6.4, y1 - y0, 0.18), (-2.8, (y0 + y1) * 0.5, z1 - 0.09), mats["terrazzo"], f2_slab, ("FLOOR_02",))
    create_box("F2_Slab_RightFront", (5.6, 6.3, 0.18), (3.2, 3.65, z1 - 0.09), mats["terrazzo"], f2_slab, ("FLOOR_02",))
    create_box("F2_Slab_RightBack", (4.0, 4.7, 0.18), (4.0, 9.15, z1 - 0.09), mats["terrazzo"], f2_slab, ("FLOOR_02",))
    # Front-left bedroom wood floor overlay
    create_box("F2_Bed1_WoodFloor", (4.8, 5.0, 0.02), (-3.5, 3.0, z1 + 0.01), mats["wood"], f2_slab, ("FLOOR_02",))

    # 2F Curved Balcony (Right Front: center (3.1, 0.5))
    arc = mh["arc_balcony"]
    create_arc_slab("F2_Arc_Balcony_Floor", (arc["center_x"], arc["front_y"]), 0.05, arc["radius"], z1 - 0.16, 0.16,
                    math.pi, 2 * math.pi, 18, mats["terrazzo"], f2_slab, ("FLOOR_02",))
    # Curved low tile parapet + baluster railing
    create_arc_slab("F2_Arc_Balcony_BaseWall", (arc["center_x"], arc["front_y"]), arc["radius"] - 0.18, arc["radius"], z1, 0.36,
                    math.pi, 2 * math.pi, 18, mats["facade_tile"], f2_slab, ("FLOOR_02", "EXTERIOR_WALLS"))
    create_arc_slab("F2_Arc_Balcony_TopRail", (arc["center_x"], arc["front_y"]), arc["radius"] - 0.20, arc["radius"] + 0.02, z1 + 0.88, 0.12,
                    math.pi, 2 * math.pi, 18, mats["facade_tile"], f2_slab, ("FLOOR_02", "EXTERIOR_WALLS"))
    # Balusters along arc
    for i in range(13):
        ang = math.pi + (math.pi) * (i + 0.5) / 13.0
        bx = arc["center_x"] + (arc["radius"] - 0.09) * math.cos(ang)
        by = arc["front_y"] + (arc["radius"] - 0.09) * math.sin(ang)
        create_cylinder(f"F2_Baluster_{i}", 0.055, 0.52, (bx, by, z1 + 0.62), mats["ceramic_white"], 10, f2_slab, ("FLOOR_02", "EXTERIOR_WALLS"))

    # Left-front straight balcony ledge
    create_box("F2_Left_Balcony_Floor", (6.0, 0.9, 0.16), (-3.0, y0 - 0.45, z1 - 0.08), mats["terrazzo"], f2_slab, ("FLOOR_02",))
    create_box("F2_Left_Balcony_Rail", (6.0, 0.16, 0.95), (-3.0, y0 - 0.85, z1 + 0.475), mats["facade_tile"], f2_slab, ("FLOOR_02", "EXTERIOR_WALLS"))

    # 2F Exterior Walls
    create_wall_with_opening("F2_Wall_Left", (x0, y0), (x0, y1), z1, h2, wt,
                             [(1.8, 3.4, 0.9, 2.3), (7.2, 8.8, 0.9, 2.3)], mats["facade_tile"], f2_ext, ("FLOOR_02", "EXTERIOR_WALLS"))
    create_window_unit("F2_Win_L1", (x0, y0 + 2.6, z1 + 1.6), 1.6, 1.4, math.pi * 0.5, mats["window_frame"], mats["glass"], f2_ext, ("FLOOR_02", "EXTERIOR_WALLS"))
    create_window_unit("F2_Win_L2", (x0, y0 + 8.0, z1 + 1.6), 1.6, 1.4, math.pi * 0.5, mats["window_frame"], mats["glass"], f2_ext, ("FLOOR_02", "EXTERIOR_WALLS"))

    create_wall_with_opening("F2_Wall_Right", (x1, y0), (x1, y1), z1, h2, wt,
                             [(2.2, 3.8, 0.9, 2.3), (7.5, 9.1, 0.9, 2.3)], mats["facade_tile"], f2_ext, ("FLOOR_02", "EXTERIOR_WALLS"))
    create_window_unit("F2_Win_R1", (x1, y0 + 3.0, z1 + 1.6), 1.6, 1.4, math.pi * 0.5, mats["window_frame"], mats["glass"], f2_ext, ("FLOOR_02", "EXTERIOR_WALLS"))
    create_window_unit("F2_Win_R2", (x1, y0 + 8.3, z1 + 1.6), 1.6, 1.4, math.pi * 0.5, mats["window_frame"], mats["glass"], f2_ext, ("FLOOR_02", "EXTERIOR_WALLS"))

    create_wall_with_opening("F2_Wall_Front", (x0, y0), (x1, y0), z1, h2, wt,
                             [(1.2, 4.6, 0.8, 2.3), (7.6, 10.6, 0.0, 2.35)], mats["facade_tile"], f2_ext, ("FLOOR_02", "EXTERIOR_WALLS"))
    create_window_unit("F2_Front_Shoji_Win", (-3.1, y0, z1 + 1.55), 3.4, 1.5, 0.0, mats["wood"], mats["glass"], f2_ext, ("FLOOR_02", "EXTERIOR_WALLS"), panes=4)
    create_window_unit("F2_Arc_Balcony_Door", (3.1, y0, z1 + 1.18), 3.0, 2.35, 0.0, mats["window_frame"], mats["glass"], f2_ext, ("FLOOR_02", "EXTERIOR_WALLS"), panes=3)

    create_wall_with_opening("F2_Wall_Rear", (x0, y1), (x1, y1), z1, h2, wt,
                             [(2.0, 3.6, 0.9, 2.2), (8.4, 10.0, 0.9, 2.2)], mats["facade_tile"], f2_ext, ("FLOOR_02", "EXTERIOR_WALLS"))

    # 2F Interior Walls (Living Room + 4 Bedrooms + 2 Baths [Estimated layout])
    create_wall_with_opening("F2_Wall_Center_X", (0.2, y0), (0.2, 6.2), z1, h2, it,
                             [(2.0, 3.1, 0.0, 2.1)], mats["white_wall"], f2_int, ("FLOOR_02", "INTERIOR_WALLS"))
    create_wall_with_opening("F2_Wall_Bed1_Rear", (x0, 5.8), (0.2, 5.8), z1, h2, it,
                             [(4.2, 5.1, 0.0, 2.1)], mats["white_wall"], f2_int, ("FLOOR_02", "INTERIOR_WALLS"))
    create_wall_with_opening("F2_Wall_Living_Rear", (0.2, 6.2), (x1, 6.2), z1, h2, it,
                             [(0.4, 1.6, 0.0, 2.15)], mats["white_wall"], f2_int, ("FLOOR_02", "INTERIOR_WALLS"))
    create_wall_with_opening("F2_Wall_Bed3_Front", (x0, 7.6), (-0.8, 7.6), z1, h2, it,
                             [(3.8, 4.7, 0.0, 2.1)], mats["white_wall"], f2_int, ("FLOOR_02", "INTERIOR_WALLS"))
    create_wall_with_opening("F2_Wall_Bed4_Front", (2.2, 7.4), (x1, 7.4), z1, h2, it,
                             [(0.4, 1.3, 0.0, 2.1)], mats["white_wall"], f2_int, ("FLOOR_02", "INTERIOR_WALLS"))

    # 2F Staircase up to 3F Terrace
    steps = 14
    for i in range(steps):
        sy = 7.0 + i * 0.22
        sz = z1 + (i + 0.5) * (h2 / steps)
        create_box(f"F2_Stair_Step_{i}", (1.15, 0.24, h2 / steps), (1.1, sy, sz), mats["terrazzo"], f2_slab, ("FLOOR_02",))

    # 2F Furniture
    # 2F Living Room (Right Front): Black L-shaped sofa + dark red wood TV cabinet + coffee table
    create_box("F2_Living_Sofa_A", (2.8, 0.85, 0.78), (4.3, 3.6, z1 + 0.39), mats["sofa_black"], f2_furn, ("FLOOR_02", "FURNITURE"))
    create_box("F2_Living_Sofa_B", (0.85, 1.8, 0.78), (5.3, 2.2, z1 + 0.39), mats["sofa_black"], f2_furn, ("FLOOR_02", "FURNITURE"))
    create_box("F2_Living_CoffeeTable", (1.1, 0.65, 0.42), (3.8, 2.3, z1 + 0.21), mats["wood_dark"], f2_furn, ("FLOOR_02", "FURNITURE"))
    create_box("F2_Living_TVCabinet", (0.50, 3.2, 1.65), (0.6, 3.2, z1 + 0.825), mats["wood_dark"], f2_furn, ("FLOOR_02", "FURNITURE"))

    # 2F Bedrooms (Estimated positions)
    for b_idx, (bx, by) in enumerate([(-3.5, 2.4), (-3.8, 9.6), (4.2, 9.6)]):
        create_box(f"F2_Bed_{b_idx}_Base", (1.8, 2.0, 0.42), (bx, by, z1 + 0.21), mats["wood"], f2_furn, ("FLOOR_02", "FURNITURE"))
        create_box(f"F2_Bed_{b_idx}_Mat", (1.75, 1.92, 0.20), (bx, by, z1 + 0.52), mats["bed_fabric"], f2_furn, ("FLOOR_02", "FURNITURE"))

    return f2


def build_floor_03_and_roof(mats):
    mh = CFG["main_house"]
    x0, x1 = mh["x_min"], mh["x_max"]
    y0, y1 = mh["y_min"], mh["y_max"]
    z2 = mh["base_z"] + mh["floor_1_height"] + mh["floor_2_height"]
    ph = mh["terrace_parapet_height"]

    f3 = make_empty("FLOOR_03", col_names=("FLOOR_03",))
    f3_slab = make_empty("F3_SLAB", f3, col_names=("FLOOR_03",))
    f3_furn = make_empty("F3_FURNITURE", f3, col_names=("FLOOR_03", "FURNITURE"))

    # 3F Terrace floor slab
    create_box("F3_Terrace_Slab", (x1 - x0, y1 - y0, 0.20), (0, (y0 + y1) * 0.5, z2 - 0.10), mats["terrazzo"], f3_slab, ("FLOOR_03",))
    # 3F Curved front parapet matching 2F arc balcony
    arc = mh["arc_balcony"]
    create_arc_slab("F3_Arc_Terrace_Floor", (arc["center_x"], arc["front_y"]), 0.05, arc["radius"], z2 - 0.18, 0.18,
                    math.pi, 2 * math.pi, 18, mats["terrazzo"], f3_slab, ("FLOOR_03",))
    create_arc_slab("F3_Arc_Parapet", (arc["center_x"], arc["front_y"]), arc["radius"] - 0.18, arc["radius"], z2, ph,
                    math.pi, 2 * math.pi, 18, mats["facade_tile"], f3_slab, ("FLOOR_03", "EXTERIOR_WALLS"))

    # 3F Parapet walls
    create_box("F3_Parapet_Front_L", (6.5, 0.20, ph), (-2.75, y0 + 0.1, z2 + ph * 0.5), mats["facade_tile"], f3_slab, ("FLOOR_03",))
    create_box("F3_Parapet_Left", (0.20, y1 - y0, ph), (x0 + 0.1, (y0 + y1) * 0.5, z2 + ph * 0.5), mats["facade_tile"], f3_slab, ("FLOOR_03",))
    create_box("F3_Parapet_Right", (0.20, y1 - y0, ph), (x1 - 0.1, (y0 + y1) * 0.5, z2 + ph * 0.5), mats["facade_tile"], f3_slab, ("FLOOR_03",))
    create_box("F3_Parapet_Rear", (x1 - x0, 0.20, ph), (0, y1 - 0.1, z2 + ph * 0.5), mats["facade_tile"], f3_slab, ("FLOOR_03",))

    # 3F Estimated outdoor table & chairs
    create_cylinder("F3_Outdoor_Table", 0.55, 0.72, (-2.8, 4.2, z2 + 0.36), mats["pergola_wood"], 18, f3_furn, ("FLOOR_03", "FURNITURE"))

    # --- ROOF (Stair Penthouse + Water Tank) ---
    roof = make_empty("ROOF", col_names=("ROOF",))
    p_h = mh["stair_penthouse_height"]
    create_wall_with_opening("Roof_Penthouse_Front", (0.3, 6.8), (2.2, 6.8), z2, p_h, 0.18, [(0.4, 1.3, 0.0, 2.05)], mats["facade_tile"], roof, ("ROOF",))
    create_wall_with_opening("Roof_Penthouse_Left", (0.3, 6.8), (0.3, 10.6), z2, p_h, 0.18, [], mats["facade_tile"], roof, ("ROOF",))
    create_wall_with_opening("Roof_Penthouse_Right", (2.2, 6.8), (2.2, 10.6), z2, p_h, 0.18, [], mats["facade_tile"], roof, ("ROOF",))
    create_wall_with_opening("Roof_Penthouse_Rear", (0.3, 10.6), (2.2, 10.6), z2, p_h, 0.18, [], mats["facade_tile"], roof, ("ROOF",))
    create_box("Roof_Penthouse_Cap", (2.3, 4.2, 0.18), (1.25, 8.7, z2 + p_h + 0.09), mats["concrete"], roof, ("ROOF",))

    # Stainless steel cylindrical water tank (visible in photos on roof/terrace)
    create_cylinder("Roof_Water_Tank", 0.65, 1.55, (4.2, 9.6, z2 + 0.95), mats["stainless"], 20, roof, ("ROOF",))
    create_box("Roof_Water_Tank_Stand", (1.2, 1.2, 0.35), (4.2, 9.6, z2 + 0.175), mats["steel_dark"], roof, ("ROOF",))

    return f3, roof


def build_annex_and_pool(mats):
    an = CFG["annex"]
    bp = CFG["bath_pool"]
    ax0, ax1 = an["x_min"], an["x_max"]
    ay0, ay1 = an["y_min"], an["y_max"]
    eh = an["eave_height"]
    rh = an["ridge_height"]
    z0 = 0.12

    annex = make_empty("ANNEX", col_names=("ANNEX",))
    an_slab = make_empty("ANNEX_SLAB", annex, col_names=("ANNEX",))
    an_walls = make_empty("ANNEX_WALLS", annex, col_names=("ANNEX", "EXTERIOR_WALLS"))
    an_frame = make_empty("ANNEX_FRAME", annex, col_names=("ANNEX",))
    an_roof = make_empty("ANNEX_ROOF", annex, col_names=("ANNEX", "ROOF"))
    an_door = make_empty("ANNEX_ROLLING_DOOR", annex, col_names=("ANNEX",))
    an_furn = make_empty("ANNEX_FURNITURE", annex, col_names=("ANNEX", "FURNITURE"))

    # White tiled floor (split around sunken bath pool X:2.2..6.0, Y:16.5..20.1 so pool recesses cleanly)
    create_box("Annex_Floor_Main", (8.6, ay1 - ay0, 0.14), (-2.1, (ay0 + ay1) * 0.5, z0 - 0.07), mats["white_tile"], an_slab, ("ANNEX",))
    create_box("Annex_Floor_FrontR", (4.2, 5.0, 0.14), (4.3, 14.0, z0 - 0.07), mats["white_tile"], an_slab, ("ANNEX",))
    create_box("Annex_Floor_RearR", (4.2, 0.4, 0.14), (4.3, 20.3, z0 - 0.07), mats["white_tile"], an_slab, ("ANNEX",))

    # Left wall & Rear wall (corrugated exterior + white interior)
    create_wall_with_opening("Annex_Wall_Left", (ax0, ay0), (ax0, ay1), z0, eh, 0.18,
                             [(2.0, 3.4, 1.0, 2.2), (6.0, 7.4, 1.0, 2.2)], mats["corrugated"], an_walls, ("ANNEX", "EXTERIOR_WALLS"))
    create_wall_with_opening("Annex_Wall_Rear", (ax0, ay1), (ax1, ay1), z0, eh, 0.18,
                             [(2.5, 4.1, 1.0, 2.2), (8.2, 9.8, 1.0, 2.2)], mats["white_wall"], an_walls, ("ANNEX", "EXTERIOR_WALLS"))
    # Right wall with large Rolling Door opening
    create_wall_with_opening("Annex_Wall_Right", (ax1, ay0), (ax1, ay1), z0, eh, 0.18,
                             [(1.0, 5.2, 0.0, an["rolling_door_height"])], mats["corrugated"], an_walls, ("ANNEX", "EXTERIOR_WALLS"))

    # Stainless steel Rolling Door (鐵捲門)
    create_box("Annex_Rolling_Door", (0.10, an["rolling_door_width"], an["rolling_door_height"]),
               (ax1, ay0 + 3.1, z0 + an["rolling_door_height"] * 0.5), mats["corrugated"], an_door, ("ANNEX",))
    create_box("Annex_Rolling_Door_Box", (0.42, an["rolling_door_width"] + 0.3, 0.45),
               (ax1 - 0.15, ay0 + 3.1, z0 + an["rolling_door_height"] + 0.22), mats["stainless"], an_door, ("ANNEX",))

    # Steel H-columns and sloped roof trusses
    for cx in (ax0 + 0.15, 0.0, ax1 - 0.15):
        for cy in (ay0 + 0.3, (ay0 + ay1) * 0.5, ay1 - 0.3):
            if abs(cx) < 0.1 and cy < ay1 - 0.5:
                continue  # Keep interior open-span
            h_col = rh if abs(cx) < 0.1 else eh
            create_box(f"Annex_Col_{cx:.1f}_{cy:.1f}", (0.18, 0.18, h_col), (cx, cy, z0 + h_col * 0.5), mats["steel_dark"], an_frame, ("ANNEX",))

    slope_ang = math.atan2(rh - eh, (ax1 - ax0) * 0.5)
    rafter_len = math.hypot((ax1 - ax0) * 0.5, rh - eh) + 0.4
    for i in range(6):
        ry = ay0 + 0.4 + i * ((ay1 - ay0 - 0.8) / 5.0)
        create_box(f"Annex_Rafter_L_{i}", (rafter_len, 0.10, 0.14), ((ax0) * 0.5, ry, z0 + (eh + rh) * 0.5 - 0.08),
                   mats["steel_dark"], an_frame, ("ANNEX",), rot=(0, -slope_ang, 0))
        create_box(f"Annex_Rafter_R_{i}", (rafter_len, 0.10, 0.14), ((ax1) * 0.5, ry, z0 + (eh + rh) * 0.5 - 0.08),
                   mats["steel_dark"], an_frame, ("ANNEX",), rot=(0, slope_ang, 0))

    # Gable Metal Roof Panels
    create_box("Annex_Roof_L", (rafter_len + 0.3, ay1 - ay0 + 0.6, 0.06), (ax0 * 0.5, (ay0 + ay1) * 0.5, z0 + (eh + rh) * 0.5 + 0.06),
               mats["corrugated"], an_roof, ("ANNEX", "ROOF"), rot=(0, -slope_ang, 0))
    create_box("Annex_Roof_R", (rafter_len + 0.3, ay1 - ay0 + 0.6, 0.06), (ax1 * 0.5, (ay0 + ay1) * 0.5, z0 + (eh + rh) * 0.5 + 0.06),
               mats["corrugated"], an_roof, ("ANNEX", "ROOF"), rot=(0, slope_ang, 0))

    # Annex worktables / display case
    create_box("Annex_Worktable", (1.6, 0.8, 0.78), (-3.8, 17.5, z0 + 0.39), mats["stainless"], an_furn, ("ANNEX", "FURNITURE"))

    # --- BATH_POOL (下沉式泡澡池 in Annex corner) ---
    pool = make_empty("BATH_POOL", col_names=("BATH_POOL",))
    px0, px1 = bp["x_min"], bp["x_max"]
    py0, py1 = bp["y_min"], bp["y_max"]
    pw_p = px1 - px0
    pd_p = py1 - py0
    pcx, pcy = (px0 + px1) * 0.5, (py0 + py1) * 0.5
    dw_h = bp["dwarf_wall_height"]

    # Dwarf walls enclosing pool area (with step entry on front-left)
    create_box("Pool_Dwarf_Wall_Front", (pw_p - 1.1, 0.16, dw_h), (pcx + 0.55, py0, z0 + dw_h * 0.5), mats["white_wall"], pool, ("BATH_POOL",))
    create_box("Pool_Dwarf_Wall_Left", (0.16, pd_p, dw_h), (px0, pcy, z0 + dw_h * 0.5), mats["white_wall"], pool, ("BATH_POOL",))
    # Pool tiled rim & sunken basin
    create_box("Pool_Basin_Floor", (pw_p - 0.4, pd_p - 0.4, 0.08), (pcx, pcy, z0 - 0.35), mats["pool_tile"], pool, ("BATH_POOL",))
    create_box("Pool_Rim_Front", (pw_p - 0.8, 0.25, 0.35), (pcx + 0.3, py0 + 0.8, z0 + 0.05), mats["pool_tile"], pool, ("BATH_POOL",))
    create_box("Pool_Rim_Left", (0.25, pd_p - 0.8, 0.35), (px0 + 0.65, pcy + 0.2, z0 + 0.05), mats["pool_tile"], pool, ("BATH_POOL",))
    # Translucent water surface
    create_box("Pool_Water_Surface", (pw_p - 1.2, pd_p - 1.2, 0.04), (pcx + 0.2, pcy + 0.2, z0 - 0.08), mats["water"], pool, ("BATH_POOL",))
    # Entry steps
    for s in range(3):
        create_box(f"Pool_Step_{s}", (0.85, 0.28, 0.12), (px0 + 0.55, py0 + 0.15 + s * 0.28, z0 - 0.06 - s * 0.10), mats["pool_tile"], pool, ("BATH_POOL",))

    return annex, pool


def build_lighting_and_hotspots():
    light_root = make_empty("LIGHTING", col_names=("LIGHTING",))
    hotspots_root = make_empty("HOTSPOTS", col_names=("HOTSPOTS",))

    # Sun light
    sun_data = bpy.data.lights.new("Sun_Main", type="SUN")
    sun_data.energy = 3.8
    sun_data.angle = math.radians(2.5)
    sun_obj = bpy.data.objects.new("Sun_Main", sun_data)
    sun_obj.location = (12, -16, 22)
    sun_obj.rotation_euler = (math.radians(48), math.radians(15), math.radians(-35))
    sun_obj.parent = light_root
    link_to_collections(sun_obj, ("LIGHTING",))

    # Interior warm point lights (helpful for cutaway and night renders)
    interior_lights = [
        ("Light_1F_Living", (3.2, 4.5, 2.9), 220),
        ("Light_1F_Kitchen", (4.0, 9.0, 2.9), 180),
        ("Light_1F_Bed1", (-3.5, 2.5, 2.9), 140),
        ("Light_2F_Living", (3.2, 3.2, 6.2), 200),
        ("Light_Annex", (0.0, 15.8, 3.4), 260),
        ("Light_Pool", (4.2, 18.2, 2.4), 120),
        ("Light_Pergola", (-4.6, -7.5, 2.4), 90),
    ]
    for lname, lpos, energy in interior_lights:
        ldata = bpy.data.lights.new(lname, type="POINT")
        ldata.energy = energy
        ldata.color = (1.0, 0.88, 0.70)
        ldata.shadow_soft_size = 0.45
        lobj = bpy.data.objects.new(lname, ldata)
        lobj.location = lpos
        lobj.parent = light_root
        link_to_collections(lobj, ("LIGHTING",))

    # Hotspot anchor Empties
    hotspot_pts = [
        ("HS_Gate", (0.0, -20.6, 2.2)),
        ("HS_Driveway", (0.0, -10.5, 0.8)),
        ("HS_Pergola", (-4.6, -7.5, 1.8)),
        ("HS_Living_1F", (3.2, 4.5, 1.8)),
        ("HS_Bedroom1_1F", (-3.8, 2.4, 1.8)),
        ("HS_Kitchen_1F", (4.2, 9.0, 1.8)),
        ("HS_Stair_Hall", (1.1, 8.2, 2.0)),
        ("HS_Living_2F", (3.2, 3.0, 5.0)),
        ("HS_Balcony_2F", (3.0, -1.0, 4.8)),
        ("HS_Terrace_3F", (-1.5, 4.5, 7.6)),
        ("HS_Annex", (-1.0, 15.5, 2.2)),
        ("HS_Bath_Pool", (4.2, 18.2, 1.5)),
    ]
    for hname, hpos in hotspot_pts:
        make_empty(hname, hotspots_root, hpos, ("HOTSPOTS",))


def add_camera(name, loc, target, lens=32.0, ortho=False, ortho_scale=24.0):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.clip_start = 0.1
    cam_data.clip_end = 300.0
    if ortho:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    cam_obj = bpy.data.objects.new(name, cam_data)
    cam_obj.location = loc
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    link_to_collections(cam_obj, ("LIGHTING",))
    return cam_obj


def setup_cameras_and_world():
    # World Sky
    world = bpy.data.worlds.new("Farmhouse_World")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "NISHITA"
    sky.sun_elevation = math.radians(38)
    sky.sun_rotation = math.radians(140)
    bg.inputs["Strength"].default_value = 0.85
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    add_camera("CAM_A01_Exterior", (11.5, -26.5, 4.4), (0.0, 2.0, 2.8), lens=26.0)
    add_camera("CAM_A02_Aerial", (24.0, -26.0, 22.0), (0.0, 3.5, 2.5), lens=32.0)
    add_camera("CAM_A03_Cutaway", (18.5, -14.5, 13.5), (0.0, 8.5, 3.2), lens=34.0)
    cam_a04 = add_camera("CAM_A04_Floor01", (0.0, 10.5, 28.0), (0.0, 10.5, 1.5), ortho=True, ortho_scale=23.5)
    cam_a04.rotation_euler = (0.0, 0.0, -math.pi * 0.5)
    add_camera("CAM_A05_Floor02", (0.0, 5.8, 24.0), (0.0, 5.8, 4.8), ortho=True, ortho_scale=22.5)
    add_camera("CAM_A06_Terrace", (12.5, -9.0, 15.5), (0.0, 6.0, 7.2), lens=32.0)
    add_camera("CAM_A07_Exploded", (22.0, -18.0, 16.5), (0.0, 7.5, 5.5), lens=34.0)
    add_camera("CAM_A08_Night", (11.5, -26.5, 4.4), (0.0, 2.0, 2.8), lens=26.0)

    # Interior / Space detail cameras for hotspot cards
    add_camera("CAM_Room_Living1F", (1.2, 2.8, 1.75), (4.2, 5.2, 1.2), lens=24.0)
    add_camera("CAM_Room_Kitchen1F", (2.8, 7.2, 1.75), (4.8, 9.6, 1.1), lens=24.0)
    add_camera("CAM_Room_Living2F", (1.8, 1.4, 5.0), (4.2, 3.2, 4.4), lens=24.0)
    add_camera("CAM_Room_Pool", (0.2, 14.5, 2.2), (4.2, 18.2, 0.5), lens=26.0)

    bpy.context.scene.camera = bpy.data.objects["CAM_A01_Exterior"]


def main():
    clear_scene()
    mats = build_materials()
    build_site_and_garden(mats)
    build_floor_01(mats)
    build_floor_02(mats)
    build_floor_03_and_roof(mats)
    build_annex_and_pool(mats)
    build_lighting_and_hotspots()
    setup_cameras_and_world()

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    print(f"Successfully built and saved {BLEND_OUT}")


if __name__ == "__main__":
    main()
