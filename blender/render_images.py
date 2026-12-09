"""
Automated Cycles GPU rendering script for Farmhouse 001 (A01-A08 + room shots).
Outputs 4K (3840x2160) clean PNG & JPG images to blender/renders/clean/
and room detail JPGs to docs/properties/farmhouse-001/images/rooms/.
"""
import json
import math
import os
import bpy

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BLEND_IN = os.path.join(BASE_DIR, "farmhouse.blend")
CONFIG_PATH = os.path.join(BASE_DIR, "model_config.json")
CLEAN_DIR = os.path.join(BASE_DIR, "renders", "clean")
ROOMS_DIR = os.path.abspath(
    os.path.join(BASE_DIR, "..", "docs", "properties", "farmhouse-001", "images", "rooms")
)
os.makedirs(CLEAN_DIR, exist_ok=True)
os.makedirs(ROOMS_DIR, exist_ok=True)

with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    CFG = json.load(f)


def setup_cycles(samples=48, width=3840, height=2160):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            if any(d.type == backend for d in prefs.devices):
                for d in prefs.devices:
                    d.use = (d.type == backend)
                scene.cycles.device = "GPU"
                print(f"Cycles using {backend} GPU")
                break
        except Exception:
            pass
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "AgX" if "AgX" in [
        i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items
    ] else "Filmic"


def set_visibility_recursive(obj_name, hide):
    obj = bpy.data.objects.get(obj_name)
    if not obj:
        return
    obj.hide_render = hide
    for child in obj.children_recursive:
        child.hide_render = hide


def reset_all_visibility():
    for obj in bpy.data.objects:
        obj.hide_render = False
    # Reset exploded offsets
    for name in ("FLOOR_02", "FLOOR_03", "ROOF", "ANNEX_ROOF"):
        o = bpy.data.objects.get(name)
        if o:
            o.location.z = 0.0


def set_lighting_mode(mode="day"):
    world = bpy.context.scene.world
    nt = world.node_tree
    bg = next((n for n in nt.nodes if n.type == "BACKGROUND"), None)
    sky = next((n for n in nt.nodes if n.type == "TEX_SKY"), None)
    sun = bpy.data.objects.get("Sun_Main")

    if mode == "night":
        if sky:
            sky.sun_elevation = math.radians(-3)
        if bg:
            bg.inputs["Strength"].default_value = 0.08
        if sun and sun.data:
            sun.data.energy = 0.05
        for obj in bpy.data.objects:
            if obj.type == "LIGHT" and obj.name != "Sun_Main":
                obj.data.energy *= 4.5
        mat_glow = bpy.data.materials.get("Mat_Lamp_Glow")
        if mat_glow and mat_glow.use_nodes:
            bsdf = next((n for n in mat_glow.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf:
                bsdf.inputs["Emission Strength"].default_value = 18.0
    else:
        if sky:
            sky.sun_elevation = math.radians(38)
        if bg:
            bg.inputs["Strength"].default_value = 0.14
        if sun and sun.data:
            sun.data.energy = 1.35


def render_shot(cam_name, out_stem, save_png=True):
    scene = bpy.context.scene
    cam = bpy.data.objects.get(cam_name)
    if not cam:
        print(f"Warning: camera {cam_name} not found")
        return
    scene.camera = cam

    if save_png:
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = os.path.join(CLEAN_DIR, f"{out_stem}.png")
        bpy.ops.render.render(write_still=True)

    # Also save JPG
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 90
    jpg_path = os.path.join(CLEAN_DIR, f"{out_stem}.jpg") if save_png else os.path.join(ROOMS_DIR, f"{out_stem}.jpg")
    scene.render.filepath = jpg_path
    if save_png:
        # Convert PNG to JPG via Blender image API to avoid double-rendering
        img = bpy.data.images.load(os.path.join(CLEAN_DIR, f"{out_stem}.png"))
        img.save_render(filepath=jpg_path)
        bpy.data.images.remove(img)
    else:
        bpy.ops.render.render(write_still=True)
    print(f"Rendered {out_stem}")


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND_IN)
    w = CFG["render"]["width"]
    h = CFG["render"]["height"]
    setup_cycles(samples=CFG["render"]["samples_preview"], width=w, height=h)

    # A01 Exterior
    reset_all_visibility()
    set_lighting_mode("day")
    render_shot("CAM_A01_Exterior", "A01-exterior")

    # A02 Aerial
    reset_all_visibility()
    render_shot("CAM_A02_Aerial", "A02-aerial")

    # A03 Cutaway (hide roofs and front/right exterior walls for 3D cutaway)
    reset_all_visibility()
    set_visibility_recursive("ROOF", True)
    set_visibility_recursive("ANNEX_ROOF", True)
    for wname in (
        "F1_Wall_Front_Entrance", "F1_Entrance_Glass_Doors", "F1_Wall_Right", "F1_Win_Right1", "F1_Win_Right2",
        "F2_Wall_Front", "F2_Wall_Right", "F2_Win_R1", "F2_Win_R2", "F2_Arc_Balcony_Door",
        "F3_Terrace_Slab", "F3_Parapet_Front_L", "F3_Parapet_Right", "F3_Arc_Parapet", "F3_Arc_Terrace_Floor",
        "Annex_Wall_Right", "Annex_Rolling_Door",
    ):
        set_visibility_recursive(wname, True)
    render_shot("CAM_A03_Cutaway", "A03-cutaway")

    # A04 Floor 01 Plan
    reset_all_visibility()
    set_visibility_recursive("FLOOR_02", True)
    set_visibility_recursive("FLOOR_03", True)
    set_visibility_recursive("ROOF", True)
    set_visibility_recursive("ANNEX_ROOF", True)
    render_shot("CAM_A04_Floor01", "A04-floor01")

    # A05 Floor 02 Plan
    reset_all_visibility()
    set_visibility_recursive("FLOOR_03", True)
    set_visibility_recursive("ROOF", True)
    set_visibility_recursive("ANNEX", True)
    render_shot("CAM_A05_Floor02", "A05-floor02")

    # A06 Floor 03 Terrace
    reset_all_visibility()
    render_shot("CAM_A06_Terrace", "A06-terrace")

    # A07 Exploded View
    reset_all_visibility()
    bpy.data.objects["FLOOR_02"].location.z = 4.2
    bpy.data.objects["FLOOR_03"].location.z = 8.4
    bpy.data.objects["ROOF"].location.z = 11.6
    bpy.data.objects["ANNEX_ROOF"].location.z = 3.5
    render_shot("CAM_A07_Exploded", "A07-exploded")

    # A08 Night Garden
    reset_all_visibility()
    set_lighting_mode("night")
    render_shot("CAM_A08_Night", "A08-night")

    # Room detail shots (1280x720) for web hotspot cards (licensed clean Blender renders)
    setup_cycles(samples=36, width=1280, height=720)
    bpy.ops.wm.open_mainfile(filepath=BLEND_IN)
    setup_cycles(samples=36, width=1280, height=720)
    set_lighting_mode("day")
    for cname, rname in [
        ("CAM_Room_Living1F", "room-living-1f"),
        ("CAM_Room_Kitchen1F", "room-kitchen-1f"),
        ("CAM_Room_Living2F", "room-living-2f"),
        ("CAM_Room_Pool", "room-pool"),
    ]:
        render_shot(cname, rname, save_png=False)

    print("All renders completed successfully.")


if __name__ == "__main__":
    main()
