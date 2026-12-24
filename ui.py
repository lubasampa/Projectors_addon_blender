# This modified version preserves the original Projectors project and credits
# and adds maintenance information for Luiz Fernandes.
from . import equipment
from .helper import get_projectors
from .projector import RESOLUTIONS, Textures, get_projector_spot

import bpy
from bpy.types import Panel, PropertyGroup, UIList, Operator


class PROJECTOR_PT_projector_settings(Panel):
    bl_idname = 'OBJECT_PT_projector_n_panel'
    bl_label = 'Projector'
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Projector"

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        layout.use_property_decorate = False

        row = layout.row(align=True)
        row.operator('projector.create',
                     icon='ADD', text="New")
        row.operator('projector.delete',
                     text='Remove', icon='REMOVE')

        if context.scene.render.engine == 'BLENDER_EEVEE':
            box = layout.box()
            box.label(text='Image Projection only works in Cycles.', icon='ERROR')
            box.operator('projector.switch_to_cycles')

        selected_projectors = get_projectors(context, only_selected=True)
        if len(selected_projectors) == 1:
            projector = selected_projectors[0]
            proj_settings = projector.proj_settings

            layout.separator()

            layout.label(text='Projector Settings:')
            box = layout.box()
            spec = equipment.profile(projector)
            if spec:
                box.label(text=f"{spec['manufacturer']} {spec['model']} / {spec['lens']}")
                box.operator("projector.change_equipment")
                box.label(text=f"{spec['lumens']:,.0f} lm   |   {spec['resolution']}")
                controls = [("throw_ratio", "Throw Ratio", spec["throw"]),
                            ("h_shift", "Horizontal Shift (%)", equipment.axis_range(spec["region"], 0, proj_settings.v_shift)),
                            ("v_shift", "Vertical Shift (%)", equipment.axis_range(spec["region"], 1, proj_settings.h_shift))]
                if "wall_table_mm" in spec:
                    nearest, farthest = equipment.wall_distance_range(spec)
                    box.prop(proj_settings, "wall_distance_mm", text=f"Wall Distance ({nearest}–{farthest} mm)")
                    width, height, _ = equipment.wall_projection(spec, proj_settings.wall_distance_mm)
                    box.label(text=f"Image: {width * 1000:.0f} × {height * 1000:.0f} mm")
                    controls = ()
                for prop, label, (low, high) in controls:
                    row = box.row()
                    row.enabled = high - low > 0.00001
                    key = "slider_" + prop
                    if key in projector and row.enabled:
                        row.prop(projector, f'["{key}"]', text=f"{label} ({low:g} to {high:g})", slider=True)
                    else:
                        row.label(text=f"{label}: {getattr(proj_settings, prop):g}")
            else:
                box.label(text="Legacy projector")
                box.operator("projector.change_equipment", text="Assign Library Equipment")
                for prop in ("throw_ratio", "power", "resolution", "h_shift", "v_shift"):
                    box.prop(proj_settings, prop)
            layout.prop(proj_settings,
                        'projected_texture', text='Project')
            # Pixel Grid
            box.prop(proj_settings, 'show_pixel_grid')

            layout.separator()
            layout.label(text='Projector Body:')
            body_box = layout.box()
            if not spec:
                body_box.prop(proj_settings, 'body_type', text='Body')
                if proj_settings.body_type == 'DEFAULT_BOX':
                    row = body_box.row(align=True)
                    row.prop(proj_settings, 'body_dimensions', text='Size')
                body_box.prop(proj_settings, 'body_offset')
                body_box.prop(proj_settings, 'body_rotation')
            cone_row = body_box.row()
            cone_row.use_property_split = False
            cone_row.prop(proj_settings, 'projection_cone_enabled')
            if proj_settings.projection_cone_enabled:
                if not spec or "wall_table_mm" not in spec:
                    body_box.prop(proj_settings, 'projection_cone_length')
                body_box.prop(proj_settings, 'projection_info_enabled')
            row_cone = body_box.row(align=True)
            row_cone.operator('projector.export_projection_cone', text='Copy This Cone')
            row_cone.operator('projector.export_all_projection_cones', text='Copy All Cones')

            # Custom Texture
            if proj_settings.projected_texture == Textures.CUSTOM_TEXTURE.value:
                box = layout.box()
                if not spec:
                    box.prop(proj_settings, 'use_custom_texture_res')
                projector = get_projectors(context, only_selected=True)[0]
                spot = get_projector_spot(projector)
                if spot:
                    node = spot.data.node_tree.nodes['Image Texture']
                    box.template_image(node, 'image', node.image_user, compact=False)

            layout.separator()
            layout.label(text='Projector Array:')
            array_box = layout.box()
            row_array = array_box.row(align=True)
            row_array.operator('projector.create_array', text='Create Array')
            row_array.operator('projector.edit_array', text='Edit Array')
            array_box.operator('projector.make_array_independent', text='Make Independent')

        if len(selected_projectors) > 1 and bpy.ops.projector.edit_array.poll():
            layout.operator("projector.edit_array", text="Edit Array")
        layout.separator()
        layout.prop(context.window_manager, "projector_edit_library")
        if context.window_manager.projector_edit_library:
            box = layout.box()
            box.operator("projector.edit_equipment", text="Add or Edit Combination")
            box.operator("projector.manage_equipment")
            row = box.row(align=True)
            row.operator("projector.transfer_equipment",text="Export Equipment").importing = False
            row.operator("projector.transfer_equipment",text="Import Equipment").importing = True
            box.operator("projector.import_saved_models", text="Import Legacy Presets")


