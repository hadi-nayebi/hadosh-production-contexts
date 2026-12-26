#!/bin/bash
# One Blender at a time across rollout builds (dashboard order 16:45): flock, max 60 s wait per try.
exec flock -w 60 /home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock "$@"
