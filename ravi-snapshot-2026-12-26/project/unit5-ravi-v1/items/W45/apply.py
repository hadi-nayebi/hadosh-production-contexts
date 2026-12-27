# W45 / U5-45: "boatness" lettering lands on the spoken "Boatness." (F2447).
# Measured: lettering alpha 100 % at F2443 (4 f early); card (porcelain + amber edge) alpha 100 % at F2447 already.
# So only the lettering entrance moves +4 (window 2432-2447 -> rewritten 2432-2451). Card untouched => all three land together on F2447.
import bpy, sys
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts'); import u5lib as L
L.shift_segment(bpy.data.objects['Name • boatness'], 2432, 2447, 4)
bpy.ops.wm.save_mainfile()
