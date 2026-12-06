"""Check the original workshop registration and the two ends of the outward move."""
import json

import cv2 as cv
import numpy as np

from grounded_exit import GroundedExit, entry

room=GroundedExit()
rgb=room.stage
out=room.open_at_rest
region=np.any(rgb!=out,axis=2)
y,x=np.where(region)
aperture_change=[int(x.min()),int(y.min()),int(x.max()),int(y.max())]
assert aperture_change[0]>=389 and aperture_change[1]>=8
assert aperture_change[2]<=702 and aperture_change[3]<=303
assert np.array_equal(rgb[360:,:],out[360:,:])
assert np.array_equal(room.reverse(out,0.,8.),out)
assert np.array_equal(room.reverse(out,8.,8.),out)
assert np.array_equal(room.window_picture(1.),room.far_picture(1.))
assert np.array_equal(room.anchor_and_direction[0],entry.anchor)
assert np.array_equal(room.anchor_and_direction[1],entry.ahead)
for p in (.73,.58,.42,.27):
    eye,axes=entry.camera(p)
    coords=entry.proj(entry.vertices,eye,axes)
    assert np.isfinite(coords).all() and np.mean(coords[:,2])>0
print(json.dumps({'same_original_asset':True,
                  'window_pixel_change_bounds':aperture_change,
                  'unchanged_table_pixels':True,
                  'crt_pose_from_original_entry':True,
                  'same_outside_plane':True,
                  'water_gain_change_db':round(20*np.log10(.0071/.025),2)},indent=2))
