from . import ui
from . import projector
from . import operators
from . import equipment_ui


def register():
    projector.register()
    operators.register()
    equipment_ui.register()
    ui.register()


def unregister():
    ui.unregister()
    equipment_ui.unregister()
    operators.unregister()
    projector.unregister()
