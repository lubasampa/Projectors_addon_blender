import unittest
import bpy
from bpy.app.handlers import persistent
from bpy.types import Operator


class TestAddon(unittest.TestCase):
    def test_existenc_of_operators(self):
        pass


class TestProjector(unittest.TestCase):
    def setUp(self):
        bpy.context.window_manager.projector_edit_library = True
        bpy.ops.projector.create(legacy=True)
        self.c = bpy.context.object  # Camera
        self.s = next(o for o in self.c.children if o.type == 'LIGHT')  # Spot Light
        self.nodes = self.s.data.node_tree.nodes

    def test_correct_projector_creation(self):
        # Camera
        self.assertEqual(self.c.type, 'CAMERA')
        self.assertEqual(self.c.data.lens_unit, 'FOV')
        self.assertEqual(self.c.data.lens_unit, 'FOV')
        # Light
        self.assertEqual(self.s.type, 'LIGHT')
        self.assertEqual(self.s.data.type, 'SPOT')
        self.assertEqual(self.s.hide_select, True)
        self.assertAlmostEqual(self.s.data.shadow_soft_size, 0.0)
        self.assertAlmostEqual(
            self.s.data.cycles.use_multiple_importance_sampling, False)

    def test_existences_of_custom_properties(self):
        for name in ("h_shift", "v_shift", "power", "projected_color", "projected_texture",
                     "throw_ratio", "resolution", "use_custom_texture_res"):
            self.assertTrue(hasattr(self.c.proj_settings, name))

    def test_update_throw_ratio(self):
        self.c.proj_settings.throw_ratio = 1
        self.assertEqual(self.c.proj_settings.throw_ratio, 1)
        self.assertAlmostEqual(self.c.data.angle, 0.9272952180016123, places=6)
        # Test if mapping nodes was updated correctly
        mapping_node = self.s.data.node_tree.nodes['Group'].node_tree.nodes['Mapping.001']
        if bpy.app.version < (2, 81):
            self.assertEqual(mapping_node.scale[0], 1)
            self.assertAlmostEqual(mapping_node.scale[1], 0.5625)
        else:
            self.assertEqual(mapping_node.inputs['Scale'].default_value[0], 1)
            self.assertAlmostEqual(
                mapping_node.inputs['Scale'].default_value[1], 0.5625)
        # Test 2
        self.c.proj_settings.throw_ratio = 0.8
        self.assertAlmostEqual(self.c.proj_settings.throw_ratio, 0.8)
        self.assertAlmostEqual(self.c.data.angle, 1.1171986306871249, places=6)
        if bpy.app.version < (2, 81):
            self.assertEqual(mapping_node.scale[0], 1.250)
            self.assertAlmostEqual(mapping_node.scale[1], 0.703125)
        else:
            self.assertEqual(
                mapping_node.inputs['Scale'].default_value[0], 1.250)
            self.assertAlmostEqual(
                mapping_node.inputs['Scale'].default_value[1], 0.703125)

    def test_update_lens_shift(self):
        self.c.proj_settings.throw_ratio = 1
        shift = 10  # 10%
        # x shift
        self.c.proj_settings.h_shift = shift
        self.assertAlmostEqual(self.c.data.shift_x, 0.1)
        # y shift
        self.c.proj_settings.v_shift = shift
        self.assertAlmostEqual(self.c.data.shift_y, 0.05625)
        # Check correct update of mapping node
        mapping_node = self.s.data.node_tree.nodes['Group'].node_tree.nodes['Mapping.001']
        if bpy.app.version < (2, 81):
            self.assertAlmostEqual(mapping_node.translation[0], 0.1)
            self.assertAlmostEqual(mapping_node.translation[1], 0.05625)
        else:
            self.assertAlmostEqual(
                mapping_node.inputs['Location'].default_value[0], 0.1)
            self.assertAlmostEqual(
                mapping_node.inputs['Location'].default_value[1], 0.05625)

    def test_pixel_gird_on_off(self):
        # Turn Pixel Grid on
        self.c.proj_settings.show_pixel_grid = True
        links_as_node_names = []
        for link in self.s.data.node_tree.links:
            links_as_node_names.append(
                (link.from_node.name, link.to_node.name))
        else:
            self.assertIn(('pixel_grid', 'Light Output'), links_as_node_names)
            self.assertNotIn(('Emission', 'Light Output'), links_as_node_names)
        # Turn Pixel Grid off
        self.c.proj_settings.show_pixel_grid = False
        links_as_node_names = []
        for link in self.s.data.node_tree.links:
            links_as_node_names.append(
                (link.from_node.name, link.to_node.name))
        else:
            self.assertNotIn(('pixel_grid', 'Light Output'),
                             links_as_node_names)
            self.assertIn(('Emission', 'Light Output'), links_as_node_names)

    def test_pixel_grid_resolution(self):
        nodes = self.s.data.node_tree.nodes['pixel_grid'].node_tree.nodes
        # Check Pixel Grid default resolution
        width, height = self.c.proj_settings.resolution.split('x')
        self.assertEqual(
            nodes['_width'].outputs[0].default_value, float(width))
        self.assertEqual(
            nodes['_height'].outputs[0].default_value, float(height))
        # Check Pixel Grid resolution update
        x, y = 1024, 768
        self.c.proj_settings.resolution = f'{x}x{y}'
        self.assertEqual(
            nodes['_width'].outputs[0].default_value, float(x))
        self.assertEqual(
            nodes['_height'].outputs[0].default_value, float(y))
        



    def test_update_power(self):
        new_power = 30
        self.c.proj_settings.power = new_power
        self.assertEqual(self.s.data.energy, new_power)

    def tearDown(self):
        bpy.ops.object.select_all(action='DESELECT')
        self.c.select_set(True)
        bpy.ops.projector.delete()
        bpy.context.window_manager.projector_edit_library = False


