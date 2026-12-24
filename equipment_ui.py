import base64
import json
import tempfile
from pathlib import Path

import bpy
from bpy.props import (
    BoolProperty,
    EnumProperty,
    FloatProperty,
    FloatVectorProperty,
    StringProperty,
)
from bpy.types import Operator

from . import equipment as eq
from .helper import get_projector
from .projector import RESOLUTIONS, get_projector_body


class PROJECTOR_OT_change_equipment(Operator):
    bl_idname = "projector.change_equipment"
    bl_label = "Change Model or Lens"
    bl_options = {"REGISTER", "UNDO"}
    equipment_model: EnumProperty(
        name="Model", items=eq.models, update=eq.model_changed
    )
    equipment_lens: EnumProperty(name="Lens", items=eq.lenses)

    @classmethod
    def poll(cls, context):
        return get_projector(context) is not None

    def invoke(self, context, event):
        spec = eq.profile(get_projector(context))
        if spec and eq.key(spec) in eq.records():
            self.equipment_model = spec["model"]
            self.equipment_lens = spec["lens"]
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        self.layout.prop(self, "equipment_model")
        self.layout.prop(self, "equipment_lens")
        spec = eq.records().get((self.equipment_model, self.equipment_lens))
        if spec:
            lo, hi = spec["throw"]
            self.layout.label(text=f"{spec['lumens']:,.0f} lm | Throw {lo:g} to {hi:g}")
            self.layout.label(
                text="Installation adjustments are limited to this lens range."
            )

    def execute(self, context):
        spec = eq.records().get((self.equipment_model, self.equipment_lens))
        if not spec:
            return {"CANCELLED"}
        eq.install(get_projector(context), spec)
        return {"FINISHED"}


class EditOnly:
    @classmethod
    def poll(cls, context):
        return context.window_manager.projector_edit_library


def capture_body(context, obj):
    """Store evaluated geometry with its original object-space optical origin."""
    if obj.type != "MESH":
        raise ValueError("Select a mesh whose origin is the beam exit.")
    mesh = bpy.data.meshes.new_from_object(
        obj.evaluated_get(context.evaluated_depsgraph_get()),
        preserve_all_data_layers=True,
        depsgraph=context.evaluated_depsgraph_get(),
    )
    try:
        for i, slot in enumerate(obj.material_slots):
            if slot.link == "OBJECT":
                mesh.materials[i] = slot.material
        # Include dependencies of material groups, even when nested.
        dependencies = {mesh}
        users = bpy.data.user_map()
        while True:
            found = {
                item for item, consumers in users.items() if consumers & dependencies
            }
            if found <= dependencies:
                break
            dependencies.update(found)
        for item in dependencies:
            if item.library:
                raise ValueError("Make linked body data local before saving.")
            if isinstance(item, bpy.types.Image) and not item.packed_file:
                if item.source not in {"FILE", "GENERATED", "TILED"}:
                    raise ValueError("Body images must support packing.")
                item.pack()
                if not item.packed_file:
                    raise ValueError(f"Could not pack {item.name}.")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "body.blend"
            bpy.data.libraries.write(str(path), {mesh}, compress=True)
            blob = path.read_bytes()
        name = eq.asset_name(blob)
        return name, {name: base64.b64encode(blob).decode("ascii")}
    finally:
        bpy.data.meshes.remove(mesh)


