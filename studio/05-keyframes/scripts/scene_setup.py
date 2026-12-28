"""Workbench settings for the layout thumbnails: 1920x1080, flat light, the colour attribute as colour."""
import bpy


def setup():
    sc = bpy.context.scene
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.render.resolution_percentage = 100
    sh = sc.display.shading
    sh.light = 'FLAT'
    sh.color_type = 'VERTEX'
    sh.show_cavity = False
    sh.show_object_outline = False
    sh.show_shadows = False
    sc.display.render_aa = '8'
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.film_transparent = False
    if sc.world is None:
        sc.world = bpy.data.worlds.new('W')
    sc.world.color = (0.05, 0.05, 0.06)
