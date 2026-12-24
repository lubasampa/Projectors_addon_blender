# Add projectors to the built-in library

Use this guide when asking another AI or contributor to add a model. Work in the
`lubasampa/Projectors_addon_blender` checkout and read [AGENTS.md](../AGENTS.md).
The add-on targets Blender 5.3 or newer.

## Inputs to collect

- Exact Epson model codes and variants to include.
- Manufacturer specifications and installation diagrams, with page numbers.
- The supplied .blend files and any instructions about shared bodies, scale,
  lens exit, forward direction, or particular lens configurations.
- Whether the request includes generating a local test ZIP.

Treat attached manuals as evidence for dimensions and optics. Follow the user's
request for what to change. Ask for clarification if a missing origin, direction,
or optical limit would materially affect the result and cannot be inferred.

## Catalog schema

Read [equipment.py](../equipment.py), [the built-in inventory](EQUIPMENT_CATALOG.md),
and the JSON files in [assets](../assets) before editing. Keep model and lens
identifiers stable so saved scenes and personal library entries retain their identity.

| Entry type | Location | Data to record |
| --- | --- | --- |
| Integrated lens | `assets/integrated.json`, under `models` | `lumens`, `throw` as `[wide, tele]`, and model-specific `resolution`, `region`, `offset`, `offset_tele`, `asset`, `rotation` or `source` where applicable. The built-in lens identifier is `Integrated`. |
| Interchangeable lens | `assets/catalog.json`, `assets/pu2010.json`, `assets/pu1000.json`, or a new family JSON registered in `builtin_records()` | List each compatible lens code with the output in lumens per body, nominal throw range, region key, body asset and offset. Split families when compatibility or optical ranges differ. |

- Use normal-mode or documented nominal brightness in lumens. Distinguish white/color output, operating power in watts and brightness-limit percentages.
- Use the native physical panel resolution; 4K enhancement and accepted input formats do not change it. Add a missing native resolution to `RESOLUTIONS` if needed.
- Read throw as projection distance divided by **image width** at the intended aspect ratio. Prefer the manufacturer's nominal limits, and keep distance-table intercepts separate from the nominal ratio.
- A region is an ordered convex perimeter containing `[0,0]`, with H in percent of image width and V in percent of image height. Read combined limits from the diagram. Use `[[0,0]]` for models without optical shift. Keep digital image positioning, keystone and optical shift distinct.
- `offset` is the signed displacement of the **image center** from the optical axis as a percentage of image height. If a table gives the elevation of the bottom edge relative to the lens, divide by image height and add 50%. Set `offset_tele` when documented Wide and Tele endpoints differ; the add-on interpolates between them. Any approximation should identify its reference size, zoom and measurement origin.

## Prepare the body asset

1. Inspect the supplied .blend in background mode. Check dimensions and units,
   object-space origin, orientation, material assignments, dependencies and modifiers.
2. Write a new self-contained mesh library under `assets/`. Preserve local geometry
   around the beam exit. Bake scale into metres and preserve UVs, face material
   indices, normals and native shader nodes. Pack any required images and verify
   they resolve in a clean profile. Preserve the supplier's original file.
3. If the supplied origin is elsewhere, move the bundled mesh relative to the
   confirmed lens exit and disclose the correction or estimate. The add-on places
   the light and cone 2 mm forward of that origin along the optical axis.
4. Share a single asset filename when several records use the same body.
   For interchangeable families, update the built-in asset allowlist and
   `REQUIRED_DISTRIBUTION_FILES` in the builder as needed. Integrated assets are
   discovered from the JSON; verify the resolved asset path exists.

## Verify and document

- Update [the inventory](EQUIPMENT_CATALOG.md), `CHANGELOG.md` in English and the
  expectations in `tests.py`. Check model count, lens compatibility, native resolution,
  throw and shift limits, body/materials, and the light and cone positions.
- Run `git diff --check` and the Blender suite with the current checkout enabled.
  Use a temporary `BLENDER_USER_RESOURCES` directory to isolate personal overrides.
- If a ZIP is requested, use `python scripts/build_release.py` and install the ZIP in
  a fresh Blender 5.3 profile. Check the model without reliance on the source folder.
- Report the model added, source pages, any estimated offset, shared or untextured
  body, and test results. Follow the push rule in [AGENTS.md](../AGENTS.md).

For a personal catalog entry instead, use **Edit Library** inside Blender. Use
the JSON and asset workflow above when the model must ship with the add-on.
