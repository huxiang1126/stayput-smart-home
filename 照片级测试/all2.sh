cd "$(dirname "$0")"
for sc in ${@:-C0 C1 A0 A1 B0 B1 D0 K0 M0 M1 E0 E1 F0 F1 G0 G1 T0 N0 Y0}; do s=${sc:0:1}; c=${sc:1:1}
[ -f sets_$sc.json ] && { echo SKIP $sc; continue; }
blender -b --factory-startup -P pano.py -- --spot $s --curtain $c --spp 72 --w 6144 2>&1 | grep -E "Error|line [0-9]|RENDER_SEC" | cut -c1-60
blender -b --factory-startup -P groups2.py -- pano_$sc.exr $sc 6144 2>&1 | grep -E "ENERGY|GROUP|SETDONE|Error|line [0-9]"
[ -f sets_$sc.json ] && rm -f pano_$sc.exr
python3 finish2.py
done; echo ALLDONE
