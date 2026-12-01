# Options bar

The context toolbar under the title bar that shows the active tool's settings (Photoshop's options bar, Bezier's context toolbar), with the hint bar beneath it.

## Anatomy

| Part | Size | Tokens |
| --- | --- | --- |
| Bar | `optionsbar-h-compact` 32px (Comfortable 40px), 12px side padding, 8px gaps | `surface-panel`, 1px `divider` below |
| Tool preset button | subtle button, 16px tool icon plus 10px chevron | opens the tool preset picker |
| Controls | 24px NumberBox, ComboBox, Checkbox, subtle toggle buttons | as those components |
| Labels | before a control, `body` | `text-secondary` |
| Group separator | 1 x 16px, 4px side margins | `divider-strong` |
| Hint bar | `infobar-h` 28px, lightbulb 14px, caption text | `surface-tabstrip`, `text-secondary`, the tool name in `body-strong` `text-primary` |

## Rules

- Content changes with the tool; per-tool control contents, left-to-right order, labels, and defaults are owned by each app's layout map in [`docs/design/layout-maps/`](../../layout-maps/README.md) (Photoshop's order for Gesso, Illustrator's Control/Properties order for Stilus, Lightroom Classic's toolbar/strip order for Albumen).
- In Stilus with a selection the bar shows the selection's X, Y, W and H (Bezier's document W/H when nothing is selected).
- Controls that do not apply are disabled with a reason tooltip, never hidden, so the bar does not jump.
- The hint bar is one line naming the tool and its modifier keys; View > Show Hints hides it.
- Overflow: controls at the right collapse into a trailing `ellipsis` button menu.

## Keyboard

The bar is a toolbar: F6 cycles focus between rail, options bar, canvas and dock; inside, Tab moves between controls; Enter commits a field and returns focus to the canvas; Escape reverts it.

## Native

The bar is an `isotone::ui` container that hosts the active tool's options view, chosen by the tool; it has no overflow chrome. Separators are the toolbar separator element. The hint bar shows the tool's hint string. UI Automation: ToolBar.
