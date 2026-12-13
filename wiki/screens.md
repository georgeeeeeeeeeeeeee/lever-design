# Screens (George's notes, 13 Dec 2026)
Read before building the screen well part or any plug-in's screen. Glass is where the rendered-object illusion works or fails, and it is mostly layering: the screen's contents are live (drawn by the plug-in), everything Blender makes is baked, so live content sits between baked layers.

## The four layers
1. **Housing and bezel**: Blender, with the screen area cut out.
2. **Screen backing**: a baked panel that sets the "off" colour. LCD: dark grey-green. OLED: pure black. VFD: smoky black.
3. **Live content**: drawn in code (JUCE).
4. **Glass overlay**: a transparent PNG holding only reflections, glare streaks and edge highlights, composited on top (screen or add blend, low opacity).

## The glass-only pass from Blender
- A thin glass slab over the recess: Principled BSDF, transmission 1, IOR about 1.5, roughness near 0 (a touch higher for anti-glare).
- Its own view layer, transparent film; the screen surface behind it set to holdout, so only what the glass reflects is captured.
- Reflections need shape: an HDRI or a couple of big area lights. Soft studio light looks expensive; a visible window shape looks like a real object on a desk.
- Bevel the glass edge: a thin bright rim where glass meets bezel sells it more than the reflections.

## What helps
- Inner shadow at the bezel edge (bezel shadows the screen, reads as recessed): baked into the backing or the overlay.
- Glare off the readouts: the highlight streak in a corner or along the top edge.
- Glow in code: bloom on live content (a blurred copy added underneath) comes from the plug-in; Blender can't know what's on screen.
- A faint pixel grid or scanline texture at 3-8 % opacity makes vector drawing feel like a physical display.
- Render at 2x; keep the overlay's highlights soft (hard specular edges alias when scaled).

## Display types: a small menu, like the finishes
Two or three display types, glass, bezel and recess built the same way for all; each instrument chooses one. Choose by what the screen shows:
- Dense visuals (waveforms, buffers, spectra): crisp OLED, true blacks, low-roughness glass. Suits Graphite on Scatter.
- Numbers, steps, modes: VFD or segment style, cyan or amber glow, smoky backing, slightly frosted glass. Hardware with warmth; could sit against Lilt's brushed aluminium.
- Character in the damage: a degraded display. Splinter: a slightly unstable LCD with faint ghosting or scanline wobble, a bit circuit-bent, but the changes must stay clearly readable (the buffer view shows exactly what it's doing).

## Two rules (locked, S2 and S3 in [[decisions]])
- Accents always come from the shared palette: a VFD's cyan is our cyan, not a stock VFD cyan.
- The glass reflection is the same on every instrument: same HDRI, same highlight shape, same corner. One studio lighting all the objects.

## Order
Settle the display type for the first instrument end to end, then see whether the second type feels like a sibling or a stranger.
Open: the reflection source (soft studio vs a visible window shape) is one choice for the whole suite, made with the first screen.