class PROJECTOR_OT_edit_equipment(EditOnly, Operator):
    bl_idname = "projector.edit_equipment"
    bl_label = "Equipment Library Entry"
    manufacturer: StringProperty(name="Manufacturer")
    model: StringProperty(name="Model")
    lens: StringProperty(name="Lens")
    integrated: BoolProperty(name="Integrated Lens")
    resolution: EnumProperty(
        name="Native Resolution", items=RESOLUTIONS, default="1920x1200"
    )
    lumens: FloatProperty(name="Nominal Lumens", default=1000, min=1)
    wide: FloatProperty(name="Minimum Throw Ratio", default=1, min=0.01)
    tele: FloatProperty(name="Maximum Throw Ratio", default=1, min=0.01)
    offset: FloatProperty(name="Vertical Offset (%)")
    varying_offset: BoolProperty(name="Offset Varies with Zoom")
    offset_tele: FloatProperty(name="Tele Vertical Offset (%)")
    contour: StringProperty(name="Shift Boundary (H,V %)", default="[[0,0]]")
    rotation: FloatVectorProperty(name="Asset Rotation (degrees)", size=3)
    source: StringProperty(name="Body Mesh")
    base_asset: StringProperty(options={"HIDDEN"})
    update_existing: BoolProperty(name="Update Existing Combination", default=False)

    def invoke(self, context, event):
        obj = get_projector(context)
        spec = eq.profile(obj) if obj else None
        if spec:
            for name in (
                "manufacturer",
                "model",
                "lens",
                "integrated",
                "resolution",
                "lumens",
                "offset",
                "rotation",
            ):
                setattr(self, name, spec[name])
            self.contour = json.dumps(spec["region"])
            self.wide, self.tele = spec["throw"]
            self.varying_offset = "offset_tele" in spec
            self.offset_tele = spec.get("offset_tele", self.offset)
            self.base_asset = spec["asset"]
        elif obj:
            body = get_projector_body(obj)
            self.source = body.name if body else ""
            self.lumens = max(1, obj.proj_settings.power)
            self.wide = self.tele = obj.proj_settings.throw_ratio
        elif context.object and context.object.type == "MESH":
            self.source = context.object.name
        return context.window_manager.invoke_props_dialog(self, width=520)

    def draw(self, context):
        for name in (
            "manufacturer",
            "model",
            "lens",
            "integrated",
            "resolution",
            "lumens",
            "wide",
            "tele",
            "offset",
            "contour",
        ):
            self.layout.prop(self, name)
        self.layout.label(
            text="Enter perimeter points in order. Use [[0,0]] for no shift."
        )
        self.layout.prop(self, "varying_offset")
        if self.varying_offset:
            self.layout.prop(self, "offset_tele")
        self.layout.prop_search(self, "source", context.scene, "objects")
        if self.base_asset and not self.source:
            self.layout.label(text="Using the selected combination's embedded body.")
        self.layout.prop(self, "rotation")
        self.layout.prop(self, "update_existing")

    def execute(self, context):
        try:
            entry = dict(
                manufacturer=self.manufacturer.strip(),
                model=self.model.strip(),
                lens=self.lens.strip(),
                integrated=self.integrated,
                resolution=self.resolution,
                lumens=self.lumens,
                throw=[self.wide, self.tele],
                offset=self.offset,
                region=json.loads(self.contour),
                rotation=list(self.rotation),
            )
            if self.varying_offset:
                entry["offset_tele"] = self.offset_tele
            previous = eq.records().get(eq.key(entry))
            if previous and not self.update_existing:
                raise ValueError(
                    "Enable Update Existing Combination or choose a new model or lens."
                )
            assets = {}
            entry["asset"] = self.base_asset
            if self.source:
                obj = context.scene.objects.get(self.source)
                if not obj:
                    raise ValueError("Body mesh is missing.")
                entry["asset"], assets = capture_body(context, obj)
            elif previous and not entry["asset"]:
                entry["asset"] = previous["asset"]
            if (
                entry["asset"]
                and entry["asset"] not in eq.BUILTIN_ASSETS
                and not assets
            ):
                if entry["asset"] not in eq.personal()["assets"]:
                    selected = get_projector(context)
                    body = get_projector_body(selected)
                    if not body:
                        raise ValueError("Select the embedded body to save this asset.")
                    entry["asset"], assets = capture_body(context, body)
            if not entry["asset"]:
                raise ValueError("Choose a body mesh with its origin at the beam exit.")
            entry["revision"] = previous["revision"] + 1 if previous else 1
            eq.merge([entry], assets)
        except (ValueError, KeyError, TypeError, OSError, RuntimeError) as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        self.report(
            {"INFO"},
            "Saved equipment. Use Change Model or Lens to apply this revision.",
        )
        return {"FINISHED"}


class PROJECTOR_OT_transfer_equipment(EditOnly, Operator):
    bl_idname = "projector.transfer_equipment"
    bl_label = "Transfer Equipment Library"
    filepath: StringProperty(subtype="FILE_PATH")
    importing: BoolProperty(options={"HIDDEN"})
    overwrite: BoolProperty(name="Update Conflicting Combinations", default=False)

    def invoke(self, context, event):
        if not self.importing:
            self.filepath = "projector-equipment.json"
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        try:
            if self.importing:
                data = eq.read_package(self.filepath)
                eq.merge(data["records"], data["assets"], replace=self.overwrite)
            else:
                data = eq.personal()
                data["records"] = list(eq.records().values())
                eq.write_package(self.filepath, data)
        except (ValueError, KeyError, TypeError, OSError) as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        return {"FINISHED"}


def managed_items(self, context):
    pairs = list(eq.records()) + [tuple(p) for p in eq.personal().get("archived", [])]
    return [
        eq.enum_item(json.dumps(pair), " / ".join(pair))
        for pair in dict.fromkeys(pairs)
    ]


class PROJECTOR_OT_manage_equipment(EditOnly, Operator):
    bl_idname = "projector.manage_equipment"
    bl_label = "Manage Library Entries"
    combination: EnumProperty(name="Combination", items=managed_items)
    action: EnumProperty(
        name="Action",
        items=[
            ("ARCHIVE", "Archive", "Hide from new installations"),
            ("RESTORE", "Unarchive", "Show in library"),
            ("FACTORY", "Restore Factory Revision", "Remove personal override"),
        ],
    )

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self, width=450)

    def execute(self, context):
        try:
            eq.manage(tuple(json.loads(self.combination)), self.action)
        except (ValueError, KeyError, OSError) as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        return {"FINISHED"}


classes = (
    PROJECTOR_OT_manage_equipment,
    PROJECTOR_OT_change_equipment,
    PROJECTOR_OT_edit_equipment,
    PROJECTOR_OT_transfer_equipment,
)


def register():
    bpy.types.WindowManager.projector_edit_library = BoolProperty(
        name="Edit Library", options={"SKIP_SAVE"}
    )
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    del bpy.types.WindowManager.projector_edit_library
