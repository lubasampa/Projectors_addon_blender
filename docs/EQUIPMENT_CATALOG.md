# Built-in equipment catalog

The checkout contains **19 Epson models** and **132 catalog combinations**, including two additional unmounted configurations.
The list covers factory entries shipped with the source catalog. Personal entries are stored in the Blender user configuration.

## Integrated lenses

| Projector | Nominal lumens | Native panel | Throw ratio | Optical shift | Body asset |
| --- | ---: | --- | --- | --- | --- |
| EB-815E | 5,000 | 1920 × 1080 | 0.16–0.22 | Fixed | `eb-815e.blend` |
| EB-760Wi | 4,100 | 1280 × 800 | Table-based wall placement | Fixed | `eb-bl700-body.blend` |
| EB-760Wi (No Mount) | 4,100 | 1280 × 800 | Table-based placement | Fixed | `eb-bl700-unmounted.blend` |
| EB-770Fi (No Mount) | 4,100 | 1920 × 1080 | Table-based placement | Fixed | `eb-bl700-unmounted.blend` |
| EB-770Fi | 4,100 | 1920 × 1080 | Table-based wall placement | Fixed | `eb-bl700-body.blend` |
| EB-L210SF | 4,000 | 1920 × 1080 | 0.45–0.61 | Fixed | `eb-l210sf.blend` |
| EB-L210W | 4,500 | 1280 × 800 | 1.41–2.26 | Fixed | `eb-l200.blend` |
| EB-L260F | 4,600 | 1920 × 1080 | 1.32–2.12 | Fixed | `eb-l200.blend` |
| EB-L270F | 5,200 | 1920 × 1080 | 1.32–2.12 | Fixed | `eb-l200.blend` |
| EB-L690SU | 6,200 | 1920 × 1200 | 0.79–1.36 | H ±20%, V ±50% (coupled) | `eb-l690su.blend` |
| EB-L690U | 6,500 | 1920 × 1200 | 1.35–2.2 | H ±20%, V ±50% (coupled) | `eb-l690u.blend` |
| EB-L695SE | 6,000 | 1920 × 1200 | 0.5–0.7 | H ±20%, V ±50% (coupled) | `eb-l695se.blend` |
| EB-L790U | 7,300 | 1920 × 1200 | 1.35–2.2 | H ±20%, V ±50% (coupled) | `eb-l790u.blend` |
| EB-L795SE | 7,000 | 1920 × 1200 | 0.79–1.36 | H ±20%, V ±50% (coupled) | `eb-l795se.blend` |
| EB-L895E | 8,000 | 1920 × 1200 | 1.35–2.2 | H ±20%, V ±50% (coupled) | `eb-l895e.blend` |

The BrightLink models share Epson's CAD for the ELPMB62 mount. **Wall Distance (mm)** measures from the rear of the projector to the wall, assuming the projection surface is flush with it. The supplied CAD depicts the long mounting position, which the Epson guide specifies from 90 inches diagonal. The control covers 229–523 mm for the EB-760Wi and 208–523 mm for the EB-770Fi. It interpolates image width, height and top-edge drop from the native-aspect metric tables on pages 35 and 44. The lens exit and lower mounting-hole height were estimated from the CAD. [Epson ELPMB62 installation guide](https://files.support.epson.com/docid/cpd5/cpd58124.pdf#page=28)

## Interchangeable lenses

These models use a native 1920 × 1200 panel. Each lens code has its own throw range, nominal output and shift boundary in the linked catalog data.

| Projector | Compatible lens codes | Catalog |
| --- | ---: | --- |
| EB-PU2220B | 16 | [Specs by lens](../assets/catalog.json) |
| EB-PU2216B | 16 | [Specs by lens](../assets/catalog.json) |
| EB-PU2213B | 16 | [Specs by lens](../assets/catalog.json) |
| EB-PU2010B | 23 | [Specs by lens](../assets/pu2010.json) |
| EB-PU1008B | 23 | [Specs by lens](../assets/pu1000.json) |
| EB-PU1007W | 23 | [Specs by lens](../assets/pu1000.json) |

### EB-PU2220B, EB-PU2216B and EB-PU2213B

`ELPLL08`, `ELPLM08`, `ELPLM09`, `ELPLM10`, `ELPLM11`, `ELPLM15`, `ELPLU03`, `ELPLU03S`, `ELPLU04`, `ELPLW05`, `ELPLW06`, `ELPLW08`, `ELPLX02`, `ELPLX02S`, `ELPLX02W`, `ELPLX02WS`.

### EB-PU2010B

`ELPLL07`, `ELPLL08`, `ELPLM06`, `ELPLM07`, `ELPLM08`, `ELPLM09`, `ELPLM10`, `ELPLM11`, `ELPLM15`, `ELPLR04`, `ELPLS04`, `ELPLU02`, `ELPLU03`, `ELPLU03S`, `ELPLU04`, `ELPLW04`, `ELPLW05`, `ELPLW06`, `ELPLW08`, `ELPLX02`, `ELPLX02S`, `ELPLX02W`, `ELPLX02WS`.

### EB-PU1008B and EB-PU1007W

`ELPLL07`, `ELPLL08`, `ELPLM06`, `ELPLM07`, `ELPLM08`, `ELPLM09`, `ELPLM10`, `ELPLM11`, `ELPLM15`, `ELPLR04`, `ELPLS04`, `ELPLU02`, `ELPLU03`, `ELPLU03S`, `ELPLU04`, `ELPLW04`, `ELPLW05`, `ELPLW06`, `ELPLW08`, `ELPLX01`, `ELPLX01S`, `ELPLX01W`, `ELPLX01WS`.

## Manufacturer references

- EB-PU22 series Specifications Rev. D, pages 4, 8–12 and 34–35.
- [EB-PU2010 series Specifications Rev. 06](https://files.support.epson.com/pdf/specs/specifications_ebpu2010series_en_r106.pdf), pages 9–11, 27–28, 32–33 and 74–75.
- [EB-L890E series Specifications Rev. 01](https://files.support.epson.com/pdf/pleb690e_/pleb690e_specifications_eb-l890e_en_rev01.pdf), pages 3, 20–24 and 33.
- [EB-L210W/L260F/L270F user guide](https://files.support.epson.com/docid/cpd6/cpd63082.pdf), pages 12, 30–32 and 306–307.
- Epson PowerLite 815E and L210SF specification sheets and projection placement diagrams supplied with the 3D assets.

See [Add projectors to the built-in library](ADDING_PROJECTORS.md) for the catalog and asset workflow.
