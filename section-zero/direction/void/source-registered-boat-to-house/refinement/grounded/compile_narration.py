"""Compile only the spoken paragraphs, using the checked earlier narration."""
import argparse
import json
from pathlib import Path

ROOT=Path(__file__).parent

p=argparse.ArgumentParser()
p.add_argument('previous_voice',type=Path)
p.add_argument('output',type=Path)
args=p.parse_args()
book=json.loads(args.previous_voice.read_text())
early={row['beat']:row['line'] for row in book}
# These four retained encoded takes preceded the most recent source wording.
early.update({
"49":"Imagine one more direction perpendicular to the first three. From farther back we can see what the boats share.",
"70":"We've called these ideas by their English names. What happens when we look for the same idea in another language?",
"71":"Start from the English map. As we pull back, we can give other languages room for their own map.",
"73":"Across these twelve languages, we can follow a familiar meaning from one local map to another."
})
before=list(json.loads((ROOT/'prefix-audit.json').read_text()))
for key,patch in json.loads((ROOT/'prefix-patches.json').read_text()).items():
    early[key]=patch['line']
later=json.loads((ROOT/'story-timeline.json').read_text())
args.output.write_text('\n\n'.join([early[k] for k in before]+[r['line'] for r in later.values()])+'\n')
