cd ~/workspace/section-zero/polish
S=pipeline/wt/system/scenes/section-zero-b001-035.final.json
for k in 0 1 2 3 4 5; do
F=$(python3 -c "print(','.join(str(i*30) for i in range($k*40+10 if $k==0 else $k*40, min($k*40+40,241))))")
RENDER_LANE=fast RENDER_FRAMES=40 tools/render_slot.sh ~/workspace/tools/venv-capture/bin/python tools/warm_png.py $S - --only $F --png-dir plans/jobs/J0109-backward1/frames 2>&1 | tail -2
done
echo ALLDONE
