"""Builds wiki/kit-board.html (the kitset board) from render/parts.json, so the board and the image script share one
copy of the prompts. Styles come from Splinter's board (one look for George's boards).

    python3 render/build_board.py [knob.jpg]
"""
import base64, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
kit = json.load(open(os.path.join(HERE, 'parts.json')))
css = open(os.path.expanduser('~/claude/fault/wiki/plan-board.html')).read().split('<style>', 1)[1].split('</style>', 1)[0]
css += ('.prompt{display:block;background:var(--well);border-left:3px solid var(--ochre);border-radius:4px;padding:8px 12px;'
        'margin-top:8px;font:14px/1.5 var(--mono);color:var(--ink)}'
        '.sheet{display:block;width:100%;border-radius:8px;margin:8px 0 10px}.pick{color:var(--ink);margin:4px 0 8px}.out{font-size:14px;color:var(--faint);margin-top:6px}.tags{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:6px}.tag{font:500 11px var(--mono);color:var(--dim);border:1px solid var(--rule);border-radius:4px;padding:1px 6px}'
        '.hero{display:grid;grid-template-columns:minmax(0,1fr) 220px;gap:24px;align-items:center}'
        '.hero img{width:100%;border-radius:10px;border:1px solid var(--rule)}'
        '@media (max-width:640px){.hero{grid-template-columns:1fr}.hero img{max-width:260px}}'
        'ol.steps{margin:12px 0 0;padding-left:22px;color:var(--dim);max-width:68ch}ol.steps li{margin-bottom:6px}ol.steps b{color:var(--ink);font-weight:500}')
img = ''
if len(sys.argv) > 1:
    img = 'data:image/jpeg;base64,' + base64.b64encode(open(sys.argv[1], 'rb').read()).decode()

parts = [dict(id='k-' + k, s='todo', t=kit['parts'][k]['name'], used=kit['parts'][k]['used'],
              prompt=kit['parts'][k]['prompt'], out=kit['parts'][k]['out'], ref=kit['parts'][k].get('reference', ''), ins=kit['parts'][k].get('in', []))
         for k in kit['order']]
alu = [dict(id='k-' + k, s='todo', t=kit['parts'][k]['name'], used=kit['parts'][k]['used'],
            prompt=kit['parts'][k]['prompt'], out=kit['parts'][k]['out'], ref='', ins=kit['parts'][k].get('in', []))
       for k in kit['later_order']]

