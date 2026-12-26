"""Expose the galleon leader only once its tag is within reach of its pin."""
def apply(scene):
    import fades
    line = scene.objects['Leader | galleon']
    action = line.animation_data.action
    assert action.users==1
    line[fades.EVENTS]=[219,225,1]
    fades._write_fade_curve(line,[(219,225,'enter')])
    visible=action.fcurves.find('hide_render')
    assert visible
    for k in visible.keyframe_points:
        if 201 <= k.co.x <= 203:
            k.co.x += 16
    visible.update()
    assert all((visible.evaluate(f)<.5)==(219<=f<=2469) for f in range(1,4085)),[tuple(k.co) for k in visible.keyframe_points]
    fade=action.fcurves.find('["sz_fade"]')
    assert fade and abs(fade.evaluate(219)-1)<.0001 and abs(fade.evaluate(225))<.0001
    print('GALLEON HOLD', [fade.evaluate(f) for f in range(219,226)])
