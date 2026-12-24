# Projector Add-on for Blender
Simple projector creation and modification for [Blender](https://www.blender.org/).

This repository is a modified version of the original [Projectors](https://github.com/Ocupe/Projectors)
add-on by Jonas Schell and contributors. It is maintained by Luiz Fernandes, who is responsible for
the modifications in this repository. The project remains licensed under
[GPL-3.0-or-later](LICENSE).

![Projector Add-on for Blender title image](/.github/gifs/title.jpg)

## What this Add-on can do for you
* Easy creation and modification of physically-based projectors.
* Real-world projector settings like [throw ratio](https://en.wikipedia.org/wiki/Throw_(projector)), [resolution](https://en.wikipedia.org/wiki/Computer_display_standard) and [lens shift](https://www.projectorcentral.com/Understanding-Lens-Offset-and-Lens-Shift.htm).
* Project test textures or your own content like images and videos.
* Preview the projections in Cycles render mode (Eevee will be supported when the needed functionality is implemented).

## Projectors Add-on in Action

#### Throw Ratio
Control the size of your projection by adjusting the throw ratio to match real-world projector specifications.
![Throw Ratio](/.github/gifs/throw_ratio.gif)

#### Lens Shift
Fine-tune the vertical and horizontal position of your projection without moving the projector itself.
![Lens Shift](/.github/gifs/lens_shift.gif)

#### Image Textures & Resolution
Load your own images or videos and set custom resolutions to match your projection content.
![Image Texture & Resolutions](/.github/gifs/image_textures_resolution.gif)

#### Random Color
Quickly assign random colors to distinguish multiple projectors in your scene.
![Random Color](/.github/gifs/random_color.gif)

## Equipment library (Blender 5.3)

Choose **Projector > New**, then select the model and lens. The offline library
contains **17 Epson models** and **128 body/lens combinations**. See the
[built-in equipment catalog](docs/EQUIPMENT_CATALOG.md) for all models, lens codes
and manufacturer references.

- Drag the optical sliders within the selected lens's throw and shift limits.
  The shift range responds to the other axis. Models without optical shift show a fixed value.
- Use **Change Model or Lens** to update an instance. Each scene stores its applied
  optical settings and body locally. The built-in meshes are included in the package.
- Use **Show Projection Cone** for the frustum and screen measurements. The light
  and cone start 2 mm forward of the catalog body's lens origin.
- Use **Edit Array** to preview layout edits in the viewport. Confirm to keep the
  layout or cancel to restore it.
- Enable **Edit Library** for personal entries and overrides. Use **Export Equipment**
  and **Import Equipment** to transfer those entries and their assets. Use
  **Assign Library Equipment** to apply a built-in profile to a legacy projector.

For repository changes, see [Add projectors to the built-in library](docs/ADDING_PROJECTORS.md).
The guide is designed to be handed to another contributor or AI.

## Installation

In Blender **5.3 or newer**, open **Edit > Preferences > Get Extensions**,
choose **Install from Disk**, and select an add-on ZIP. Get the package from a
[GitHub release](https://github.com/lubasampa/Projectors_addon_blender/releases/latest)
or build it from this checkout using the command below. The available releases
can differ from the catalog described in this checkout.

## Releases

The build script names the package from the manifest version. Release tags use
the same `major.minor.patch` version (for example, `1.0.0`). See [AGENTS.md](AGENTS.md) for the authorized push
destination and the steps for enabling the repository's local push guard.

## Credits and source

The original project is [Projectors](https://github.com/Ocupe/Projectors), by Jonas Schell and contributors.
This modified version is maintained by Luiz Fernandes. See [CREDITS.md](CREDITS.md) and [LICENSE](LICENSE)
for the complete attribution and license information. The installable ZIP includes both files.

To build the ZIP locally from the corresponding source checkout, run:

```powershell
python scripts/build_release.py
```

The archive is written to `builds/`. The source files used to build it are the files in the same Git tag
or commit; do not use GitHub's repository **Code** -> **Download ZIP** archive as the install package.

## Missing something?
I'm interested and open to suggestions. Let me know how you use the add-on and how it could improve. Open an issue or message me.

P.S. Germans like to call a projector, a beamer.
