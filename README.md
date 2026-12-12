# lever-design

The shared look of the Lever Studios plug-ins (Lvrs): one copy, used by every plug-in, so they read as one family.

- `LeverLook.h`: palette and finishes (Aluminium, Graphite), fonts, drawing helpers and a JUCE LookAndFeel (image knobs, slot slider, keys, switches, display window, menus, tooltips, Spotlight styling). Header-only, JUCE only.
- `assets/`: the fonts (Barlow, Barlow Condensed, IBM Plex Mono: Latin subsets, SIL Open Font License, licences beside them), the rendered materials (`ui/`, made by `tools/gen_assets.py` and `tools/gen_graphite.py`) and the Aperture mark (`aperture.svg`).
- `cmake/LeverDesign.cmake`: how a plug-in uses it: `lever_design` (include path) and `lever_design_assets(<Name>Assets FINISH aluminium|graphite)` (the assets as JUCE binary data).
- `tools/compare.py`: the match-the-target check (a build snapshot against the design's target image).
- `wiki/`: decisions (D1 one copy, D2 two or three finishes, D3 craft rules, D4 build to a target image) and the craft rules.

## Using it in a plug-in

As a git submodule, pinned to one version:

```
git submodule add https://github.com/georgeeeeeeeeeeeeee/lever-design third_party/lever-design
```

Clone the plug-in with `git clone --recursive` (or run `git submodule update --init` after cloning). In CMake:

```
set(LEVER_DESIGN_DIR "${CMAKE_CURRENT_SOURCE_DIR}/third_party/lever-design" CACHE PATH "The shared Lever look")
include("${LEVER_DESIGN_DIR}/cmake/LeverDesign.cmake")
lever_design_assets(MyPluginAssets FINISH graphite)
```

Never copy files out of it into a plug-in.

## Licence

The code is under the GNU Affero General Public License v3 (`LICENSE`), as the Lever plug-ins are. The fonts keep their own SIL Open Font License (`assets/fonts/LICENSE-*`). The Lever Studios name and the Aperture mark identify Lever Studios products; the licence doesn't grant their use as a mark for anything else.
