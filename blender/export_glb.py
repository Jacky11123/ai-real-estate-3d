"""
Export optimized farmhouse.glb from farmhouse.blend for Three.js web viewer.
Preserves all collection/Empty hierarchy node names (SITE, GARDEN, FLOOR_01, etc.).
"""
import os
import bpy

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BLEND_IN = os.path.join(BASE_DIR, "farmhouse.blend")
GLB_OUT = os.path.abspath(
    os.path.join(BASE_DIR, "..", "docs", "properties", "farmhouse-001", "models", "farmhouse.glb")
)
os.makedirs(os.path.dirname(GLB_OUT), exist_ok=True)


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND_IN)

    # Remove cameras and Blender lights from GLB export (Three.js lighting.js manages scene lights)
    for obj in list(bpy.data.objects):
        if obj.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(obj, do_unlink=True)

    # Resize packed textures to 512px max for mobile-friendly GLB (< 10 MB)
    for img in bpy.data.images:
        if img.size[0] > 512 or img.size[1] > 512:
            img.scale(512, 512)

    bpy.ops.export_scene.gltf(
        filepath=GLB_OUT,
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_image_format="JPEG",
        export_jpeg_quality=80,
        export_cameras=False,
        export_lights=False,
        export_extras=True,
    )

    size_mb = os.path.getsize(GLB_OUT) / (1024 * 1024)
    print(f"Exported {GLB_OUT} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
