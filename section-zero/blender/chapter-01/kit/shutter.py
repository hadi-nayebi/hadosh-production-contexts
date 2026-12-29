"""Hold camera-space shutter blades in front of the tallest desk arrow."""
def seat(scene):
    root=scene.objects['Flash']
    # Keep the projected geometry and the keyed timing. Scale the entire
    # local rig and its distance to the optical centre in equal proportion.
    assert scene.camera.data.type=='PERSP' and abs(root.location.z+4.6)<.001
    root.delta_location.z=2.3
    root.delta_scale=(.5,)*3
    scene['Shutter distance']=2.3
