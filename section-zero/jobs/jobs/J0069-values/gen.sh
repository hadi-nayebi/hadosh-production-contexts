cd ~/workspace/section-zero/polish/plans/jobs/J0069-values
python3 -c "import json;[print(r['beat']+'\t'+r['text']) for r in json.load(open('lines.json'))]" | while IFS=$'\t' read b t; do /opt/hatch/bin/tts speak --speed 130 --text "$t" --output $PWD/raw/$b.mp3 >/dev/null && echo "$b ok"; done
