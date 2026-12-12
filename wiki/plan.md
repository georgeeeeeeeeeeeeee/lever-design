# Plan
## 1. One copy (12 Dec)
- Done: LeverLook.h, assets, fonts, gen_assets.py and the craft rules moved here from Lilt; Lilt builds from here. Check: Lilt's snapshots match the ones from before the move (stopped 0.0 difference; playing differs only by the humaniser's dots); lilt checks/run.sh passes.
## 2. Graphite, on one simple dark instrument (George, 12 Dec: "do one simple dark instrument next to build Graphite cheaply")
- Done 12 Dec: George chose Scatter (it is kept and used) and designed it in Graphite. Materials in assets/ui (gknob-*, plate-graphite, rails), generator tools/gen_graphite.py. Build: ~/claude/scatter/wiki/redesign-brief.md, waiting on George's four answers.
- To do: graphite materials in gen_assets.py (plate per window size), Graphite tokens settled in palette(), FINISH graphite in LeverDesign.cmake. Check: that plug-in's target/compare loop.
## 3. Scatter, to stress-test the system (George, 12 Dec)
- To do after 2. Check: Scatter's target/compare loop, with LeverLook.h unchanged or changed only here.
## 4. Splinter (graphite), the second Graphite plug-in (12 Dec)
- To do: after George's Live check of Scatter, so anything Scatter teaches goes in first. Splinter's buffer view plan (George, 12 Dec) is at Phase 1, its target design. Before it builds: Splinter is public on GitHub, so it needs lever-design without the sibling folder (recommended: a git submodule). Check: ~/claude/fault/wiki/plan.md.
## Later
- To do: plates are sized per window (Lilt's is 736 x 480); gen_assets.py makes one per size as plug-ins arrive.
- To do: decide whether Spotlight.h moves here too (seven copies today; Lilt's is one version ahead).
- To do: before a plug-in that uses the look is published (Slip, Fillmaker and others are public on GitHub), make it build without this sibling folder (a submodule, or a copy made at release time).
- Maybe (D2): one powder-coat finish.
