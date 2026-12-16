cd "$(dirname "$0")"
for s in A B; do for c in 0 1; do
blender -b --factory-startup -P living.py -- --view pano --spot $s --curtain $c --spp 72 --w 6144 --out pano_$s$c 2>&1 | grep -E "Error|line [0-9]|RENDER"
blender -b --factory-startup -P groups.py -- pano_$s$c.exr ../photo/$s$c 6144 2>&1 | grep -E "GROUP|SCALES|Error|line "
done; done; echo ALLDONE
