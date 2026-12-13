# lever-design
The Lever Studios look, one copy for every Lvrs plug-in (made 12 Dec 2026 from Lilt's v3 redesign).
- `LeverLook.h`: palette and finishes, fonts, drawing helpers, the LookAndFeel (image knobs, slot slider, keys, switch, display window, menus, tooltips, Spotlight styling). Header-only, JUCE only.
- `assets/`: fonts (OFL subsets plus woff2 for design pages, with licences), `ui/` materials (rendered, never edited by hand), `aperture.svg` (the logo).
- `tools/gen_assets.py`: renders `assets/ui` (numpy + cv2).
- `cmake/LeverDesign.cmake`: how a plug-in uses all this. See the header of that file.
- `checks/drift.sh`: fails if any plug-in holds its own copy of the look.
- `tools/compare.py target build [--out f.png] [--regions r.json]`: the match-the-target check every plug-in uses.
Consumers: Lilt (aluminium); Scatter (graphite) being built. Each plug-in keeps its own layout and its own target/states design pages (e.g. lilt/design).
- `render/`: the kitset (13 Dec): `parts.json` (every part's prompt), `knob_test.py` (Blender), `build_board.py`. Board: https://claude.ai/artifact/1dH2nitvcGJrhAt8bSEz8u (db `items`, read it first).
Pages: [[screens]] (George's screen notes, read before any screen work), [[decisions]], [[craft]], [[plan]], [[log]].
