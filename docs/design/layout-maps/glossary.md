# Isotone Layout-Map Terminology Glossary

Canonical terminology contract for Stilus, Gesso, Albumen, and future Isotone apps (`D01 T13 §1`). **Rule:** Isotone uses Adobe's own industry-standard terms verbatim so experienced designers work without re-learning vocabulary, EXCEPT for Adobe product names, service names, and registered trademarks, which take the recorded near-equivalent below (`Status: renamed` citing `glossary:<id>`). Third-party trademarks (such as Pantone) are likewise never used without license.

## Inventory scan provenance (2026-12-01)

Every candidate product, service, and trademark term was scanned across the three pinned parity inventories on 2026-12-01:

- `docs/parity/sources/photoshop-27.10.md` (Photoshop 27.10)
- `docs/parity/sources/illustrator-30.8.md` (Illustrator 30.8)
- `docs/parity/sources/lightroom-classic-15.5.1.md` (Lightroom Classic 15.5.1)

Every identified term has an explicit disposition below: `rename` (Isotone implements the capability under the recorded near-equivalent), `keep-verbatim` (generic creative-industry term used as-is), or `omit-cloud-service` (proprietary Adobe cloud/ecosystem service omitted under `excluded:cloud` or `other-app`).

## 1. Renamed Adobe and third-party trademarks (`Status: renamed`)

| Glossary id | Reference term | Isotone term | Apps | Inventory hits (PS / AI / LR) | Reason |
| --- | --- | --- | --- | :---: | --- |
| `glossary:camera-raw` | `Camera Raw` / `Camera Raw Filter` | `RAW Develop` / `Develop Filter` | Gesso, Albumen | 163 / 0 / 6 | Adobe product name |
| `glossary:content-aware-fill` | `Content-Aware Fill` / `Content-Aware Scale` / `Content-Aware Move` | `Context-Aware Fill` / `Context-Aware Scale` / `Context-Aware Move` | Gesso, Stilus, Albumen | 94 / 1 / 4 | Adobe trademarked feature name |
| `glossary:neural-filters` | `Neural Filters` | `AI Filters` | Gesso | 54 / 0 / 0 | Adobe branded feature suite |
| `glossary:generative-fill` | `Generative Fill` / `Generative Expand` / `Generative Recolor` | `AI Fill` / `AI Expand` / `AI Recolor` | Gesso, Stilus, Albumen | 98 / 64 / 14 | Adobe Firefly branded workflow |
| `glossary:firefly` | `Adobe Firefly` / `Firefly` | `AI Studio` / `On-Device & Provider AI` | Stilus, Gesso, Albumen | 19 / 15 / 11 | Adobe AI brand name |
| `glossary:smart-object` | `Smart Object` | `Linked Object` / `Embedded Object` | Gesso, Stilus, Albumen | 91 / 1 / 4 | Adobe Photoshop trademarked term |
| `glossary:smart-filter` | `Smart Filter` | `Live Filter` | Gesso | 44 / 0 / 0 | Adobe Photoshop trademarked term (matches Affinity/industry live-filter clarity) |
| `glossary:image-trace` | `Image Trace` / `Live Trace` | `Vector Trace` | Stilus | 0 / 25 / 0 | Adobe Illustrator branded feature name |
| `glossary:live-paint` | `Live Paint` | `Dynamic Paint` | Stilus | 0 / 24 / 0 | Adobe Illustrator branded feature name |
| `glossary:puppet-warp` | `Puppet Warp` | `Mesh Pin Warp` | Gesso, Stilus | 13 / 9 / 0 | Adobe trademarked tool name |
| `glossary:super-resolution` | `Super Resolution` | `AI Upscale` | Albumen, Gesso | 1 / 0 / 7 | Adobe Camera Raw branded feature name |
| `glossary:cc-libraries` | `Creative Cloud Libraries` / `CC Libraries` / `Libraries` | `Brand Kit & Asset Library` | Stilus, Gesso | 27 / 54 / 0 | Adobe Creative Cloud service (local/open equivalent in Isotone) |
| `glossary:isotone-color-picker` | `Adobe Color Picker` | `Isotone Color Picker` | Gesso, Stilus | 1 / 0 / 0 | Adobe branded dialog title (`PS-A-1430`) |
| `glossary:isotone-raw-profiles` | `Adobe Raw` (`Adobe Color`, `Adobe Monochrome`, `Adobe Portrait`, `Adobe Landscape`, `Adobe Neutral`, `Adobe Vivid`, `Adobe Standard`, `Adobe Adaptive`) | `Isotone Raw` (`Isotone Color`, `Isotone Monochrome`, `Isotone Portrait`, `Isotone Landscape`, `Isotone Neutral`, `Isotone Vivid`, `Isotone Standard`, `Isotone Adaptive`) | Albumen, Gesso | 0 / 0 / 12 | Adobe Camera Raw branded profile family (`LR-0729`) |
| `glossary:line-composer` | `Adobe Single-line Composer` / `Adobe Every-line Composer` | `Single-line Composer` / `Every-line Composer` | Gesso, Stilus, Folium | 2 / 2 / 0 | Adobe branded paragraph composition engine name |
| `glossary:pdf-presets` | `Adobe PDF` / `Adobe PDF Presets` | `PDF` / `PDF Presets` | Stilus, Gesso, Folium | 2 / 8 / 0 | Adobe brand prefix on ISO standard PDF format |
| `glossary:isotone-color-engine` | `Adobe ACE` | `Isotone Color Engine` | Gesso, Stilus, Albumen | 1 / 0 / 0 | Adobe Color Engine trademark |
| `glossary:albumen-default` | `Adobe Default` / `Reset to Adobe Default` | `Albumen Default` / `Reset to Albumen Default` | Albumen | 0 / 0 / 3 | Adobe branded develop default wording (`LP-0586`, `LR-0688`, `LR-0689`, `LR-1517`) |
| `glossary:pantone` | `Pantone` | `Spot Color Swatches` | Stilus, Gesso | 1 / 1 / 0 | Third-party registered trademark requiring commercial license |
| `glossary:photoshop` | `Adobe Photoshop` / `Photoshop` (in menus/hand-off) | `Gesso` | Stilus, Gesso, Albumen | 3248 / 20 / 24 | Adobe application trademark (`Edit in Photoshop` -> `Edit in Gesso`) |
| `glossary:illustrator` | `Adobe Illustrator` / `Illustrator` (in menus/hand-off) | `Stilus` | Stilus, Gesso | 3 / 1377 / 0 | Adobe application trademark (`Edit in Illustrator` -> `Edit in Stilus`) |
| `glossary:lightroom` | `Adobe Lightroom Classic` / `Lightroom` | `Albumen` | Albumen | 2 / 0 / 3142 | Adobe application trademark |
| `glossary:indesign` | `Adobe InDesign` | `Folium` | Stilus, Folium | 0 / 2 / 0 | Adobe application trademark |
| `glossary:acrobat` | `Adobe Acrobat` / `Acrobat` | `PDF Viewer` / `Prepress PDF` | Stilus, Gesso | 2 / 2 / 0 | Adobe application trademark |