class TestEquipment(unittest.TestCase):
    def setUp(self):
        from importlib import import_module
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        package = bpy.types.PROJECTOR_OT_create.__module__.rsplit(".", 1)[0]
        self.eq = import_module(package + ".equipment")
        self.projector = import_module(package + ".projector")
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        original_mode = bpy.context.window_manager.projector_edit_library
        self.addCleanup(setattr, bpy.context.window_manager, "projector_edit_library", original_mode)
        bpy.context.window_manager.projector_edit_library = False
        self.addCleanup(self.eq._records.clear)
        patcher = patch.object(self.eq, "settings_dir", return_value=self.folder)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.eq.reload()

    def create(self, model="EB-PU2220B", lens="ELPLM15"):
        self.assertEqual(bpy.ops.projector.create(equipment_model=model, equipment_lens=lens), {"FINISHED"})
        return bpy.context.object

    def test_all_factory_combinations(self):
        specs = self.eq.records()
        self.assertEqual(set(model for model,lens in specs), {
            "EB-PU2220B", "EB-PU2216B", "EB-PU2213B", "EB-PU2010B", "EB-PU1008B", "EB-PU1007W",
            "EB-L695SE", "EB-L690SU", "EB-L690U", "EB-L790U", "EB-L795SE", "EB-L895E", "EB-815E",
            "EB-L210SF", "EB-L210W", "EB-L260F", "EB-L270F", "EB-760Wi", "EB-770Fi",
            "EB-760Wi (No Mount)", "EB-770Fi (No Mount)"})
        self.assertEqual(len(specs), 132)
        material_counts = {"x02.blend": 8, "front.blend": 11, "pu10-front.blend": 7,
                           "pu10-x01.blend": 14, "pu20-x02.blend": 15, "eb-l695se.blend": 8,
                           "eb-l690su.blend": 15, "eb-l690u.blend": 15, "eb-l790u.blend": 15,
                           "eb-l795se.blend": 12, "eb-l895e.blend": 12, "eb-815e.blend": 8,
                           "eb-l210sf.blend": 0, "eb-l200.blend": 0, "eb-bl700-body.blend": 67,
                           "eb-bl700-unmounted.blend": 67}
        for (model,lens),spec in specs.items():
            with self.subTest(model=model,lens=lens):
                obj = self.create(model,lens)
                body = self.projector.get_projector_body(obj)
                self.assertEqual(tuple(body.location),(0,0,0))
                spot = self.projector.get_projector_spot(obj)
                if "wall_table_mm" in spec:
                    self.assertAlmostEqual(spot.location.x, 0)
                    self.assertAlmostEqual(spot.location.z, 0)
                else:
                    self.assertAlmostEqual(spot.location.z, 0 if model == "EB-815E" else -.002)
                self.assertEqual(body.data.get("projector_asset"),spec["asset"])
                self.assertEqual(len(body.material_slots), material_counts[spec["asset"]])
                if material_counts[spec["asset"]]:
                    self.assertGreater(len({p.material_index for p in body.data.polygons}),1)
                settings = obj.proj_settings
                settings.power = 1
                self.assertEqual(settings.power,spec["lumens"])
                settings.throw_ratio = 20
                self.assertAlmostEqual(settings.throw_ratio,spec["throw"][1],places=5)
                settings.throw_ratio = 0.01
                self.assertAlmostEqual(settings.throw_ratio,spec["throw"][0],places=5)
                self.assertEqual(settings.resolution, spec["resolution"])
                bpy.ops.projector.delete()

    def test_l200_shared_body_and_fixed_lens_offset(self):
        shared_mesh = None
        for model, lumens, resolution, offset in (
            ("EB-L210W", 4500, "1280x800", 0.4845),
            ("EB-L260F", 4600, "1920x1080", 0.497),
            ("EB-L270F", 5200, "1920x1080", 0.497),
        ):
            obj = self.create(model, "Integrated")
            settings = obj.proj_settings
            self.assertEqual(settings.power, lumens)
            self.assertEqual(settings.resolution, resolution)
            settings.h_shift = 10
            settings.v_shift = 10
            self.assertEqual((settings.h_shift, settings.v_shift), (0, 0))
            width, height = map(int, resolution.split("x"))
            self.assertAlmostEqual(obj.data.shift_y, offset * height / width)
            body = self.projector.get_projector_body(obj)
            bpy.context.view_layer.update()
            self.assertAlmostEqual(body.dimensions.x, 0.325)
            if shared_mesh is None:
                shared_mesh = body.data
            self.assertEqual(body.data, shared_mesh)
            settings.projection_cone_enabled = True
            self.assertAlmostEqual(self.projector.get_projector_cone(obj).location.z, -0.002)
            bpy.ops.projector.delete()

    def test_brightlink_wall_distance(self):
        from mathutils import Vector

        for model, row in (
            ("EB-760Wi", (294, 2.154, 1.346, .290, 229)),
            ("EB-770Fi", (271, 2.214, 1.245, .307, 208)),
        ):
            distance, width, height, drop, nearest = row
            with self.subTest(model=model):
                obj = self.create(model, "Integrated")
                settings = obj.proj_settings
                settings.projection_cone_enabled = True
                mount = self.projector.get_wall_mount(obj)
                body = self.projector.get_projector_body(obj)
                bpy.context.view_layer.update()
                initial_mount = mount.matrix_world.copy()
                initial_body = body.matrix_world.translation.copy()
                axis = obj.matrix_world.to_3x3() @ Vector((0, 0, 1))
                initial_distance = settings.wall_distance_mm
                settings.wall_distance_mm = distance
                bpy.context.view_layer.update()
                self.assertLess((mount.matrix_world.translation - initial_mount.translation).length, 1e-6)
                travel = body.matrix_world.translation - initial_body
                self.assertLess((travel - axis * (distance - initial_distance) / 1000).length, 1e-6)
                cone = self.projector.get_projector_cone(obj)
                self.assertEqual(cone.display_type, 'TEXTURED')
                self.assertAlmostEqual(obj.data.display_size, 1)
                vertices = [v.co for v in cone.data.vertices[1:]]
                self.assertAlmostEqual(max(v.x for v in vertices) - min(v.x for v in vertices), width, places=5)
                self.assertAlmostEqual(max(v.y for v in vertices) - min(v.y for v in vertices), height, places=5)
                self.assertAlmostEqual(max(v.y for v in vertices) + cone.location.y, .043 - drop - .002, places=5)
                self.assertAlmostEqual((max(v.x for v in vertices) + min(v.x for v in vertices)) / 2
                                       + cone.location.x, .05, places=5)
                self.assertLess((cone.matrix_world.translation - obj.matrix_world.translation).length, 1e-6)
                origin_in_body = body.matrix_world.inverted() @ obj.matrix_world.translation
                self.assertAlmostEqual(origin_in_body.x, -.05, places=5)
                self.assertAlmostEqual(vertices[0].z + cone.location.z, -(distance + 302.5) / 1000, places=5)
                spot = self.projector.get_projector_spot(obj)
                mapping = spot.data.node_tree.nodes["Group"].node_tree.nodes["Mapping.001"]
                self.assertAlmostEqual(mapping.inputs["Scale"].default_value[0] * -vertices[0].z, width, places=5)
                snapshot = self.projector._model_data_from_projector(obj)
                settings.wall_distance_mm = 0
                self.assertEqual(settings.wall_distance_mm, nearest)
                settings.wall_distance_mm = 700
                self.assertEqual(settings.wall_distance_mm, 523)
                self.projector._apply_model_to_projector(obj, snapshot)
                self.projector._restore_body_from_model_data(obj, snapshot)
                self.assertEqual(settings.wall_distance_mm, distance)
                self.assertIsNotNone(self.projector.get_wall_mount(obj))
                self.eq.install(obj, self.eq.records()["EB-815E", "Integrated"])
                self.assertIsNone(self.projector.get_wall_mount(obj))
                bpy.ops.projector.delete()

    def test_unmounted_brightlink_bodies(self):
        for model in ("EB-760Wi", "EB-770Fi"):
            obj = self.create(model, "Integrated")
            self.assertIsNotNone(self.projector.get_wall_mount(obj))
            variant = self.eq.records()[model + " (No Mount)", "Integrated"]
            self.eq.install(obj, variant)
            bpy.context.view_layer.update()
            self.assertIsNone(self.projector.get_wall_mount(obj))
            body = self.projector.get_projector_body(obj)
            self.assertAlmostEqual(body.dimensions.x, .357, places=3)
            self.assertAlmostEqual(body.dimensions.z, .395, places=3)
            self.assertLess(body.dimensions.y, .17)
            obj.proj_settings.projection_cone_enabled = True
            obj.proj_settings.wall_distance_mm = 300
            bpy.context.view_layer.update()
            spot = self.projector.get_projector_spot(obj)
            cone = self.projector.get_projector_cone(obj)
            self.assertLess((spot.matrix_world.translation - cone.matrix_world.translation).length, 1e-6)
            self.assertAlmostEqual((body.matrix_world.inverted() @ spot.matrix_world.translation).x, -.05)
            self.eq.install(obj, self.eq.records()[model, "Integrated"])
            self.assertIsNotNone(self.projector.get_wall_mount(obj))
            bpy.ops.projector.delete()

    def test_815e_ultra_short_throw(self):
        from mathutils import Vector

        obj = self.create("EB-815E", "Integrated")
        settings = obj.proj_settings
        self.assertEqual(settings.power, 5000)
        self.assertEqual(settings.resolution, "1920x1080")
        self.assertAlmostEqual(settings.throw_ratio, 0.16)
        settings.h_shift = 10
        settings.v_shift = 10
        self.assertEqual((settings.h_shift, settings.v_shift), (0, 0))
        self.assertAlmostEqual(obj.data.shift_y, 0.646 * 1080 / 1920)
        settings.projection_cone_enabled = True
        cone = self.projector.get_projector_cone(obj)
        self.assertEqual(cone.display_type, 'TEXTURED')
        self.assertAlmostEqual(obj.data.display_size, 1)
        self.assertAlmostEqual(cone.location.z, 0)
        bpy.context.view_layer.update()
        self.assertGreater((obj.matrix_world.to_3x3() @ Vector((0, 0, -1))).z, .999)
        self.assertEqual(cone.matrix_world, obj.matrix_world)
        spot = self.projector.get_projector_spot(obj)
        self.assertEqual(spot.location, cone.location)
        self.assertGreater(min(v.co.y for v in cone.data.vertices[1:]), 0)
        bpy.ops.projector.delete()

    def test_l210sf_digital_zoom_and_upward_offset(self):
        obj = self.create("EB-L210SF", "Integrated")
        settings = obj.proj_settings
        body = self.projector.get_projector_body(obj)
        self.assertAlmostEqual(body.rotation_euler.z, 3.141592653589793, places=6)
        self.assertEqual(settings.power, 4000)
        self.assertAlmostEqual(settings.throw_ratio, 0.45)
        self.assertAlmostEqual(obj.data.shift_y, 0.6042 * 1080 / 1920)
        settings.h_shift = 10
        settings.v_shift = 10
        self.assertEqual((settings.h_shift, settings.v_shift), (0, 0))
        settings.throw_ratio = 0.61
        self.assertAlmostEqual(obj.data.shift_y, 0.8157 * 1080 / 1920)
        settings.projection_cone_enabled = True
        cone = self.projector.get_projector_cone(obj)
        self.assertAlmostEqual(cone.location.z, -0.002)
        self.assertGreater(min(v.co.y for v in cone.data.vertices[1:]), 0)
        spot = self.projector.get_projector_spot(obj)
        bpy.context.view_layer.update()
        camera_pose = obj.matrix_world.copy()
        light_pose = spot.matrix_world.copy()
        cone_pose = cone.matrix_world.copy()
        settings.body_rotation = (0, 0, 0)
        bpy.context.view_layer.update()
        self.assertAlmostEqual(body.rotation_euler.z, 0)
        self.assertEqual(obj.matrix_world, camera_pose)
        self.assertEqual(spot.matrix_world, light_pose)
        self.assertEqual(cone.matrix_world, cone_pose)
        bpy.ops.projector.delete()

    def test_pu2010_series_optics(self):
        records = self.eq.records()
        for model, lumens, ratio, horizontal, vertical in (
            ("EB-PU2010B", 9900, [2.42, 3.71], 18, 60),
            ("EB-PU1008B", 8300, [3.32, 5.06], 30, 67),
            ("EB-PU1007W", 6800, [3.32, 5.06], 30, 67),
        ):
            entry = records[model, "ELPLM10"]
            self.assertEqual((entry["lumens"], entry["throw"]), (lumens, ratio))
            self.assertEqual(self.eq.axis_range(entry["region"], 1, 0), (-vertical, vertical))
            self.assertEqual(self.eq.axis_range(entry["region"], 1, horizontal), (-19, 19))
            self.assertEqual(records[model, "ELPLR04"]["region"], [[0, 0]])
            folded = "ELPLX02" if model == "EB-PU2010B" else "ELPLX01"
            self.assertEqual(records[model, folded]["throw"], [.35, .35])
            self.assertNotIn((model, "ELPLX01" if folded == "ELPLX02" else "ELPLX02"), records)

    def test_physical_slider_ranges(self):
        obj = self.create("EB-L695SE", "Integrated")
        def bounds(key):
            meta = obj.id_properties_ui("slider_" + key).as_dict()
            return (meta["soft_min"], meta["soft_max"])
        self.assertEqual(bounds("throw_ratio"), (0.5, 0.7))
        self.assertEqual(bounds("v_shift"), (-50, 50))
        obj["slider_h_shift"] = 20.0
        obj.update_tag()
        bpy.context.view_layer.update()
        self.assertEqual(obj.proj_settings.h_shift, 20)
        self.assertEqual(bounds("v_shift"), (-12, 12))
        obj.proj_settings.h_shift = 0
        obj.proj_settings.v_shift = 50
        self.assertEqual(bounds("h_shift"), (0, 0))
        self.assertEqual(obj["slider_v_shift"], 50)
        bpy.ops.projector.delete()

    def test_cancel_array_preview(self):
        from types import SimpleNamespace
        from functools import partial
        p = self.projector
        context = bpy.context
        source = self.create("EB-L690U", "Integrated")
        bpy.ops.projector.create_array(count=3, keep_settings_linked=True)
        original = p._array_settings_from_source(source)
        children = p._linked_array_children(context.scene, source)
        preview = SimpleNamespace()
        editor = p.PROJECTOR_OT_edit_projector_array
        preview._unhide_preview = partial(editor._unhide_preview, preview)
        for prop in editor.__annotations__:
            setattr(preview, prop, None)
        preview.offset = preview.row_offset = (0, 0, 0)
        p._apply_array_settings_to_operator(preview, original)
        editor._begin_preview(preview, context, source, original)
        preview.count = 2
        preview.offset = (4, 0, 0)
        self.assertTrue(editor.check(preview, context))
        self.assertTrue(any(child.hide_get() for child in children))
        self.assertTrue(any(child.location.x == 4 for child in children))
        preview.array_mode = 'GRID'
        preview.rows, preview.columns = 2, 3
        self.assertTrue(editor.check(preview, context))
        self.assertEqual(len(p._linked_array_children(context.scene, source)), 5)
        editor.cancel(preview, context)
        self.assertEqual(p._array_settings_from_source(source), original)
        self.assertEqual(set(children), set(p._linked_array_children(context.scene, source)))
        self.assertFalse(any(child.hide_get() for child in children))
        for child in children:
            p._remove_projector_hierarchy(child)
        p._remove_projector_hierarchy(source)

    def test_two_mm_beam_clearance(self):
        from mathutils import Vector
        scene = bpy.context.scene
        scale = scene.unit_settings.scale_length
        try:
            scene.unit_settings.scale_length = 0.1
            for model, lens in (("EB-PU2220B", "ELPLM15"), ("EB-PU2010B", "ELPLX02"),
                                ("EB-PU1008B", "ELPLM08"), ("EB-PU1007W", "ELPLX01")):
                obj = self.create(model, lens)
                obj.rotation_euler.x = 0.8
                obj.scale.z = 2
                obj.proj_settings.projection_cone_enabled = True
                bpy.context.view_layer.update()
                bpy.context.view_layer.update()
                body = self.projector.get_projector_body(obj)
                spot = self.projector.get_projector_spot(obj)
                cone = self.projector.get_projector_cone(obj)
                forward = (obj.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
                expected = body.matrix_world.translation + forward * 0.02
                self.assertLess((spot.matrix_world.translation - expected).length, 1e-6)
                self.assertLess((cone.matrix_world @ cone.data.vertices[0].co - expected).length, 1e-6)
                bpy.ops.projector.delete()
        finally:
            scene.unit_settings.scale_length = scale

    def test_joint_shift_and_lens_switch(self):
        obj = self.create()
        s = obj.proj_settings
        s.h_shift = 18
        s.v_shift = 60
        self.assertAlmostEqual(s.v_shift,32)
        s.h_shift = 0
        s.v_shift = -46
        s.h_shift = -18
        self.assertAlmostEqual(s.h_shift,-9)
        obj.location = (2,4,6)
        bpy.ops.projector.change_equipment(equipment_model="EB-PU2216B",equipment_lens="ELPLX02")
        self.assertEqual(tuple(obj.location),(2,4,6))
        self.assertEqual(s.power,13500)
        s.v_shift = -100
        self.assertEqual(s.v_shift,-5)
        s.h_shift = 15
        s.v_shift = 20
        self.assertAlmostEqual(s.v_shift,0)
        self.assertAlmostEqual(obj.data.shift_y,0.5*1200/1920)
        s.h_shift = 0
        s.v_shift = 20
        s.h_shift = 15
        self.assertAlmostEqual(s.h_shift,0)
        self.assertAlmostEqual(obj.data.shift_y,0.7*1200/1920)
        bpy.ops.projector.delete()

    def test_linked_array_preserves_materials_and_optical_revision(self):
        obj = self.create(lens="ELPLX02")
        obj.name = "Installation A"
        obj.proj_settings.projection_cone_enabled = True
        obj.proj_settings.v_shift = 10
        bpy.ops.projector.create_array(count=3, keep_settings_linked=True)
        children = self.projector._linked_array_children(bpy.context.scene, obj)
        self.assertEqual(len(children), 2)
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.projector.change_equipment(equipment_model="EB-PU2213B",equipment_lens="ELPLM08")
        self.projector._sync_linked_projector_arrays(bpy.context.scene)
        for child in children:
            self.assertEqual(self.eq.profile(child),self.eq.profile(obj))
            self.assertEqual(child.proj_settings.power,10000)
            self.assertEqual(self.projector.get_projector_body(child).data,self.projector.get_projector_body(obj).data)
        for child in children:
            self.projector._remove_projector_hierarchy(child)
        bpy.ops.projector.delete()

    def test_edit_mode_and_portable_custom_equipment(self):
        self.assertFalse(bpy.ops.projector.edit_equipment.poll())
        bpy.context.window_manager.projector_edit_library = True
        obj = self.create()
        body = self.projector.get_projector_body(obj)
        spec = dict(manufacturer="Test",model="Integrated",lens="Built-in",integrated=True,
                    source=body.name,wide=1.2,tele=1.5,lumens=3210,offset=12,contour="[[0,0]]")
        self.assertEqual(bpy.ops.projector.edit_equipment(**spec), {"FINISHED"})
        path = str(self.folder/"export.json")
        self.assertEqual(bpy.ops.projector.transfer_equipment(filepath=path), {"FINISHED"})
        (self.folder/"equipment-v2.json").unlink()
        self.eq.reload()
        self.assertEqual(bpy.ops.projector.transfer_equipment(filepath=path,importing=True), {"FINISHED"})
        obj = self.create("Integrated","Built-in")
        obj.proj_settings.h_shift = 50
        self.assertEqual(obj.proj_settings.h_shift,0)
        self.assertEqual(obj.proj_settings.power,3210)
        self.assertEqual(len(self.projector.get_projector_body(obj).material_slots),11)
        bpy.ops.projector.delete()


def run_tests():
    testLoader = unittest.TestLoader()
    testLoader.testMethodPrefix = "test"
    all_tests = testLoader.discover(".", pattern="test*")
    result = unittest.TextTestRunner(verbosity=1).run(all_tests)
    if not result.wasSuccessful():
        raise RuntimeError("Projector tests failed.")


if __name__ == "__main__":
    run_tests()
