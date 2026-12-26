#!/bin/bash
# md -> html -> pdf (beside md) and docx (scratch, for Google Doc)
set -e
S=~/workspace/goals/section-zero-blender-film/hidden_files/handoff-scratch
F=~/workspace/goals/section-zero-blender-film/files
cd $S
venv/bin/python - <<'EOF'
import markdown,os
F=os.path.expanduser('~/workspace/goals/section-zero-blender-film/files/chatgpt-handoff-2026-12-25.md')
body=markdown.markdown(open(F).read(),extensions=['tables'])
css="""body{font-family:'DejaVu Sans',Arial,sans-serif;font-size:10.5pt;line-height:1.45;color:#222}
h1{font-size:18pt;color:#132B39}h2{font-size:14pt;color:#132B39;border-bottom:1px solid #ccc;padding-top:6pt}
h3{font-size:11.5pt;color:#00595B}table{border-collapse:collapse;width:100%;margin:6pt 0}
td,th{border:1px solid #bbb;padding:3pt 5pt;vertical-align:top;font-size:9.5pt}th{background:#eee}
code{font-family:'DejaVu Sans Mono',monospace;font-size:8.5pt}"""
open('handoff.html','w').write(f'<html><head><meta charset="utf-8"><title>Section Zero handoff to ChatGPT</title><style>{css}</style></head><body>{body}</body></html>')
EOF
rm -f handoff.pdf handoff.docx
soffice --headless --convert-to pdf:writer_web_pdf_Export handoff.html >/dev/null 2>&1
soffice --headless --convert-to 'docx:MS Word 2007 XML' handoff.html >/dev/null 2>&1
cp handoff.pdf $F/chatgpt-handoff-2026-12-25.pdf
ls -la handoff.pdf handoff.docx $F/chatgpt-handoff-2026-12-25.pdf
