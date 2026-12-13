#!/bin/zsh
# Render every part in its locked version under the current light (lib.py) into render/out/locked/, then one sheet.
# These are the reference images for the agreed look (CLAUDE.md section 3): compare future renders against them.
cd "${0:A:h}/../.."
O=render/out/locked; mkdir -p $O
typeset -A V
V=(plate a seam a subpanel a rails c screw a badge d knob a hero_knob c key c key_row b icon_key a lamp d switch a display a
   chip b screen a slider a depth_bar a engraving a effect_card b alu_plate a walnut a alu_knob c alu_switch b alu_screw c alu_thumb b)
for p in plate seam subpanel rails screw badge knob hero_knob key key_row icon_key lamp switch display chip screen slider depth_bar engraving effect_card alu_plate walnut alu_knob alu_switch alu_screw alu_thumb; do
  d=$O/$p; mkdir -p $d
  blender -b -P render/kit/$p.py -- $d ${V[$p]} > $d/log.txt 2>&1 && echo "OK $p" || echo "FAIL $p"
done