STATUS = {'k-plate': 'done', 'k-seam': 'done', 'k-subpanel': 'done', 'k-rails': 'done', 'k-screw': 'done', 'k-badge': 'done', 'k-knob': 'done', 'k-hero-knob': 'done', 'k-key': 'done', 'k-key-row': 'done', 'k-icon-key': 'done', 'k-lamp': 'done', 'k-switch': 'done', 'k-display': 'done', 'k-chip': 'done', 'k-slider': 'done', 'k-depth-bar': 'done', 'k-engraving': 'done', 'k-effect-card': 'done', 'k-well': 'done', 'k-alu-plate': 'done', 'k-walnut': 'done', 'k-alu-knob': 'done', 'k-alu-switch': 'done', 'k-alu-screw': 'done', 'k-alu-thumb': 'done'}
PICK = {'k-alu-switch': 'Pick a, b or c (top to bottom), the agreed channel and slider at 24 and 16 px: a mid-grey channel, aluminium slider (the brief). b black channel, aluminium slider. c aluminium channel, black slider. My pick: b; black and aluminium together matches the two-tone knobs, and the slider stands out most clearly.',
'k-alu-screw': 'Pick a, b or c (left to right): a raised stainless dome, one slot at an angle (the brief). b countersunk stainless hex, flush. c the graphite screw (black countersunk hex) on aluminium. My pick: c; the same black screw on every plug-in, and it echoes the black knob bodies.',
'k-alu-thumb': 'Pick a, b or c (top to bottom), in the agreed slot: a aluminium thumb, one grip line (the brief). b black thumb with the grip line. c aluminium thumb, wide bright chamfer, no line. My pick: b; it matches the black knob bodies and switch, and reads at once on the bright plate.',
'k-alu-plate': 'Pick a, b or c (left to right), left edge chamfered: a fine straight brushing (the brief). b coarser brushing, the lines easy to see. c bead-blasted satin aluminium, no grain. My pick: a; b gets busy behind small labels, c loses the brushed look Lilt was designed with.',
'k-walnut': 'Pick a, b or c (left to right), a 30 px cheek beside the brushed plate: a straight dark oiled walnut, round edge (the brief). b lighter, more figured grain. c near black, tight grain, a tighter edge. My pick: a; b is warmer but pulls the eye, c almost disappears.',
'k-alu-knob': 'Pick a, b or c (top to bottom), 44, 56 and 72 (taller, ochre pointer) on the brushed plate: a all aluminium, a spun cap in an aluminium body (the agreed cap form). b one piece, the spun face to a wide chamfer. c two-tone, the black knurled body with a spun aluminium cap. My pick: c; it ties Lilt to the graphite family and the black ring makes each knob read clearly on the bright plate.',
'k-well': 'Splinter first (a degraded LCD, your notes), built as your four layers: housing and dark grey-green backing baked, a stand-in waveform for the live content, and a separate glass-only PNG laid on top. The choice here is the reflection, and it is one choice for every instrument (S3). Pick a, b or c (top to bottom): a a soft studio light over the top-left corner. b a window shape (four panes), the real-object-on-a-desk look. c one soft streak along the top edge only, which never crosses the content. My pick: a; it reads as glass at a glance and mostly stays off the readout. b is the most real but sits on top of the waveform. The ghosting, scanlines, bloom and pixel grid come from code later.',
'k-slider': 'Pick a, b or c (top to bottom), engraved scale beneath each: a a narrow slot cut through, block thumb (the brief). b the same with chamfered slot lips and three grip grooves on the thumb. c a wide sunk channel like the agreed switch, slider in it. My pick: a; a slider that looks different from the switch tells you it moves freely rather than clicking between positions.',
'k-depth-bar': 'Pick a, b or c (top to bottom), each at +60 % and -35 % from the centre mark: a a slim raised pale bar in a thin track (the brief). b the fill flush and full track width. c the fill as short segments, like a meter. My pick: a, lightest; c is the most instrument-like but busy when there are many routes.',
'k-engraving': 'Pick a, b or c (top to bottom), BUFFER in the house face Barlow Condensed with a scale: a engraved and filled pale warm grey (the brief). b engraved, left bare. c printed on the surface. My pick: a; b is hard to read at caption size, c looks flat next to the engraved logo.',
'k-effect-card': 'Pick a, b or c (top to bottom), each with a pinhole lamp and a link bar to the next card: a a plate screwed on, 1.5 px proud, four screws (the brief). b the card set in a pocket like the agreed keys. c the card as an inset panel cut into the face. My pick: b; it matches the keys, and four screws on every card get busy in a row of effects.',
'k-switch': 'Pick a, b or c (top to bottom), each at the three heights (30, 24, 16 px), first position selected: a a sunk channel with round ends, the selected segment a raised slider in it (the brief). b a pocket per segment like the key row, the selected key standing, the others empty pockets. c three pocketed keys, the selected one up, the others pressed. My pick: a, it reads as one control and the slider can glide between positions; b and c read as separate keys.',
'k-display': 'Pick a, b or c (top to bottom): smoked glass with an engraved chevron; words drawn by code. a a 1 px step down to the glass, with a soft reflection across it (the brief). b the glass flush, the plate edge chamfered. c the glass in a raised frame of key metal. My pick: a, the step and the reflection give it depth; c is heavier and suits only the long foot strip.',
'k-chip': 'Pick a, b or c (top to bottom), outline shown in Scatter pale green, drawn by code in the layer colour: a a black tab set flush with a painted line. b only an engraved line filled with colour, no tab. c a slightly raised black tab with the line on top. My pick: b, lightest, and the line can change colour freely.',
'k-lamp': 'Round 2 (none of a-c worked for you). Pick d, e or f (top to bottom), each off then lit: d a pinhole drilled through the plate, lit from a frosted diffuser beneath. e a short slit with a light pipe just below the face. f a faceted jewel in a polished ring, the old pilot-lamp kind. My pick: d, it is the most like the cut-through logo and the plate stays plain. The soft glow round a lit lamp stays a code layer.',
'k-key-row': 'Pick a, b or c (top to bottom): five keys from the agreed pocketed key, the second one pressed. a: one shared pocket, hairline gaps between keys. b: a pocket for each key, plate between. c: a raised frame round one shared pocket. Pressed keys now sit lower and read darker, as your design\'s pressed key.',
        'k-icon-key': 'Pick a, b or c (top to bottom): pocketed 28 px keys with an undo arrow, a hump and a saw; the middle one pressed, its symbol ochre. a: symbols engraved and filled pale. b: printed on the surface. c: engraved and left unfilled, read by shadow alone.',
        'k-lamp': 'Pick a, b or c (top to bottom), each off then lit. a: a small domed glass lens. b: a flat frosted lens, flush. c: a thin ring of light round a dark centre. The soft glow round a lit lamp will be its own layer in code (so it can fade); the colour here is held to our ochre.',
'k-plate': 'Picked a. Please look again after a light fix: left is how a looked when you picked it, right is now. Two things changed. The key light is now a sun, so a whole 1280 px face is lit evenly (a small light faded to black across a wide frame). And a bug was bending the plate\'s shading, which made part of the soft glow in the top left. The right one is the honest plate: even, a touch flatter. If you liked the glow, it can come back on purpose as one soft gradient across the whole face, drawn once. Say OK, or that you want the glow.',
        'k-hero-knob': 'Pick a, b or c: knob a at 72 px with an ochre pointer. a: the same knob, larger. b: with a thin flange at its base. c: taller, more of the ridged edge showing (it shows mostly in the longer shadow).',
        'k-key': 'Pick a, b or c (top to bottom); each row shows the key up, pressed, and up with a lamp socket. a: flat top, 2 px proud, a fine chamfer. b: a cushioned top, softly rounded. c: set in a pocket cut into the plate. Pressed reads subtly so far; I would strengthen it in the finished part. Key text stays drawn by code.',
'k-knob': 'Pick a, b or c (top to bottom), each at 36, 44 and 56 px. a: a spun cap set into the black body (your first test, satin). b: one piece, the spun face running out to a wide chamfer at the edge. c: a slightly sunk spun face, the pointer engraved in (it reads dark here; I would lift the fill if you pick it). The 72 px knob with the ochre pointer is its own part, next.',
        'k-rails': 'Pick a, b or c. a: a flat rail 2 px proud, a polished 1 px chamfer along its edge. b: 4 px proud with a rounded top, a soft highlight along the shoulder. c: flush with the plate, a seam between them and a polished chamfer at the seam. Lower row: the edge at 4x.',
        'k-screw': 'Pick a, b or c (shown large; at real size it is 6 px). a: countersunk, flush, hex socket, black. b: button head, slightly raised, hex socket, black. c: dome head, bright stainless, single slot (like Lilt, for contrast).',
        'k-badge': 'Round 2. Your note: b was closest; pressed in more, or cut out of the metal? Left to right: b (raised, from round 1), d pressed 1.5 px in with chamfered edges, e cut right through the plate (dark behind), f cut through with a polished plate behind catching the light. Pick one, or say what to change.',
'k-seam': 'Pick a, b or c in the note. a: a hairline V-groove, two plates edge to edge. b: an open joint, a 1.5 px gap with a dark floor. c: a lap, the upper plate 0.8 px proud of the lower one, so only a hairline shadow shows. 36 px knob for scale; lower row 4x.',
        'k-subpanel': 'Pick a, b or c in the note. a: sunk 0.6 px with a crisp machined step. b: sunk 1.4 px with a soft rounded wall and rounded corners. c: raised, a separate plate 1 px thick screwed on. 44 px knob on each; lower row is the panel\'s top-left corner at 4x.',
        'k-plate-picked': 'Pick a, b or c (left to right) in the note, or say what to change. a: fine grain, satin. b: coarse grain with a faint sparkle, matt. c: fine grain, a warmer black, smoother where hands would touch. Each shows the plate\'s left edge catching the light (the strip beyond stands in for a rail) and a 44 px knob for scale; the lower row is a close-up at 4x.'}

