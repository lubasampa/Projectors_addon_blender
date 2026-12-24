# Changelog

All notable changes to this modified version are documented here.

## [Unreleased]

### Automatic commit summary - 2026-12-24 - 0528d54

The following changes were merged or pushed to `main`:

- Hide legacy preset UI and prepare 1.0.0 release ([0528d54](https://github.com/lubasampa/Projectors_addon_blender/commit/0528d54dc4191b55d004ae19088be942a617762a))
- Fix EB-L210SF body orientation and expose body control ([8a03902](https://github.com/lubasampa/Projectors_addon_blender/commit/8a0390298454c41ce56327624c6271ecbe754f2e))
## 1.0.0

- Correct the EB-L210SF body orientation without moving the optical origin, and keep body rotation controls in Add or Edit Combination.
- Hide the legacy preset controls from the projector creation and library panels.
- Correct extension metadata for Blender package validation.

### Automatic commit summary - 2026-12-24 - ecb30f9

The following changes were merged or pushed to `main`:

- Document release v2026.12.28 ([ecb30f9](https://github.com/lubasampa/Projectors_addon_blender/commit/ecb30f93edb7af3f0650ff7037ccab0e5f101dce))
- Add Epson projector variants and aligned projection cones ([fbc44f6](https://github.com/lubasampa/Projectors_addon_blender/commit/fbc44f6b3339aab1891ad8dea1ea5af98906e020))
- Guard main pushes to the maintainer repository ([10ca504](https://github.com/lubasampa/Projectors_addon_blender/commit/10ca50484223bcda111472eb754378baa7e9346f))
- Document equipment catalog and onboarding ([30b59ab](https://github.com/lubasampa/Projectors_addon_blender/commit/30b59abcf73ab62d0f68eb7ed39a58969a2e5aed))
- Add offline projector equipment catalog ([abb08e9](https://github.com/lubasampa/Projectors_addon_blender/commit/abb08e981f9c7d9144ca195be348e83bc9143165))
- Prepare release v2026.12.20 ([3156ca2](https://github.com/lubasampa/Projectors_addon_blender/commit/3156ca2a5cebfed87a7742dd6dbdb67a430a3803))
## v2026.12.28

- Add unmounted variants of the BrightLink EB-760Wi and EB-770Fi alongside the wall-mounted models.

- Align the optical camera, projection light and cone mesh at the same lens exit for the BrightLink projectors and EB-815E.

- Align the BrightLink beams with the offset lens exit and direct the EB-815E beam toward the rear.
- Update saved BrightLink and EB-815E beams when opening existing Blender scenes.
- Use the standard filled projection cone for the EB-760Wi, EB-770Fi and EB-815E.

- Add the Epson BrightLink EB-760Wi and EB-770Fi with the ELPMB62 wall mount, an adjustable rail, and screen dimensions from Epson's placement tables.

- Add Epson EB-L210W, EB-L260F and EB-L270F with their native optical settings and a shared embedded body.

- Add the Epson PowerLite EB-L210SF with its embedded body and zoom-dependent upward projection offset.

- Add the Epson PowerLite EB-815E with its embedded body, 16:9 optics and upward ultra-short-throw projection.

## v2026.12.23

- Add six Epson integrated-lens models with embedded bodies and a 2 mm beam clearance.
- Use physical, lens-specific slider ranges for throw ratio and both shift axes.
- Preview linked array edits in the viewport. Cancel restores the previous layout.

## v2026.12.22

- Add the EB-PU2010B, EB-PU1008B and EB-PU1007W with 23 compatible lens codes each and three embedded body meshes.
- Start the library projector lights and preview cones 2 mm forward of the modeled lens origin.

## v2026.12.21

- Bundle three Epson EB-PU22 series bodies with sixteen compatible lenses each, nominal output, coupled shift limits and embedded material assets.
- Add equipment selection, local library editing and portable equipment import/export. Preserve legacy scene settings until equipment is explicitly assigned.

## v2026.12.20 - 2026-12-20

This is the first documentation and distribution update prepared for the modified version maintained
by Luiz Fernandes, based on the repository state of `v2026.5.2`.

### Features added or changed compared with the original project

- Projector bodies: default body, no body, and active-object duplication.
- Emitter offset and rotation.
- Saved projector models with persistence across sessions.
- Saved-model library: save, apply, refresh, import, and export.
- Projector presets and duplication with visual-state preservation.
- Projection cones: preview, configurable length, physical scale, and cone copying.
- Exported edge outlines for projection cones.
- Projected-screen information, including scene scale and units.
- Linear, grid, and radial projector arrays.
- Editable controller for linked arrays and local-rotation synchronization.
- Independent array projectors and color preservation for radial arrays and copied cones.
- Collapsed **About Projector** panel for modified-version information.

- Added clear attribution for the original Projectors project, Jonas Schell, and contributors.
- Added Luiz Fernandes as maintainer of this modified version and credited the modifications.
- Added a collapsed **About Projector** section in the Blender Projector panel with maintainer,
  original project, license, and repository information.
- Added `CREDITS.md` and ensured the existing full `LICENSE` is preserved for distribution.
- Made the release builder fail if `LICENSE` or `CREDITS.md` would be omitted from the package.
- Corrected the modified repository URL in the installation instructions and aligned the documented
  latest release with the manifest and existing `v2026.5.2` tag.
- Documented that release publication is triggered by pushing a `v*` tag, not by pushing directly to
  `main`.

### Automatic commit summary - 2026-12-20 - 41287fb

The following changes were merged or pushed to `main`:

- Add repository contributor guidelines ([aef90dd](https://github.com/lubasampa/Projectors_addon_blender/commit/aef90dd2ca03cb3b7c00eca9644526709a03e3e2))
- Automate changelog updates from main commits ([13980c5](https://github.com/lubasampa/Projectors_addon_blender/commit/13980c56248799d9e36df1dc9bcecd748e0ec808))
- Keep changelog in English ([c442b72](https://github.com/lubasampa/Projectors_addon_blender/commit/c442b722043975b4628f7927bd1a7043a150d59a))
- Document modified addon and automate tagged releases ([68a733a](https://github.com/lubasampa/Projectors_addon_blender/commit/68a733a607ddde57d7e37ec11cde279b3cc77084))
## v2026.5.2 - 2026-05-02

Existing release tag. See the Git history for the complete feature and bug-fix history.
