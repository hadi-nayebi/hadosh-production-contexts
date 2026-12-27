set -x
date
timeout 600 /home/hatch/workspace/tools/blender-4.3.2/blender -b work/project/unit-06/Direction-06-Cut16-orig.blend -t 1 --python review/scratch2/sample_scene.py -- curves review/scratch2/curves_cut16 2>&1 | grep -E "CURVES|Error|Traceback" 
date
timeout 600 /home/hatch/workspace/tools/blender-4.3.2/blender -b work/project/unit-06/Direction-06-Ravi-v1.blend -t 1 --python review/scratch2/sample_scene.py -- curves review/scratch2/curves_v1 2>&1 | grep -E "CURVES|Error|Traceback"
date
timeout 600 /home/hatch/workspace/tools/blender-4.3.2/blender -b work/project/unit-06/Direction-06-Ravi-v1.blend -t 1 --python review/scratch2/sample_scene.py -- leaders review/scratch2/leaders_v1.json 2>&1 | grep -E "LEADERS|Error|Traceback"
timeout 600 /home/hatch/workspace/tools/blender-4.3.2/blender -b work/project/unit-06/Direction-06-Cut16-orig.blend -t 1 --python review/scratch2/sample_scene.py -- leaders review/scratch2/leaders_cut16.json 2>&1 | grep -E "LEADERS|Error|Traceback"
date
timeout 900 /home/hatch/workspace/tools/blender-4.3.2/blender -b work/project/unit-06/Direction-06-Ravi-v1-RETIMED.blend -t 1 --python review/scratch2/sample_scene.py -- texts review/scratch2/texts_rt.json 2>&1 | grep -E "TEXTS|Error|Traceback"
date