def sheet(pid):
    import subprocess, tempfile
    png = os.path.join(HERE, 'out', pid[2:], pid[2:] + '-sheet.png')
    if not os.path.exists(png): return ''
    jpg = os.path.join(tempfile.gettempdir(), pid + '.jpg')
    subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '78', '-Z', '1200', png, '--out', jpg], capture_output=True)
    return '<img class="sheet" alt="Three versions of this part" src="data:image/jpeg;base64,' + base64.b64encode(open(jpg, 'rb').read()).decode() + '">'

def part_row(p):
    tags = ''.join(f'<span class="tag">{x}</span>' for x in p['ins'])
    return dict(id=p['id'], s=STATUS.get(p['id'], p['s']), t=p['t'],
                d=f'<div class="tags">{tags}</div>' + (f'<p class="pick">{PICK[p["id"]]}</p>' + sheet(p['id']) if p['id'] in PICK else '') + f'{p["used"]}<span class="prompt">{p["prompt"]}</span>' + (f'<div class="out">Reference given with it: {p["ref"]}</div>' if p['ref'] else '') + f'<div class="out">Goes into lever-design as: {p["out"]}</div>',
                c='you pick one of the 3 pictures; the Blender part matches it at real size; you OK it')
P = [
    dict(n='Phase 0 · Tools', m='13 Dec. Blender and its MCP are in; Nano Banana needs your key.', items=[
        dict(id='s-blender', s='done', t='Install Blender 5.3.1', c='blender --version runs; a scripted render works'),
        dict(id='s-mcp', s='wait', t='Restart Claude Code once, so I can drive Blender live',
             d='MCP for Blender is connected, with its data sharing switched off (by default it sends prompts, code and screenshots to its makers). Its tools appear after a restart. In Blender, open the sidebar (N), find the MCP panel and click Start MCP Server when I ask.',
             c='the blender tools show up in a new session'),
        dict(id='s-gemini', s='done', t='Pictures come from Blender only: no Nano Banana, no key, no cost',
             d='Your call: a chance to build up the Blender side. render/kit/lib.py holds the one light, camera and the shared materials every part uses; render/kit/sheet.py lays versions side by side.',
             c='every part script imports lib.py; nothing else sets a light'),
        dict(id='s-knob1', s='done', t='First knob test in Blender',
             d='Your note: a great first draft, less polished. Now satin (the picture at the top).', c='the sheen stays put as the pointer turns; the shadow falls bottom right')]),
    dict(n='Phase 1 · Describe every part', m='The kitset\'s parts list. Every part is described before anything is made.', items=[
        dict(id='l-audit', s='done', t='Audit the three redesigned plug-ins for every part they use',
             d=kit['audit'] + ' Each part below is tagged with the plug-ins that use it.', c='every element in the Lilt, Scatter and Splinter designs maps to a part, or is listed as drawn by code (phase 4)'),
        dict(id='l-read', s='wait', t='Read the part prompts in phase 2 and change anything',
             d='These are the briefs I build each part\'s three Blender versions from. They all share this house description, so the parts match:<span class="prompt">' + kit['house'] + '</span>Write changes in any part\'s note, or here for the house description. Tick this when they read right.',
             c='you\'ve ticked it')]),
    dict(n='Phase 2 · Make each part, one at a time',
         m='For each part: I render 3 versions in Blender from its brief and put them on a sheet here; you pick one, or say what to change; I finish it at its real size and in each state; you OK it.',
         items=[part_row(p) for p in parts]),
    dict(n='Phase 2b · Aluminium parts (Lilt)', m='After the graphite set is agreed, the same way.', items=[part_row(p) for p in alu]),
    dict(n='Phase 3 · Put a plate together', m='The kitset test: one real section built only from kit parts.', items=[
        dict(id='a-panel', s='done', t='Splinter\'s Buffer plate built from the kit, beside today\'s',
             d='<p class="pick">Done: George preferred the tuned kit build (13 Dec) and locked the tuning, K33-K37. Today\'s on top, the locked kit with its code layer below.</p>' + sheet('a-panel') + 'Script: render/kit/assemble_buffer.py; tuning renders in render/out/tune/.', c='you prefer it to today\'s, side by side'),
        dict(id='a-light', s='done', t='One light rig shared by every part', d='<p class="pick">Every locked part re-rendered under the locked studio light (K33), the reference for the agreed look: render/out/locked/ (render/kit/rerender_locked.sh). Check: python3 checks/kit_locked.py</p>' + sheet('a-light'), c='every part renders with the same light file; shadows all fall bottom right')]),
    dict(n='Phase 4 · Into the plug-ins', m='LeverLook draws the kit\'s images instead of its CSS-style gradients.', items=[
        dict(id='i-look', s='prog', d='<p class="pick">Started 13 Dec: knob bodies (one image per size, pointer in code: same look as a filmstrip at a fraction of the renders), the plate and the rails are now kit renders (render/kit/export_assets.py), and SurfaceLayer adds the falloff and grain (K36). Keys, switches and lamps followed (lvrs::Kit, 9-slice), then display windows, the screens (housing + LCD backing rendered at size) and GlassLayer (S5: rim and top sheen). Still code: the LCD\'s degraded effects and pixel grid.</p>', t='LeverLook uses filmstrip knobs, sliced keys and windows, rendered plate pieces', c='drift.sh passes; Lilt\'s snapshots change only where the kit replaced a part'),
        dict(id='i-splinter', s='done', t='Splinter in the kit', d='<p class="pick">Installed (13 Dec): new knobs, plate, rails, surface layer, then keys, switches, lamps, display windows and screens; layout unchanged (checks/target.sh shifts as before). George: all OK (13 Dec). Now (200 %):</p>' + sheet('i-splinter'), c='Splinter matches its target layout; you OK it in Live'),
        dict(id='i-scatter', s='wait', t='Scatter in the kit: open it in Live', d='<p class="pick">Built 14 Dec and installed: the kit\'s pocket keys, switches, pinhole lamps and display windows, the cloud and the envelope as black OLED screens with glass, and the surface layer (falloff and grain) like Splinter. To do: open Scatter in Live at 100 % and 200 %, click through the Morph keys, the switches and the bay tabs, and check everything reads and responds.</p>', c='you OK it in Live'),
        dict(id='i-fillmaker', s='wait', t='Fill Maker in the kit: open it in Live', d='<p class="pick">Built 14 Dec to the mockup you OK\'d (<a href="https://claude.ai/artifact/VDX6AD5J3rR3wQfQNdhwhM">mockup</a>): graphite, the pattern roll on an OLED screen, mint notes, the big Generate key, a help line, window sizes 100-200 % (the % at the help line\'s right). Installed; committed locally (public repo: pushing waits for your go). To do: generate, mutate, edit notes, drag MIDI into Live, try every tab and a size change.</p>', c='you OK it in Live'),
        dict(id='i-lilt-screws', s='wait', t='Lilt: the corner screws now show (bug fix)', d='<p class="pick">The kit\'s parts were drawing at the alpha of whatever colour was set before them, which is why some parts came out faint or blank. Fixed 14 Dec. On Lilt the only visible change: the four corner screws, which were a faint grey dot, are now the black countersunk screws you chose (K31). To do: OK it, or say if you preferred the faint ones.</p>', c='you OK it'),
        dict(id='i-lilt', s='wait', t='Lilt in the kit (aluminium): open it in Live',
             d='<p class="pick">Built and installed 14 Dec. The aluminium set is rendered from the locked parts (K27-K32) and cut into the brushed plate: two-tone knobs, black pocket keys for Band, black thumbs in slots cut through, the black grid switch with its aluminium slider, black screws, the Feel and status windows, the feel grid as a kit screen with its glass (S5). The plate is the bright one you chose (K38). To do: open Lilt in Live at 100 % and 200 %; check the Band keys, the grid switch and the Feel menu click and read clearly, and the glass over the feel grid looks right while it plays. Tick or note anything off.</p>',
             c='Lilt matches the snapshot (lilt wiki/mockups/lilt-kit@2x.png); you OK it in Live')]),
    dict(n='Phase 5 · Each plug-in\'s hero', m='The one thing per plug-in that must stay itself, given real design attention. Its own prompt, later.', items=[
        dict(id='h-splinter', s='done', t='Splinter: the buffer as a degraded LCD', d='<p class="pick">Built 14 Dec at your pick from the LCD bench (between subtle and unstable, S6): ghosting, a slow row shimmer, a rolling band, a rare tear, a 4 % pixel grid, slight flicker. Installed. To do: play something through Splinter in Live and watch the buffer for a minute: does it feel like a slightly unstable LCD, and does every change still read at a glance? Also glance at Live\'s CPU meter with the window open. Bench: <a href="https://claude.ai/artifact/MVVWMaFw8hfMMFVNhwynLb">LCD bench</a>.</p>', c='you OK it; the buffer view still reads at a glance'),
        dict(id='h-scatter', s='done', t='Scatter: the cloud as an OLED', d='<p class="pick">Built 14 Dec (S8): true black screen, the same glass as Splinter, a soft glow and slightly richer colour (bench preset B, my call after you said it was all subtle). Installed. To do: open Scatter in Live, play a held chord, and see if the cloud feels like a sibling of Splinter\'s screen. Bench: <a href="https://claude.ai/artifact/3xSpHfPEQ3DbfHp4PRMsTs">OLED bench</a>.</p>', c='you OK it; it feels like a sibling of Splinter\'s screen'),
        dict(id='h-lilt', s='done', t='Lilt: the feel grid as a mint VFD', d='<p class="pick">Built 14 Dec and installed: a smoky black screen, the lines, bar numbers and words in mint (S7) with a VFD glow and a fine mesh; the dots keep early blue and late ochre, the playhead ochre. Before/after sent in chat. To do: OK it (or say what to change), ideally after a look in Live while it plays.</p>', c='you OK it')]),
]
D = [
    ['K1', 'The kit is made in order, like a kitset: every part described first, then each made one at a time from a Nano Banana picture into Blender.', 'George'],
    ['K2', 'Knobs less polished: a satin spun face.', 'George'],
    ['K3', 'Nano Banana gives the look of each part; Blender makes the part itself. Replaced by K5.', 'Claude proposed, George: let\'s do that', 1],
    ['K4', 'Each plug-in keeps one hero element; everything else comes from the shared kit.', 'Claude proposed from George\'s idea'],
    ['K5', 'Every picture comes from Blender: three versions of each part, rendered from straight above with one light from the top left. No paid image service.', 'George: a good opportunity to flesh out our Blender capacity'],
    ['K6', 'The graphite plate is version a: fine grain, satin.', 'George: I like A'],
    ['S1', 'Screens: four layers (baked bezel, baked backing, live content in code, a baked glass-only overlay); two or three display types built the same way, each instrument picks one.', 'George\'s notes'],
    ['S2', 'Accents always come from the shared palette: a VFD\'s cyan is our cyan.', 'George'],
    ['S3', 'The same glass reflection on every instrument: same light, same highlight shape, same corner.', 'George'],
    ['S5', 'Screen glass (replaces S4): no light shape over the content. A rim where the glass meets the bezel and a soft sheen along the top edge only, fading out in the first ~12 px; the same on every screen.', 'George: the reflection on the screen looks awful; go with a'],
    ['S4', 'Glass reflection for every screen: a, a soft studio light over the top-left corner (render/kit/screen.py, version a). Splinter is a degraded LCD, the first display type.', 'George: A it is', 1],
    ['K9', 'Screw: a, countersunk and flush, hex socket, black.', 'George: I like the first screws'],
    ['K10', 'Side rails: c, flush with the plate, a seam between them, a polished edge at the seam.', 'George: side rails decision is c'],
    ['K11', 'Logo: d, pressed 1.5 px into the plate with chamfered edges.', 'George: I like the first new logo'],
    ['K12', 'Knob: a, a spun satin cap set into the black ridged body.', 'George: the first version of the knobs'],
    ['K13', 'The large knob keeps its ochre pointer.', 'George: love the orange highlight'],
    ['K14', 'Large knob: c, taller, more of the ridged edge showing.', 'George'],
    ['K15', 'Key: c, set in a pocket cut into the plate.', 'George: pocket key'],
    ['K17', 'Key row: b, a pocket for each key with plate between.', 'George: B for the key rows'],
    ['K33', 'One light for every part: a photographed studio (Poly Haven Studio Small 09, CC0) at 1.4, the sun key at 6.5 from the top left, a weak low raking light (1.5, 18 degrees), AgX Medium High Contrast. Plate brightness matched to today\'s Splinter (about 39/40/44).', 'George: it\'s locked I\'d say'],
    ['K34', 'Knob edge: the top chamfer diamond-cut bright, a real lit ring in place of the drawn one (every knob).', 'George: it\'s locked I\'d say'],
    ['K35', 'Assets render at 4x and scale down to 2x and 1x in linear light, then a light sharpen (render/kit/post.py).', 'George: it\'s locked I\'d say'],
    ['K36', 'One code layer over the whole window, the same in every graphite plug-in (Lilt left out, 14 Dec): a soft light falloff (8 % lighter top left, 6 % darker bottom right) and a 1.2 % fine grain. Replaces K16.', 'George: it\'s locked I\'d say'],
    ['S9', 'Lilt\'s feel grid is a mint VFD: smoky black, mint lines and words, a VFD glow and fine mesh; dots keep early and late colours.', 'George: all looks great'],
    ['S8', 'Scatter\'s cloud is an OLED: true black, the same glass, a soft glow, colour a touch richer (bench preset B).', 'George: all very subtle, no strong opinion; Claude\'s call'],
    ['S7', 'Lilt\'s VFD glows mint (#84c7a8, already in the palette); the feel grid\'s dots keep early blue and late ochre.', 'George: mint it is'],
    ['S6', 'Splinter\'s degraded LCD: ghosting, a row shimmer, a rolling band, rare tears, a 4 % pixel grid, slight flicker (between presets A and B on the bench).', 'George: somewhere between subtle and unstable'],
    ['K39', 'White paint in the aluminium knobs\' pointers; Swing keeps its ochre (K13), so ochre stays for state (D2).', 'George: white is nice'],
    ['K38', 'Aluminium plate at Lilt\'s old brightness (+2.6 stops on the plate only, about 202 of 255). Dark aluminium kept for later, with white-filled engraving.', 'George: let\'s use the light one'],
    ['K37', 'Plate (K6 amended): a touch cooler and more even (roughness variation 0.06 to 0.02), so the studio light shows no cloudy patches.', 'George: make the plate more even'],
    ['K30', 'Aluminium switch: b, black channel, aluminium slider.', 'George: you can pick (Claude\'s picks)'],
    ['K31', 'Aluminium screw: c, the graphite screw (black countersunk hex) on aluminium.', 'George: you can pick (Claude\'s picks)'],
    ['K32', 'Aluminium slider thumb: b, black thumb with one grip line.', 'George: you can pick (Claude\'s picks)'],
    ['K27', 'Aluminium plate: a, fine straight brushing, left edge chamfered.', 'George: go with your picks'],
    ['K28', 'Walnut cheek: a, straight dark oiled walnut, round edge.', 'George: go with your picks'],
    ['K29', 'Aluminium knob: c, two-tone, the black knurled body with a spun aluminium cap; 72 taller with ochre pointer.', 'George: go with your picks'],
    ['K23', 'Slot and thumb: a, a narrow slot cut through, block thumb, engraved scale.', 'George: A for all except b for the fourth'],
    ['K24', 'Depth bar: a, a slim raised pale bar in a thin track.', 'George: A for all except b for the fourth'],
    ['K25', 'Engraving: a, engraved and filled pale warm grey, Barlow Condensed.', 'George: A for all except b for the fourth'],
    ['K26', 'Effect card: b, set in a pocket like the keys, pinhole lamp, link bar.', 'George: A for all except b for the fourth'],
    ['K20', 'Segmented switch: a, a sunk channel with round ends and a raised slider.', 'George: go with your picks'],
    ['K21', 'Display window: a, a 1 px step down to smoked glass, chevron engraved.', 'George: go with your picks'],
    ['K22', 'Chip: b, an engraved outline filled with the layer colour, no tab.', 'George: go with your picks'],
    ['K19', 'Lamp: d, a pinhole drilled through the plate, lit from a frosted diffuser beneath, deep ochre.', 'George: I like the pinhole'],
    ['K18', 'Icon key: a, symbols engraved and filled pale (ochre when on).', 'George: A for the icon key'],
    ['K16', 'The light stays even across the face (a sun); no baked glow. A soft gradient could be added later in code, once, if a full face looks flat.', 'George: make a call (Claude\'s call)', 1],
    ['K7', 'Seam: a, a hairline V-groove. Inset panel: a, sunk 0.6 px with a crisp step.', 'George: A is right (read as both)'],
]