## 2. Kept verbatim: industry-standard creative terms (`Status: same`)

| Term | Apps | Inventory hits (PS / AI / LR) | Disposition |
| --- | --- | :---: | --- |
| `Layers`, `Channels`, `Paths`, `Mask`, `Quick Mask` | Stilus, Gesso, Albumen | 16 / 0 / 0 (Quick Mask) | `keep-verbatim` -- standard graphics terminology |
| `Artboard` | Stilus, Gesso | 128 / 198 / 0 | `keep-verbatim` -- standard vector/UI canvas term |
| `Pathfinder` | Stilus, Gesso | 1 / 87 / 0 | `keep-verbatim` -- standard boolean geometry panel name |
| `Blending Mode`, `Curves`, `Levels`, `Histogram`, `Develop` | Gesso, Albumen | standard | `keep-verbatim` -- universal imaging terminology |
| `Color Range`, `Magic Wand` | Gesso, Stilus, Albumen | 44 / 14 / 3 | `keep-verbatim` -- universal selection tool terminology |
| `Healing Brush`, `Spot Healing`, `Clone Stamp` | Gesso, Albumen | 49 / 0 / 0 | `keep-verbatim` -- standard retouching tool names |
| `Liquify` | Gesso, Stilus | 81 / 9 / 0 | `keep-verbatim` -- universal mesh-distortion filter name |
| `HDR Merge`, `Panorama`, `Denoise` | Albumen, Gesso | 9 / 0 / 55 | `keep-verbatim` -- standard photographic processing terms |
| `Adobe RGB (1998)`, `Adobe Swatch Exchange (.ase)` | Stilus, Gesso, Albumen | standard | `keep-verbatim` -- standard ICC color space and interchange file format names |

## 3. Omitted proprietary Adobe ecosystem and cloud services (`Status: omitted`)

| Reference term | Inventory hits (PS / AI / LR) | Disposition | Reason |
| --- | :---: | --- | --- |
| `Creative Cloud` / `Cloud Documents` / `Adobe ID` | 24 / 18 / 1 | `omit-cloud-service` | `excluded:cloud` -- proprietary Adobe account, cloud storage, and sync |
| `Adobe Fonts` / `Typekit` | 11 / 11 / 0 | `omit-cloud-service` | `excluded:cloud` -- Adobe font subscription activation/browsing omitted (`docs/parity/gesso-parity.md:1810-1820`); installed local fonts remain in the standard font picker |
| `Adobe Stock` / `Adobe Exchange` | 10 / 7 / 4 | `omit-cloud-service` | `excluded:cloud` -- commercial Adobe stock and plugin marketplaces |
| `Adobe Bridge` | 8 / 3 / 1 | `omit-cloud-service` | Replaced by Albumen browse-without-importing (`D04 T05 §1`) |
| `Adobe Express`, `Adobe Fresco`, `Adobe Capture`, `Adobe Portfolio`, `Adobe Substance` | 15 / 8 / 50 | `omit-cloud-service` | `excluded:cloud` -- separate Adobe mobile, web, and material cloud services |
| `Adobe Dimension`, `Adobe After Effects`, `Adobe Premiere`, `Adobe Media Encoder` | 13 / 37 / 13 | `omit-cloud-service` | Separate external Adobe applications outside Isotone's local integrations |
| `Adobe Graphics Server data` | 0 / 1 / 0 | `omit-cloud-service` | Excluded in Stilus SVG options (`NP-2264`, `docs/parity/stilus-parity.md:2488`); `stilus:` namespace carries editing data |

## Maintenance rule

When a later capture (`D01 T13 §3`, `§4`, `§5`, or a planned app's map) encounters a new Adobe or third-party trademarked term, it adds a row to Section 1 of this glossary in the same commit as the map so `scripts/layout-map.py` (`D01 T13 §2`) resolves every `glossary:<id>` reference cleanly.
