# Log
- 2026-12-14 Fill Maker built in the kit (graphite, OLED pattern screen 578 x 548, gslot/gthumb K23 a). Found and fixed the 'blank in a cached layer' gap: drawImage takes the current colour's alpha; Kit parts now draw at opacity 1 (9f03fba). Lilt's screws now solid (waiting on George's OK); Scatter unchanged (0.00).
- 2026-12-14 Scatter in the kit (graphite): oled export adds the envelope's 190 x 82 screen. Scatter now uses Kit parts throughout (see scatter wiki/log.md). Found: in Scatter's paintBay a screen drawn there was painted over (cause not found; drawn beside the cloud's instead). usage: 5-hour +13.0%-ish, see end line.
- 2026-12-14 George: "All looks great" on the screens: S9 locked, phase 5 marked done on the board (his OK on the before/after; Live play-throughs still welcome). kit_locked.py gains S9. Lilt reference snapshots retaken.
- 2026-12-14 Phase 5, Lilt's screen as a mint VFD (S9, waiting on George's OK): VfdFx (OledFx at glow 0.6, size 4, mesh 4 %), the vfd export (ascreen-684-164 smoky black). Fixed: the glow's shrink only picked samples (a sharp offset copy, text looked doubled); now an averaged shrink plus a 3-tap blur (Scatter's OLED glow too). Checked: Lilt and Scatter checks/run.sh all pass, both installed; before/after sent.
- 2026-12-14 Phase 5, Scatter's screen: OLED bench (artifact 3xSpHfPEQ3DbfHp4PRMsTs); George had no strong opinion, so preset B (S8). OledFx added (saturation per pixel, glow from a shrunk copy drawn beneath, faint grid); the oled export (800 x 316, black backing). Found: Kit::screen drawn into Scatter's cached layer came out blank (same gap as drawNine), so Scatter draws it live. Checked: kit_locked.py (S8), Scatter checks/run.sh all pass, screen measured 11 of 255 in the snapshot.
- 2026-12-14 Phase 5, Splinter's screen: the LCD bench (artifact MVVWMaFw8hfMMFVNhwynLb: 60 real frames of the buffer view through the kit screen, live sliders, db save); George chose between A and B (S6). LcdFx added to LeverLook.h (ghost via fading accumulation, row shifts by memcpy, tiled grid, flicker). Checked: kit_locked.py (S6 added); Splinter fault_tests, editor-check, pluginval 10 VST3, auval; snapshot by eye.
- 2026-12-14 K39: the aluminium palette's pointer is white paint (#eeeeea); George picked it over ochre on every knob (shown side by side). Checked: kit_locked.py 10/10, Lilt checks/run.sh all pass, snapshots retaken.
- 2026-12-14 Lilt in the kit (aluminium). export_assets.py: an alu set from the locked parts cut into the brushed plate (plate-alu, walnut, knob-44/56/72 two-tone, ascrew-0..3, akey-up/down, atrack/aslider 24-30, adisplay, aslot, athumb, ascreen-684-164 + glass); screens() now takes a finish; knobs get a matte catcher and fade_edge() (the soft shadow made a dark square at the frame edge). LeverLook: Kit takes a Finish (default Graphite, so Splinter and Scatter unchanged), adds screw/slot/thumb; the Aluminium LookAndFeel uses the kit slot and thumb, leaves keys, segments and the menu window to the editor (drawn beneath, as their shadows reach past the buttons), pale/ochre key words, bright/dim segment words; the pointer sits on the two-tone cap (0.80, as graphite). The plate as locked read ~105 of 255 (v3 ~214); George chose the bright one (K38, +2.6 stops on the plate). Checked: kit_locked.py 9/9 (K38 added), drift.sh, Scatter compiles, Lilt checks/run.sh all pass, snapshots by eye. Also changed: walnut.py runs its study only as a script (export imports its material); cmake embeds the a* parts for the aluminium finish. usage: 5-hour +10.0%, 7-day +1.0% over 41 min (now 5-hour 15%, 7-day 65%; includes anything else on the account meanwhile)
- 2026-12-13 Key row (a shared pocket, b pocket each, c raised frame), icon key (a engraved filled, b printed, c engraved bare; symbols via lib.stroke) and lamp (a domed lens, b flat frosted, c ring) rendered. lib: pocket_key(), KEY_MAT, KEY_PRESSED (darker) and PRESS 2.2 (pressed keys read clearly now), emissive(). Fixed: lamps blew out to white then peach (emission 60 to 1.3 so ochre holds under AgX); printed symbol joints flickered. Checked by eye. usage: 5-hour +2.0%, 7-day +0.0% over 10 min (now 5-hour 31%, 7-day 51%; includes anything else on the account meanwhile)
- 2026-12-13 Large knob c (K14), key c pocketed (K15), George. Plate light: George said make a call; kept the even sun light with no baked glow (K16), since a glow baked into parts would repeat wrongly across a full face and at each window size. Next parts: key row, icon key, lamp.
- 2026-12-13 George on the large knob: "Love the orange highlight" (K13, the ochre pointer stays). Its version (a, b, c), the key and the plate light check still open.
- 2026-12-13 Logo d (K11) and knob a (K12) locked. Large knob (a plain, b flange, c taller) and key (a flat, b cushioned, c pocketed; up, pressed, lamp socket) rendered; lib.rrect(), lamp_socket(), OCHRE (saturated for AgX). Two lighting faults found and fixed: (1) the area key light fell to black across a wide frame, so the key is now a sun (SUN 6.5, matched to the plate's brightness, angle 14 deg); (2) bpy.ops.object.shade_smooth() smoothed every selected object, plates included, bending their normals into a corner glow; now ob.data.shade_smooth() per object. Both change the approved plate a little (even, flatter): before/after sent, plate back to Waiting for George's OK. render/knob_test.py (the first one-off) still has the old operator; superseded by kit/, left as it was.
- 2026-12-13 Knob versions (a cap, b solid with wide chamfer, c dished with engraved pointer) at 36/44/56; lib.knob(style=), scene(height=). Fixed: c's groove didn't turn with the knob. c's fill reads dark (narrow groove). Waiting on George's pick, and the logo round 2.
- 2026-12-13 Rails c locked (K10, George). Logo round 2 still waiting.
- 2026-12-13 Screw a locked (K9). Logo round 2 from George's note (b closest; pressed in more, or cut out of the metal): d pressed 1.5 px with chamfered edges, e cut through (dark behind), f cut through with a polished plate behind. Rails still waiting on a pick.
- 2026-12-13 George's screen notes saved: wiki/screens.md (four layers, glass-only pass, display-type menu, two rules), decisions S1-S3, the screen part's brief rewritten from them, Phase 5 heroes carry his display suggestions (Splinter degraded LCD, Scatter OLED, Lilt VFD). No rendering.
- 2026-12-13 Seam a and inset panel a locked (K7; George "A is right", read as both). Rails (a flat with polished chamfer, b rounded, c flush with seam), screw (a countersunk hex, b button hex, c stainless dome slot), badge (a engraved pale, b raised polished, c on an inset metal plate) rendered. lib: polished(), prism(), cut_with(), aperture() (the logo from the SVG's numbers); the room now has a soft horizon band (HORIZON 0.35) so chamfers and domes get bright edges; overhead stays dark so the agreed plate is unchanged. Fixed: screw heads were below the plate; rail c and the plate shared a surface; the logo's L overlapped its frame (dark notch). Board v5, three picks waiting.
- 2026-12-13 Plate a locked (K6, George: "I like A"; lib.GRAPHITE now a). Seam (a V-groove, b open joint, c lap) and inset panel (a crisp 0.6 recess, b soft 1.4 recess, c raised plate) rendered as sheets; lib.cut() added (boolean before bevel). Fixed: the panel floor shared a surface with the cut (black bands); cut now goes 0.5 below the floor. Board v4, both waiting on George.
- 2026-12-13 Blender only (George: "a good opportunity to flesh out our Blender capacity"; K5 replaces K3, no Nano Banana or key). render/kit/lib.py (new): scene(), the one light rig, ortho camera, materials blasted/spun/knurled/paint (texture scales per px in object space), box(), plate(edge=left/right, chamfer), knob(diam, angle). render/kit/plate.py: three graphite plates a fine satin, b coarse matt with sparkle, c fine warmer and handled, each with the lit left chamfer and a 44 px knob. render/kit/sheet.py: contact sheets via tools/compare.py's PNG reader. Fixed on the way: grain was scaled per object (invisible, sparkle as big dots); the first edge faced away from the light; grain was below the denoiser's reach (bump distance 0.05 to 0.25). Checked by eye, full-res crops. Three plates render in about 30 s. Board v3 with the sheet; plate waiting on George's pick.
- 2026-12-13 Parts audit (George asked). Went through Lilt v3, Scatter and Splinter design images plus Scatter's lower bay sheet: 20 graphite parts, 6 aluminium. New against the first 14: inset panel, key row, icon key, chip, depth bar, effect card, small screen (in well), key with lamp socket, three switch heights, seam dividers; tick ring moved into engraving; slider gained its scale. Each part in render/parts.json now lists the plug-ins that use it (`in`); things drawn by code listed in `later`. Board v2 republished. Checked by eye against the three designs. usage: 5-hour +2.0%, 7-day +0.0% over 2 min (now 5-hour 10%, 7-day 48%; includes anything else on the account meanwhile)
- 2026-12-13 Kitset plan (George: describe every part first, Nano Banana one at a time, then Blender; knob less polished). render/parts.json (new): house description plus 14 part prompts in order, each with where it's used and what it becomes; render/build_board.py builds wiki/kit-board.html from it, published at https://claude.ai/artifact/1dH2nitvcGJrhAt8bSEz8u (db collection `items`). Knob cap now satin (roughness 0.42, anisotropy 0.45). Waiting on George: read the prompts, Gemini key in Keychain (service gemini-api-key), restart Claude Code for the Blender MCP tools.
- 2026-12-13 Realism test 1 (George: "let's do that" to Blender + Blender MCP). Installed Blender 5.3.1 and uv (Homebrew); MCP for Blender 2.5.2 registered in Claude Code (user scope) with DISABLE_TELEMETRY=true (its telemetry is on by default and can send prompts and screenshots; the env var switches it off in telemetry.py), add-on installed and enabled. render/knob_test.py (new): a 56 px graphite knob on a patch of plate, Cycles on the GPU, one soft key light top left (craft rule 5), orthographic top-down camera, pointer at -135/0/+135 into render/out (ignored). First pass far too bright (light-grey plate); second pass darkened lights and metals. Checked by eye only: concentric brushing on the cap holds still while the pointer turns, the contact shadow falls bottom right. Not yet: knurling isn't visible from straight above; plate grain too faint; no comparison at real size. About 30 s per frame at 960 px. usage: 5-hour +2.0%, 7-day +0.0% over 5 min (now 5-hour 5%, 7-day 48%)
- 2026-12-12 Scatter Graphite build, part 1. LeverLook.h: real Graphite tokens (from George's design), new tokens label/engraveAbove/engraveBelow/seamLight/layerA/layerB, engraved() and caption() take a finish (engraving reversed on graphite), seam uses seamLight, knob bodies chosen by finish (gknob-* on graphite, loaded on first use) with a 36 px size and graphite pointers (narrower on small knobs, a soft dark edge). LeverDesign.cmake: FINISH graphite. tools/compare.py (new): the match check from Lilt, generic, with regions from JSON and a colour side-by-side. Checked: Lilt's stopped and menu snapshots identical (0.00), playing and 200 % differ only by humaniser dots (0.06, 0.10); Lilt checks/run.sh all pass (pluginval 10 VST3+AU, auval, state); drift.sh passes. Not yet exercised: the graphite drawing paths run for the first time in part 2 (Scatter). usage: 5-hour +4.0%, 7-day +0.0% over 5 min (now 5-hour 70%, 7-day 32%; includes anything else on the account meanwhile)
- 2026-12-12 Graphite materials added from George's Scatter design: gknob-36/44/56/72, plate-graphite (Scatter-sized), rail-left/right, tools/gen_graphite.py (output path now next to itself). Fonts in the delivery were byte-identical to ours. LeverLook.h unchanged so far (Graphite tokens come with the Scatter build).
- 2026-12-12 Made from Lilt (George's suggestion 1). Moved LeverLook.h, assets (fonts, ui, aperture), gen_assets.py (now writes next to itself); added cmake/LeverDesign.cmake, checks/drift.sh, wiki with D1-D4 and the craft rules. Lilt now includes from here (its copies removed). Checked: Lilt's stopped snapshot is identical to before the move (0.0 mean difference), playing/Spotlight differ only by humaniser dots (0.12/0.06); lilt checks/run.sh all pass (pluginval 10 VST3+AU, auval, state compatibility); installed. Also changed: LeverLook.h header now says "include, never copy"; lilt/design pages point at ../../lever-design/assets. usage: see the end line in lilt's log for this task.

## 2026-12-13 Screen glass S5 (replaces S4)
- George: "the reflection on the screen looks awful", chose option a. export_assets.py glass pass: wider glass bevel (rim), room x3 for this pass only, a gradient emitter strip along the top edge (~12 px sheen); no shape over content. S4 struck, S5 in decisions.md and on the board; lib.REFLECTION updated.
- Splinter rebuilt: tests pass, auval passes, installed; snapshot: corner blob gone, soft top sheen.
- Also changed: render/kit/screen.py left as the S4 study. Used: 5-hour +2.0%, 7-day +0.0% over 6 min .

## 2026-12-13 Phase 4: Splinter's display windows and screens from the kit
- export_assets.py: gdisplay (K21 9-slice), gscreen-W-H + -glass (796x316, 220x110; LCD a little darker; S4 light at screen.py's size and place, glass roughness 0.12). LeverLook.h: Kit::display, Kit::screen, GlassLayer (35 %); drawNine cuts pieces once. LeverDesign.cmake embeds gdisplay + gscreen-*.
- Bugs met: export syntax slip (mine); the window cut level with the glass made it half transparent; a 9-slice drawn into Splinter's cached static layer came out blank (cause not found after four tries; help line now drawn live, noted in LeverLook.h).
- Splinter (kitset-look): tests pass, target.sh as before (tape strip is live content on the LCD), auval passes, installed.
- Also changed: nothing else. Used: 5-hour +12.0%, 7-day +2.0% over 30 min .

## 2026-12-13 Phase 4: Splinter's keys, switches and lamps from the kit
- export_assets.py: gkey-up/down, gtrack/gslider-24..30, glamp-off/on (transparent, shadow catcher). LeverLook.h: drawNine + lvrs::Kit. LeverDesign.cmake embeds them (graphite). render/kit/onplate.py previews.
- Splinter 7076096 (kitset-look): Theme.h helpers call lvrs::Kit. Tests pass, target.sh shifts as before, auval passes, installed.
- Fixed: lamp hole 4 -> 5.5 px and brighter (read as a speck). Seen, left as agreed: up and pressed keys are both dark (K15), the selection reads by its ochre text; the selected switch slider is dark too (K20), selection by white text.
- Also changed: nothing in Scatter's code; it would pick up the new assets only if it calls lvrs::Kit (it does not yet). Used: 5-hour +5.0%, 7-day +1.0% over 7 min .

## 2026-12-13 Phase 4 first pass: Splinter draws the kit's knobs, plate and rails; SurfaceLayer
- Committed locally on branch kitset (not pushed): 09b0339 kitset, 11b9a0f assets + SurfaceLayer, then the rail fix. render/kit/export_assets.py makes gknob-36/44/56/72 (body only, shadow catcher, pointer stays code), plate-graphite, rail-left/right at 4x -> @2x. LeverLook.h: SurfaceLayer (K36).
- Fixed: lib.scene's ortho scale now fits the longer side (the tall rail rendered zoomed 44x). No other part had a tall frame.
- Splinter (branch kitset-look, f6422db, local): SurfaceLayer added on top; submodule at lever-design kitset. fault_tests pass; checks/target.sh all regions shift 0,0 except 36 px knobs +0,+1 (2x); installed with scripts/install.sh, auval passes. drift.sh and kit_locked.py pass.
- Also changed: assets/ui graphite files replaced, so Scatter (builds from this tree) picks them up on its next build; tools/gen_graphite.py marked superseded.
- Used: 5-hour +7.0%, 7-day +1.0% over 10 min .

## 2026-12-13 Screen pane and key lamp fixed under the new light
- screen.py: LCD backing matte (Specular IOR Level 0.1, rough 0.9), value (0.0045, 0.0068, 0.0048): pane 27/32/27 against the plate's ~52, grey-green (was 73 grey under the studio light).
- lib.lamp_socket is now the agreed pinhole (K19), cut into a target; key.py passes the key. Re-rendered both into render/out/locked/, sheet and board refreshed. checks/kit_locked.py 8/8.
- Also changed: lamp_socket's behaviour (only key.py calls it). Used: 5-hour +1.0%, 7-day +0.0% over 2 min .

## 2026-12-13 Tuning locked (K33-K37), every part re-rendered under the new light
- George: "Make the plate more even then it's locked I'd say". lib.py: RIG defaults to studio (HDRI 1.4, rot 180, sun 6.5, Medium High Contrast), KNOB edge diamond-cut, GRAPHITE cooler and rough_var 0.06 -> 0.02. K16 struck. wiki/decisions.md and the board updated.
- Evenness: plate variation across a wide strip 1.95 -> 1.41 (same mean 38/39/44). New checks/kit_locked.py: 8/8 PASS.
- render/kit/rerender_locked.sh: all 26 parts OK into render/out/locked/ (reference images) plus locked-sheet.png. Fixed on the way: graphite slider slot now cut through (-7).
- Seen in the re-render, not fixed: the screen's LCD pane reads greyer under the studio light (backing calibrated on the old light); the lit key still carries the old domed lamp.
- Also changed: every part's look shifts with the shared light and plate (the choices stay). Used: 5-hour +2.0%, 7-day +0.0% over 11 min .

## 2026-12-13 Tuning pass follow-up: C with the plate lifted
- Calibrated on a plate patch: studio HDRI 1.4 + sun 6.5 under AgX Medium High Contrast gives 38/40/44 (today 39/40/45). Plate tint (0.029, 0.030, 0.035), material grain back to the locked value.
- render/out/tune/D@2x.png (plate 38/39/44 sd 1.6) and D-code@2x.png (with falloff 8/6 % and grain 1.2 %, sd 3.5). Checked by eye against today: lit knob rings, same plate value. Seen: the plate's slow roughness mottling is more visible under the studio light.
- Not agreed yet: nothing locked, RIG still defaults to classic. Also changed: assemble_buffer.py tuned plate recipe.
- Used: 5-hour +0.0%, 7-day +1.0% over 3 min .

## 2026-12-13 Tuning pass on the Buffer plate (studio HDRI, raking light, 4x, finishing)
- Downloaded with George's OK: Poly Haven Studio Small 09 (CC0, 6.3 MB) to render/hdri/ (git-ignored, README with source).
- lib.py: RIG switch (LEVER_RIG=studio; default classic, so locked parts unchanged), _studio() rig (HDRI + sun + low raking sun), knob option 'edge' (polished chamfer on the bevel faces). New render/kit/post.py (linear downscale, unsharp, falloff + grain stand-in), measure.py.
- Bug hit and fixed: edge material set on the WeightedNormal modifier, not the bevel.
- Measured plate (display 0-255): today 39/40/45 sd 2.5; kit now 40/41/43 sd 1.0; A 37/38/40; B and C 29/31/36 (the Medium High Contrast look darkened them too far); C + code grain sd 3.2.
- Result by eye: the diamond-cut knob edge (C) gives a real lit ring in place of today's drawn one; B/C plates need lifting back to ~39.
- Also changed: lib.py additions above (opt-in). Used: 5-hour +3.0%, 7-day +0.0% over 10 min .

## 2026-12-13 Phase 3: Splinter's Buffer plate assembled from the kit
- New render/kit/assemble_buffer.py (positions from ~/claude/fault/design/splinter_build.py body()), render/kit/crop.py. Compared with a fresh FaultPresets --2x snapshot (Gate Chop) cropped to the same region: render/out/assemble/buffer-compare@2x.png and @1x.
- Checked by eye side by side: layout, knob angles and text sizes match after one fix (Blender text size needed x1.3 against CSS px; values set to the snapshot's).
- Not yet done here: the key-lamp pinhole and the graphite slider's shallow slot (neither part is on this plate).
- Board v21: a-panel waiting on George. Also changed: nothing in Splinter.
- Used: 5-hour +4.0%, 7-day +1.0% over 7 min .

## 2026-12-13 Aluminium switch b, screw c, thumb b locked: kit complete
- George: "You can pick". ALU_SWITCH/ALU_SCREW/ALU_THUMB in lib.py, K30-K32 on the board. All 26 parts (20 graphite, 6 aluminium) locked.
- Board v20. Also changed: nothing else. Used: under 1% (no renders).

## 2026-12-13 Aluminium plate a, walnut a, knob c locked; aluminium switch, screw, thumb rendered
- George: "go with your picks". ALU_PLATE/WALNUT/ALU_KNOB in lib.py (ALU now marked K27), K27-K29 on the board.
- New render/kit/alu_switch.py, alu_screw.py (built from screw.py's heads), alu_thumb.py; sheets checked by eye. Fixed: the thumb slot did not cut through the plate, so its floor showed aluminium.
- Found, not changed: graphite slider.py (K23) has the same shallow cut (-5 in a 6 deep plate); it reads black there because the floor is graphite. Fix when assembling.
- Board v19 with recommendations (switch b, screw c, thumb b). Also changed: nothing else.
- Used: 5-hour +2.0%, 7-day +0.0% over 4 min .

## 2026-12-13 Reflection a locked (S4); aluminium plate, walnut, aluminium knobs rendered
- George: "A it is". REFLECTION in lib.py, S4 on the board and in wiki/decisions.md. All 20 graphite parts locked.
- Added lib.brushed (new shared material, brushed along X) and lib.ALU (first guess). New render/kit/alu_plate.py, walnut.py, alu_knob.py; sheets checked by eye. Walnut grain redone (wave bands read as corrugation).
- Board v18 with picks and recommendations (plate a, walnut a, knobs c).
- Also changed: lib.py gained brushed() and ALU; nothing existing changed.
- Used: 5-hour +2.0%, 7-day +1.0% over 4 min .

## 2026-12-13 Slider a, depth a, engraving a, card b locked; first screen (Splinter LCD)
- George: "A for all except b for the fourth". SLIDER/DEPTH_BAR/ENGRAVING/EFFECT_CARD in lib.py, K23-K26 on the board.
- New render/kit/screen.py per wiki/screens.md: base layer (housing, LCD backing, stand-in waveform + ghost), glass-only overlay PNG (holdout, transparent film and glass), preview composited with a screen blend. Three reflection shapes for the suite-wide choice (soft corner, window, top streak).
- Found: rendering glass in the same pass washed the pane grey; the layers are now kept apart. Non-metal backing needs a far lower value than the plate to read as dark. Sheet copied to render/out/well/ for the board.
- Board v17. Also changed: nothing else.
- Used: 5-hour +3.0%, 7-day +0.0% over 20 min .

## 2026-12-13 Switch a, window a, chip b locked; last four graphite parts rendered
- George: "go with your picks". SWITCH/DISPLAY/CHIP in lib.py, K20-K22 on the board.
- New render/kit/slider.py, depth_bar.py, engraving.py (Barlow Condensed 600 from assets/fonts), effect_card.py; sheets checked by eye. Fixed: card lamp overlapping a screw.
- Board v16 with picks and recommendations (slider a, depth a, engraving a, card b).
- Also changed: nothing else.
- Used: 5-hour +2.0%, 7-day +0.0% over 7 min .

## 2026-12-13 Lamp d locked; switch, display window, chip rendered
- George: "I like the pinhole". LAMP = 'd' in lib.py, K19 on the board. key.py's lit-key still uses the old domed lamp_socket; swap to the pinhole when assembling (not changed yet).
- New render/kit/switch.py, display.py, chip.py, three versions each; sheets checked by eye. Fixed: slider glossy streak (dropped smooth shading), window b grey pane, window c plate not opened.
- Board v15 published with picks and my recommendations (switch a, window a, chip b).
- Also changed: nothing else.
- Used: 5-hour +1.0%, 7-day +0.0% over 5 min .

## 2026-12-13 Key row b, icon key a locked; lamp round 2
- George: "B for the key rows", "A for the icon key", none of the lamps. KEY_ROW/ICON_KEY in lib.py, K17/K18 on the board.
- Lamp round 2 (render/kit/lamp.py d/e/f): pinhole, slit light pipe, faceted jewel. Lit glow lowered to 0.45 with a deeper ochre because 1.3 and 0.7 read peach. Round 1 sheet kept as lamp-sheet-round1.png.
- Checked by eye on the sheet. Board v14 published.
- Also changed: nothing else.
- Used: 5-hour +1% (now 3%), 7-day 52%.