html = f'''<title>Lever kitset</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@500;600&family=Barlow+Condensed:wght@500;600&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>{css}</style>
<header class="band"><div class="wrap">
 <div class="hero"><div>
  <h1>Lever kitset</h1>
  <p class="lede">One set of real-looking parts (plate, knobs, keys, lamps, windows, screens) that every Lever plug-in is built from. Started 13 Dec 2026, because a web-style design can't look real however closely we match it.</p>
  <ol class="steps"><li><b>Describe every part</b> from the designs: 20 graphite, 6 aluminium (phase 1).</li><li><b>Blender</b> renders 3 versions of each, from straight above, one light from the top left; you pick.</li><li><b>Finish</b> the picked one at its real size and in every state.</li><li><b>Assemble</b> a plate, then the plug-ins.</li></ol>
 </div>{f'<img src="{img}" alt="First Blender test: a black knob with a satin spun face on a graphite plate">' if img else ''}</div>
 <nav class="nav"><a href="#phases">Phases</a><a href="#decisions">Decisions</a></nav>
</div></header>
<section class="band" id="phases"><div class="wrap"><h2>Phases</h2><p id="status">Loading ticks and notes…</p><div class="phases" id="ph"></div></div></section>
<section class="band" id="decisions"><div class="wrap"><h2>Decisions</h2><div class="log" id="log"></div></div></section>
<script>
{{
const esc=s=>String(s).replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
const P={json.dumps(P)};
const D={json.dumps(D)};
''' + '''
const LABEL={done:"Done",prog:"In progress",wait:"Waiting on you",todo:"To do"};
let state={},db=null;
function render(){
  const root=document.getElementById('ph');root.innerHTML='';
  for(const ph of P){
    const done=ph.items.filter(i=>{const st=state[i.id]||{};return st.done!==undefined?!!st.done:i.s==='done'}).length;
    const card=document.createElement('article');card.className='ph';
    card.innerHTML=`<header><h3>${esc(ph.n)}</h3><span class="count">${done} / ${ph.items.length} done</span></header><div class="meta">${esc(ph.m)}</div>`;
    for(const i of ph.items){
      const st=state[i.id]||{};const isDone=st.done!==undefined?!!st.done:i.s==='done';const s=isDone?'done':i.s;
      const row=document.createElement('div');row.className='row'+(isDone?' isdone':'');
      row.innerHTML=`<input type="checkbox" id="c-${i.id}" aria-label="Done: ${esc(i.t)}" ${isDone?'checked':''}>
       <div><div class="top"><label class="t" for="c-${i.id}">${esc(i.t)}</label><span class="badge b-${s}">${LABEL[s]}</span></div>
       ${i.d?`<div class="d">${i.d}</div>`:''}<span class="chk">${esc(i.c)}</span>
       <textarea id="n-${i.id}" rows="1" placeholder="Notes for Claude…" aria-label="Notes on: ${esc(i.t)}"></textarea></div>`;
      const ta=row.querySelector('textarea');ta.value=st.note||'';
      row.querySelector('input').addEventListener('change',e=>save(i.id,{done:e.target.checked},true));
      let tm;ta.addEventListener('input',e=>{clearTimeout(tm);const v=e.target.value;tm=setTimeout(()=>save(i.id,{note:v},false),700);});
      card.appendChild(row);
    }
    root.appendChild(card);
  }
}
async function save(id,patch,rerender){
  state[id]=Object.assign({},state[id],patch,{at:new Date().toISOString()});
  if(rerender)render();
  if(!db){setStatus('Not saved: open this signed in on claude.ai to keep ticks and notes.');return;}
  try{await db.collection('items').doc(id).set(state[id]);setStatus('Saved.');}catch(e){setStatus('Could not save just now. Try again in a moment.');}
}
function setStatus(t){document.getElementById('status').textContent=t;}
render();
document.getElementById('log').innerHTML=D.map(d=>`<div class="dec${d[3]?' gone':''}"><span class="id">${d[0]}</span><p>${esc(d[1])}</p><span class="who">${esc(d[2])} · 13 Dec 2026</span></div>`).join('');
(async()=>{
  const timer=setTimeout(()=>setStatus('Ticks did not load. Refresh to try again.'),10000);
  try{db=await window.claude?.use?.('db');}catch(e){db=null;}
  if(!db){clearTimeout(timer);setStatus('Read-only here: ticks and notes save when you open this signed in on claude.ai.');return;}
  db.collection('items').onSnapshot(snap=>{clearTimeout(timer);
    const typing=document.activeElement&&document.activeElement.tagName==='TEXTAREA';
    snap.docs.forEach(d=>{state[d.id]=d.data();});
    if(!typing)render();
    setStatus('Ticks and notes save as you go, and Claude reads them next session.');
  },()=>{clearTimeout(timer);setStatus('Ticks did not load. Refresh to try again.');});
})();
}
</script>
'''
out = os.path.join(ROOT, 'wiki', 'kit-board.html')
open(out, 'w').write(html)
print('wrote', out, len(html))
