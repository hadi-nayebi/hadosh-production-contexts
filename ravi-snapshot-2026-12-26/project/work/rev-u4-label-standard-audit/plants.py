import csv, sys
sys.path.insert(0, 'work/u4-label-standard-audit')
import audit
rows = list(csv.DictReader(open('work/u4-label-standard-audit/labels.csv')))
outside = [r for r in rows
           if (r['body'].upper() in audit.AXIS_WORDS and r['role'] != 'axis')
           or (r['body'].lower() in audit.BOATS and r['role'] != 'boat')]
print('live axis/boat bodies outside judged role count_outside', len(outside))
for name, body, font, cap, col in [
    ("Ink | speed", "speed", "Oswald Bold", 24.0, "#FFF0CA"),
    ("Ink | CANOE", "CANOE", "Lora Bold", 20.0, "#222222"),
    ("Ink | Depth", "DEPTH", "Oswald Bold", 16.0, "#FFF0CA")]:
    role, _ = audit.classify(name, body, font)
    print('plant', name, repr(body), font, cap, '->', role, audit.judge(role, body, font, cap, col))
