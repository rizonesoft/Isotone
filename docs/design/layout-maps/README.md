# Isotone Layout Maps

Authoritative format specification for per-app layout maps under `docs/design/layout-maps/` (`stilus.md`, `gesso.md`, `albumen.md`, and each planned app's map when its planning section writes it). Each map defines the exact menus, tools, options-bar controls, default panels, dialogs, terminology, and shortcuts so a user of the app's reference program finds every control where their hands expect it while Isotone's own features sit beside their nearest analog.

## Map file header and provenance

Every map opens with a metadata block naming:

- **App:** the Isotone app (`Stilus`, `Gesso`, `Albumen`, etc.).
- **Reference program and captured version:** exact executable and `VersionInfo.ProductVersion` for driven captures (for example Illustrator 2026 `30.8.2`, Photoshop 2027 `28.0`), or the documented product and version for documentation-sourced maps (Lightroom Classic `15.5.1`).
- **Parity baseline:** the pinned inventory under `docs/parity/sources/<program>.md` (for example `photoshop-27.10.md`).
- **Part sources:** default provenance per part (`driven: docs/design/layout-maps/sources/<program>-<version>.json` or `docs: <URL>`).

### Mixed-source overrides and cross-version baseline reconciliation

When a single part combines driven UI Automation data with documentation fallback for custom-drawn controls, individual rows or row groups set the optional `Source` column (`driven` by default, or `docs:<URL>` for a documentation-filled control).

When the captured reference version differs from the pinned parity baseline (for example Photoshop `28.0` captured against `photoshop-27.10.md`), every baseline inventory row that moved, was renamed, or was removed by Adobe carries a `Baseline note` value:

- `same` (or `same-in-<ver>`): unchanged between the pinned parity baseline and the captured version.
- `moved-in-<ver>`: still present in `<ver>` at a new path/order (recorded at its `<ver>` position with the baseline path noted).
- `renamed-in-<ver>`: label-only rename by the reference vendor between baseline and `<ver>` (recorded with the captured label and baseline `Inventory id`, noting the former baseline label in `Notes`).
- `removed-in-<ver>`: removed by the reference vendor in `<ver>`; kept in Isotone if our parity catalog schedules it, or marked `omitted` citing an operator decision or backlog entry (`B-NNN`) under the `Status: omitted` rule below.
- `added-in-<ver>`: new in `<ver>` with no baseline inventory id (`Inventory id = null`).

Example distinguishing a planned rename, an operator-excluded cloud feature, and a backlog-deferred feature (verified against `docs/parity/gesso-parity.md` and `docs/parity/README.md`):

| Ref order | Order | Ref path | Inventory id | Our id | Our label | Shortcut | Status | Availability | Source | Baseline note | Notes |
| :---: | :---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 12 | 12 | `Filter > Neural Filters...` | `PS-B-0008` | `filter.ai_filters` | `AI Filters...` | `null` | `renamed` | `planned: D03 T19 §7` | `driven` | `same-in-28.0` | `glossary:neural-filters` (`IP-2054`) |
| 13 | `null` | `File > Share for Review...` | `PS-B-1390` | `null` | `null` | `null` | `omitted` | `n/a` | `driven` | `same-in-28.0` | `operator decision 2026-09-26` (`docs/parity/README.md:5`, cloud and collaboration stay excluded) |
| 14 | `null` | `Window > Content Credentials` | `PS-B-0656` | `null` | `null` | `null` | `omitted` | `n/a` | `driven` | `same-in-28.0` | `B-047` (deferred to backlog; `docs/parity/gesso-parity.md:5`) |

## Status, availability, and field applicability

Layout maps separate **naming/placement (`Status`)** from **implementation state (`Availability`)** so a planned command whose Adobe label is a trademark can record both its glossary-backed rename and its owning section simultaneously.

- **Status** (one of four values):
  - `same`: our feature uses the reference program's label, place, and shortcut verbatim.
  - `renamed`: our feature sits in the reference place under a glossary-backed replacement label for an Adobe trademark or product name; `Notes` MUST cite `glossary:<id>` from [`glossary.md`](glossary.md).
  - `own`: an Isotone-only feature placed by the placement rule below; `Notes` MUST name `analog:<ref_path_or_id>`.
  - `omitted`: a reference feature Isotone will not offer; `Notes` MUST cite an operator decision (for example `operator decision 2026-09-26`) or a backlog entry (`B-NNN`), and may optionally include the `excluded:` parity catalog row ID in parentheses (`IP-2356`, `NP-2264`), never a bare exclusion class or planned parity row alone.
- **Availability** (one of three values):
  - `built`: implemented and active in the shipping app.
  - `planned: D<NN> T<NN> §<N>`: not built yet; rendered disabled in its mapped position with tooltip `Planned: D<NN> T<NN> §<N>` (planned panels appear disabled in the `Window` menu and keep their mapped dock slot).
  - `n/a`: used only when `Status` is `omitted`.

### Field applicability by Status

`Ref order` and `Order` apply to the six ordered parts (`Menus`, `Tools`, `Options bar`, `Panels`, `Dialogs`, `Shortcuts`); Part 6 (`Terminology`) is unordered and omits both columns.

| Status | `Ref order` (ordered parts) | `Order` (ordered parts) | `Inventory id` | `Our id` | `Our label` | `Availability` | Required in `Notes` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `same` | required (`null` only for separators or `removed-in-<ver>` baseline rows) | required | inventory id or `null` | required | required (matches ref) | `built` or `planned: ...` | optional |
| `renamed` | required (`null` only for `removed-in-<ver>` baseline rows) | required | inventory id or `null` | required | required (matches glossary) | `built` or `planned: ...` | `glossary:<id>` |
| `own` | `null` | required | `null` | required | required | `built` or `planned: ...` | `analog:<nearest Adobe analog>` |
| `omitted` | required (`null` only for `removed-in-<ver>` baseline rows) | `null` | inventory id or `null` | `null` | `null` | `n/a` | operator decision or `B-NNN` (optional `excluded:` catalog row in parentheses) |

## Placement rule: Reference order versus Display order

Every ordered part tracks two ordinals:

- **`Ref order`**: the immutable 1-based ordinal from the reference program (`null` for `own` rows, menu separators `---`, and `removed-in-<ver>` baseline rows that no longer appear in the captured reference version). Inserting an Isotone feature never changes any reference item's `Ref order`.
- **`Order`**: the 1-based displayed ordinal in Isotone (`null` for `omitted` rows).

When placing an `own` feature in a part that has separators (Menus, Tools, Options bar, Panels, Dialogs):

1. Identify its nearest Adobe analog (`analog:<ref_path_or_id>`).
2. Place the `own` row immediately after the analog's group, behind a separator (`---`), never displacing a reference item's relative order.
3. Reference items after the insertion keep their exact `Ref order` while their `Order` increments cleanly.

Worked insertion sequence (adding Isotone's `Export WebP...` beside `Export As...`):

| Ref order | Order | Ref path | Our id | Our label | Status | Availability | Notes |
| :---: | :---: | --- | --- | --- | --- | --- | --- |
| 1 | 1 | `File > Export > Quick Export as PNG` | `file.export_png_quick` | `Quick Export as PNG` | `same` | `built` |  |
| 2 | 2 | `File > Export > Export As...` | `file.export_as` | `Export As...` | `same` | `built` |  |
| `null` | 3 | `---` | `sep.file_export_own` | `---` | `own` | `built` | `analog:File > Export > Export As...` |
| `null` | 4 | `null` | `file.export_webp` | `Export WebP...` | `own` | `planned: D03 T18 §2` | `analog:File > Export > Export As...` |
| 3 | 5 | `File > Export > Save for Web...` | `file.export_web` | `Save for Web...` | `same` | `planned: D03 T18 §3` |  |

For parts without visual separators:

- **Terminology:** `own` Isotone terms append in a dedicated `Isotone-only terms` table with `Ref term = null` and `Notes` naming the closest domain concept.
- **Shortcuts:** `own` shortcuts append in the profile's table with `Ref order = null` and follow the collision scope rules below (unique within `(Context, Profile)` for `Scope = global`, and unique within `(Context, Profile, Dialog id)` for `Scope = dialog:<Dialog id>`).

## Scopes: Command IDs, Contexts, Shortcut Profiles, and Modifier Order

- **Command / Feature ID (`Our id`) vs. Surface Appearance:** `Our id` identifies one feature globally (for example `edit.transform_scale`). A feature may appear in more than one part (for example in `Menus` and in a `Panels` footer button) by reusing the exact same `Our id` with a unique appearance key `(Context, Profile, Part, Location, Our id)` (where `Profile` is the app's default profile in Parts 1-5 and explicit in Part 7 `Shortcuts`; `Location` is `Ref path` in Menus, `Group` in Tools, `Tool id` in Options bar, `Panel` in Panels, `Dialog id > Group` in Dialogs, or `Scope:Shortcut` in Shortcuts). Two *different* features may never share an `Our id`.
- **Contexts (mode-specific layouts):** Apps whose layout changes by mode (such as Albumen's `library`, `develop`, `map`, `book`, `slideshow`, `print`, and `web` modules) declare a `common` context plus one named context per mode. Each mode inherits every `common` appearance unless overridden by a mode row matching `(Part, Our id)` (or `(Part, Overrides, Our id)` in `Notes` as `overrides:<inherited Location>` when `common` hosts the same `Our id` at two locations in the same part). Single-mode apps (Stilus, Gesso) use the implicit `default` context.
- **Shortcut Profiles, Dialog Scope, and Tool-Group Cycling:** Parts 1 (`Menus`), 2 (`Tools`), 4 (`Panels`), and 5 (`Dialogs`) record the app's **default** shortcut profile (`default`, or `illustrator` for Stilus). Part 7 (`Shortcuts`) carries a `Scope` column (`global` or `dialog:<Dialog id>`) and records both (a) non-menu/non-tool/non-panel global shortcuts in the default profile (`Scope = global`) and (b) every **alternative profile** override (`Profile = coreldraw`, etc.) for menu, tool, panel (`Scope = global`), or dialog control (`Scope = dialog:<Dialog id>`) bindings, reusing the exact same `Our id` without duplicating Parts 1, 2, 4, or 5. Global bindings (Parts 1, 2, 4, and Part 7 rows with `Scope = global`) MUST NOT bind to two different commands within one effective `(Context, Profile)` (including inherited `common` rows) EXCEPT across tools that belong to the **same tool `Group`** in `Tools`, where sharing one letter is how `Shift+<letter>` cycles through the flyout group (`docs/design/components/ToolRail/README.md`, for example Rectangular Marquee and Elliptical Marquee both binding `M` in Photoshop's Marquee group). Two tools in *different* tool groups, or a tool and a non-tool command, sharing a shortcut in one `(Context, Profile)` is a collision error. Dialog-local bindings (Part 5 `Dialogs` rows in the default profile, and Part 7 rows with `Scope = dialog:<Dialog id>` in an alternative profile) are scoped to `(Context, Profile, Dialog id)`: two controls in the same dialog MUST NOT share an accelerator within one `(Context, Profile)`, while independent dialogs may reuse the same mnemonic (for example `Alt+W` for Width in `dlg.new_document` and Wrap in `dlg.text_wrap` in either the default or an alternative profile).
- **Canonical modifier order:** Every shortcut uses Windows standard order: **`Ctrl`**, **`Shift`**, **`Alt`**, then the key, joined by `+` (for example `Ctrl+Z`, `Ctrl+Shift+Z`, `Ctrl+Alt+I`, `Shift+V`, `F12`). This matches `docs/design/components/Menu/README.md` and `scripts/layout-map.py`.

Worked two-context, tool-group, and multi-profile example (using the canonical parts: Parts 1-5 carry the default profile; Part 7 `Shortcuts` carries alternative-profile overrides):

| Context | Profile | Part | Location | Our id | Our label | Shortcut | Valid? | Why |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `common` | `default` (implicit) | `Menus` | `File > Save` | `file.save` | `Save` | `Ctrl+S` | Valid | Inherited by both `library` and `develop` |
| `library` | `default` (implicit) | `Menus` | `View > Grid` | `view.grid` | `Grid` | `G` | Valid | Active in `library` only |
| `develop` | `default` (implicit) | `Tools` | `Masking` | `tool.graduated_filter` | `Linear Gradient` | `M` | Valid | Active in `develop` only |
| `default` | `default` (implicit) | `Tools` | `Marquee` | `tool.marquee_rect` | `Rectangular Marquee` | `M` | Valid | Same tool group `Marquee` (Shift+M cycles) |
| `default` | `default` (implicit) | `Tools` | `Marquee` | `tool.marquee_ellipse` | `Elliptical Marquee` | `M` | Valid | Same tool group `Marquee` (Shift+M cycles) |
| `default` | `illustrator` (default) | `Menus` | `Object > Transform > Transform Again` | `object.transform_again` | `Transform Again` | `Ctrl+D` | Valid | Default profile binding on the Menus row (`AI-0229`) |
| `default` | `coreldraw` | `Shortcuts` | `global:Ctrl+D` | `edit.duplicate` | `Duplicate` | `Ctrl+D` | Valid | Alternative profile override in Part 7 `Shortcuts` |
| `default` | `illustrator` (default) | `Tools` | `Shape` | `tool.rectangle` | `Rectangle` | `M` | Valid | Default profile binding on the Tools row |
| `default` | `coreldraw` | `Shortcuts` | `global:F6` | `tool.rectangle` | `Rectangle` | `F6` | Valid | Same command (`tool.rectangle`) rebound in Part 7 `Shortcuts` for CorelDRAW profile |
| `develop` | `default` (implicit) | `Tools` | `Crop` | `tool.crop` | `Crop` | `Ctrl+S` | **Conflict** | Collides with inherited `common` `file.save` in `(develop, default)` |

## The seven required parts

Every app map contains all seven parts below, in this order:

### 1. Menus

One table per top-level menu in menu-bar order (`File`, `Edit`, ...). Columns: `Context | Ref order | Order | Ref path | Inventory id | Our id | Our label | Shortcut | Status | Availability | Source | Baseline note | Notes`. Separators use `Ref path = ---`.

Example row:

| Context | Ref order | Order | Ref path | Inventory id | Our id | Our label | Shortcut | Status | Availability | Source | Baseline note | Notes |
| --- | :---: | :---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `default` | 1 | 1 | `File > New...` | `AI-0957` | `file.new` | `New...` | `Ctrl+N` | `same` | `built` | `driven` | `same` |  |

### 2. Tools

The tool rail top to bottom. Columns: `Context | Group | Ref order | Order | Tool | Default in group | Inventory id | Our id | Our label | Shortcut | Shift cycle | Status | Availability | Source | Baseline note | Notes`.

Example row:

| Context | Group | Ref order | Order | Tool | Default in group | Inventory id | Our id | Our label | Shortcut | Shift cycle | Status | Availability | Source | Baseline note | Notes |
| --- | --- | :---: | :---: | --- | :---: | --- | --- | --- | --- | :---: | --- | --- | --- | --- | --- |
| `default` | `Selection` | 1 | 1 | `Selection tool` | `yes` | `AI-0001` | `tool.select` | `Selection` | `V` | `no` | `same` | `built` | `driven` | `same` |  |
| `default` | `Shape` | 9 | 9 | `Rectangle tool` | `yes` | `AI-0099` | `tool.rectangle` | `Rectangle` | `M` | `no` | `same` | `built` | `driven` | `same` | Default `illustrator` profile (rebound in Part 7 `Shortcuts` for `coreldraw`) |

### 3. Options bar

Per tool, controls left to right. Columns: `Context | Tool id | Ref order | Order | Control | Control kind | Inventory id | Our id | Our label | Default | Status | Availability | Source | Baseline note | Notes`.

Example row:

| Context | Tool id | Ref order | Order | Control | Control kind | Inventory id | Our id | Our label | Default | Status | Availability | Source | Baseline note | Notes |
| --- | --- | :---: | :---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `default` | `tool.select` | 1 | 1 | `X` | `NumberBox` | `AI-0237` | `opt.select.x` | `X` | `0 px` | `same` | `built` | `driven` | `same` |  |

### 4. Panels

Default workspace dock layout plus panel footer buttons and panel menu items. Columns: `Context | Panel | Dock side | Column | Tab group | Ref order | Order | Collapsed | Item kind | Inventory id | Our id | Our label | Shortcut | Status | Availability | Source | Baseline note | Notes` (`Item kind` is `panel`, `footer-button`, or `panel-menu`; `Shortcut` records the panel toggle or menu-item binding such as `F7`, or `null` when none).

Example row:

| Context | Panel | Dock side | Column | Tab group | Ref order | Order | Collapsed | Item kind | Inventory id | Our id | Our label | Shortcut | Status | Availability | Source | Baseline note | Notes |
| --- | --- | --- | :---: | :---: | :---: | :---: | :---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `default` | `Layers` | `right` | 1 | 2 | 1 | 1 | `no` | `panel` | `AI-0822` | `panel.layers` | `Layers` | `F7` | `same` | `built` | `driven` | `same` |  |

### 5. Dialogs

Every dialog and Preferences page in the reference inventory (zero exclusions). Columns: `Context | Dialog id | Dialog | Group | Ref order | Order | Tab order | Control | Control kind | Inventory id | Our id | Our label | Default | Shortcut | Button order | Status | Availability | Source | Baseline note | Notes` (`Tab order` records the keyboard traversal ordinal and equals `Order` when visual and keyboard order match; `Shortcut` records any mnemonic or control accelerator, or `null`).

Example row:

| Context | Dialog id | Dialog | Group | Ref order | Order | Tab order | Control | Control kind | Inventory id | Our id | Our label | Default | Shortcut | Button order | Status | Availability | Source | Baseline note | Notes |
| --- | --- | --- | --- | :---: | :---: | :---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `default` | `dlg.new_document` | `New Document` | `Dimensions` | 1 | 1 | 1 | `Width` | `NumberBox` | `AI-0957` | `dlg.new.width` | `Width` | `1920 px` | `null` | `Cancel, Create` | `same` | `planned: D02 T07 §14` | `driven` | `same` |  |

### 6. Terminology

Every domain term used in the app's UI strings, linking [`glossary.md`](glossary.md) in `Notes` (`glossary:<id>`) whenever `Status` is `renamed`. Terminology rows are unordered (no `Ref order` or `Order` column). Columns: `Ref term | Inventory id | Our id | Isotone term | Status | Availability | Notes`.

Example row:

| Ref term | Inventory id | Our id | Isotone term | Status | Availability | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `Smart Object` | `PS-A-0691` | `term.smart_object` | `Linked Object` | `renamed` | `planned: D03 T09 §4` | `glossary:smart-object` |

### 7. Shortcuts

Default-profile global shortcuts not attached to a menu item, tool, or panel (canvas gestures and tool modifiers, with `Scope = global`), plus every alternative shortcut profile override of a menu, tool, panel (`Scope = global`), or dialog control (`Scope = dialog:<Dialog id>`) binding (such as CorelDRAW in `stilus.md`; default-profile panel shortcuts live in Part 4 `Panels`, and default-profile dialog accelerators live in Part 5 `Dialogs`). Columns: `Context | Profile | Scope | Ref order | Order | Shortcut | Inventory id | Our id | Action | Status | Availability | Source | Baseline note | Notes`.

Example rows:

| Context | Profile | Scope | Ref order | Order | Shortcut | Inventory id | Our id | Action | Status | Availability | Source | Baseline note | Notes |
| --- | --- | --- | :---: | :---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `default` | `illustrator` | `global` | 1 | 1 | `Space` | `AI-0898` | `view.temp_pan` | `Temporary Hand (Pan)` | `same` | `built` | `driven` | `same` | Hold while dragging |
| `default` | `coreldraw` | `global` | 1 | 1 | `F6` | `AI-0099` | `tool.rectangle` | `Rectangle` | `same` | `built` | `docs:https://product.corel.com/help/CorelDRAW/540111130/Main/EN/Documentation/wwhelp/wwhimpl/js/html/wwhelp.htm` | `same` | Alternative profile override of `tool.rectangle` (Tools Part 2 default is `M`) |
| `default` | `coreldraw` | `dialog:dlg.new_document` | 1 | 1 | `Alt+W` | `AI-0957` | `dlg.new.width` | `Width` | `same` | `planned: D02 T07 §14` | `docs:https://product.corel.com/help/CorelDRAW/540111130/Main/EN/Documentation/wwhelp/wwhimpl/js/html/wwhelp.htm` | `same` | Alternative-profile dialog-local accelerator override scoped to `dlg.new_document` |

## Recorded defaults and cost of changing

The seven-part schema, separated `Status` and `Availability`, separated `Ref order` and `Order`, `(Context, Profile)` global and `(Context, Profile, Dialog id)` dialog-local shortcut uniqueness, and `Ctrl+Shift+Alt+<Key>` modifier order are the recorded defaults of `D01 T13 §1`. Changing any rule later requires updating this README, `scripts/layout-map.py` (`D01 T13 §2`), and the C++23 `LayoutMapConformance` parser (`D01 T13 §6`), then re-validating every committed map.