class PROJECTOR_PT_projected_color(Panel):
    bl_label = "Projected Color"
    bl_parent_id = "OBJECT_PT_projector_n_panel"
    bl_option = {'DEFAULT_CLOSED'}
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'

    @classmethod
    def poll(self, context):
        """ Only show if projected texture is set to  'checker'."""
        projector = context.object
        return bool(get_projectors(context, only_selected=True)) and projector.proj_settings.projected_texture == Textures.CHECKER.value

    def draw(self, context):
        projector = context.object
        layout = self.layout
        layout.use_property_decorate = False
        col = layout.column()
        col.use_property_split = True
        col.prop(projector.proj_settings, 'projected_color', text='Color')
        col.operator('projector.change_color',
                     icon='MODIFIER_ON', text='Random Color')


class PROJECTOR_PT_about(Panel):
    bl_label = "About Projector"
    bl_parent_id = "OBJECT_PT_projector_n_panel"
    bl_option = {'DEFAULT_CLOSED'}
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'

    def draw(self, context):
        layout = self.layout
        layout.label(text='Modified version maintained by:')
        layout.label(text='Luiz Fernandes')
        layout.separator()
        layout.label(text='Original project: Projectors')
        layout.label(text='by Jonas Schell and contributors')
        layout.label(text='License: GPL-3.0-or-later')
        layout.operator('wm.url_open', text='Modified version repository', icon='URL').url = (
            'https://github.com/lubasampa/Projectors_addon_blender'
        )


def append_to_add_menu(self, context):
    self.layout.operator('projector.create',
                         text='Projector', icon='CAMERA_DATA')


def register():
    bpy.utils.register_class(PROJECTOR_PT_projector_settings)
    bpy.utils.register_class(PROJECTOR_PT_projected_color)
    bpy.utils.register_class(PROJECTOR_PT_about)
    # Register create  in the blender add menu.
    bpy.types.VIEW3D_MT_light_add.append(append_to_add_menu)


def unregister():
    # Register create in the blender add menu.
    bpy.types.VIEW3D_MT_light_add.remove(append_to_add_menu)
    bpy.utils.unregister_class(PROJECTOR_PT_about)
    bpy.utils.unregister_class(PROJECTOR_PT_projected_color)
    bpy.utils.unregister_class(PROJECTOR_PT_projector_settings)
