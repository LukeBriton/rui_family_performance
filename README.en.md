# RUI - Large Family Performance

[简体中文](README.md)

This local patch for [RUI:Character Unofficial](https://steamcommunity.com/sharedfiles/filedetails/?id=3239002020) limits how many relatives each list receives at once. It targets pauses when opening a character, switching tabs and panning the map with the character window open. It was developed against CK3 1.21.2 and RUI 20.0 and requires RUI's character window.

## Enable and use

**The repository includes all four GUI overrides generated from RUI:Character Unofficial 20.0 (Steam Workshop 3239002020).** With that version installed and enabled, you can install a fresh clone without running Python.

For a first manual installation, name the repository folder `rui_family_performance` and place it under `Paradox Interactive/Crusader Kings III/mod/` in Documents. Copy its `descriptor.mod` into the parent `mod` directory as `rui_family_performance.mod` and append `path="mod/rui_family_performance"` on a new line in the copy. Skip this step if you already used the installer.

Add **RUI - Large Family Performance** to your launcher playset **below RUI:Character Unofficial** and restart the game.

| Location | Default previews |
| --- | --- |
| Politics | 3 children and 3 siblings |
| Family | 6 children, 6 siblings, 4 secondary spouses and 4 concubines |
| Character sidebar | 3 secondary spouses. Click the overflow count to open the list. |

- **Hide previews.** Use the small icon to the left of the enlarge button at the top of Family. It toggles all previews in the table for the current game session, across characters. Fixed portraits such as parents, grandparents and the primary spouse remain.
- **Find any relative.** Headings keep the total count. An ellipsis marks a limited preview. Click a heading to expand its list. Lists longer than 24 offer First 24, Last 24 and All in RUI's original order. Closing the expanded list restores the default range. For more than 48 relatives, choose All to see the middle entries. This can bring back the pause.
- **Filter results.** RUI applies filters after the range is selected. Choose All to search the entire list. Hiding dead relatives can leave a preview empty, but its heading remains clickable. When previews are on, the hide-dead control appears whenever there are children or siblings, avoiding scans for dead relatives just to display the control.

## Does CK3 render portraits outside the viewport?

RUI 20.0 binds full rosters to lists inside scrolling areas. The sidebar's `maxverticalslots = 3` controls vertical placement while its data source remains `CharacterWindow.GetSecondarySpouses`. Counting visible portraits cannot tell us how many entries the engine creates, updates or lays out. The GUI files also cannot establish whether the GPU draws every off-screen portrait each frame. See the [CK3 interface documentation on UI components](https://github.com/jesec/ck3-modding-wiki/blob/master/wiki_pages/Interface.md#ui-components).

The patch uses `DataModelFirst` and `DataModelSkipFirst` to limit the rows passed to each list. Inactive expanded family lists and the unused detailed or compact layout receive zero rows. For a character with 1,000 children, the Politics child preview receives at most three rows. That bound applies to list entries. The engine may still compute the full roster and its count. The patch leaves characters, family rules, saves and the map renderer untouched.

## Rebuild after updating RUI

Use Python 3.10 or later with the standard library. Run PowerShell in the repository folder. By default the build reads the neighbouring `3239002020` directory. Set `$rui` to the installed RUI folder if it lives elsewhere.

```powershell
$rui = '..\3239002020'
python build.py --rui $rui
python build.py --rui $rui --check
$env:RUI_PATH = $rui
python -m unittest -v
```

The generator updates the four files below and records the version from RUI's `descriptor.mod` in each header. Git tracks both the patch source and the generated files. The `--check` option only verifies files. For a first installation, you can append `--install "path to the CK3 mod directory"` to the build command to create a `rui_family_performance.mod` file pointing to the repository. Playsets stay unchanged.

- `gui/00_tabs/sections/RUI_Ch_family_section.gui`
- `gui/00_tabs/RUI_Ch_family_tab.gui`
- `gui/00_sub_windows/RUI_Ch_social_relationship_sub_window.gui`
- `gui/00_expanded/RUI_Ch_expanded.gui`

Other mods overriding these files require merging. Rebuild after updating RUI. If the generator cannot locate a section, disable the patch so older overrides are not loaded. To disable it, untick it in the playset. The original RUI files stay intact.

## Measure the effect

1. Pause the same save at the same map position, zoom and UI scale. Pick one character with many relatives and a second with few relatives as a control.
2. Compare RUI alone, RUI with the patch, and RUI with the patch and previews hidden. Keep other mods and pinned tabs identical.
3. Time the first open separately from repeat opens. Switch between Politics, Family and Relationships. Record frame times while panning along the same route with the window open. Repeat each test several times.
4. Check range selection, filtering and portrait clicks. If the preview switch is missing, check load order and search the CK3 user folder's `logs/error.log` for `rfp_`, `RFP_` and the filenames above.

A player confirmed that the RUI 20.0 build works in-game. No frame-time or speedup figures are available. Offline tests exercise the generated binding expressions with simulated rosters and check GUI braces and bilingual localization keys.

Thanks to [original RUI creator @アステリオス](https://steamcommunity.com/sharedfiles/filedetails/?id=2838140104) and the maintainers of RUI:Character Unofficial. The four bundled GUI files adapt RUI:Character Unofficial 20.0. Your installed copy of RUI supplies the icons.
