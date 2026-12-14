import importlib.util,pathlib
D=pathlib.Path(__file__).parent
spec=importlib.util.spec_from_file_location("collect",D/"collect.py"); c=importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
# planted 1: waiting_for re-date wins over stale fm deadline (53649 shape)
row='status: pending\ndeadline: "2026-12-14 15:30 EST"\nwaiting_for: "verify-only component of claimed parent 53008; flip only on measured clauses, dl 2026-12-14 16:15 EST TLDR-1532"\n'
assert c._esc_effective_dl(row,'15:30')==('16:15','waiting_for re-date')
# planted 2: fm re-date still wins when no waiting_for dl
assert c._esc_effective_dl('status: pending\ndeadline: "2026-12-14 11:10 EST"\n','10:40')==('11:10','row fm')
# planted 3: done row fm never overrides (redo shares parent)
assert c._esc_effective_dl('status: done\ndeadline: "2026-12-14 09:10 EST"\nwaiting_for: "x dl 2026-12-14 16:15 EST"\n','15:30')==(None,None)
# planted 4: oldest done-unreviewed is backlog, not settled; done is settled
assert 'still done-unreviewed' in c._oldest_label(0.6,'52045','LAYER-B067-2R','done-unreviewed')
assert 'settled since' in c._oldest_label(0.6,'1','X','done')
# planted 5: parked with current prose hold is not prev-gate debt; parked prev-only is
fm='waiting_for: "main curated live promotion (ALLOC-LIVE-PROMO-0151)"\nwaiting_for_prev: AUDIO-BASE-100\n'
assert c._gate_ids_from_fm(fm,'parked')==set()
assert c._gate_ids_from_fm('waiting_for_prev: AUDIO-BASE-100\n','parked')=={'AUDIO-BASE-100'}
assert c._gate_ids_from_fm('waiting_for: "held by HADI-PDF-STAMP (x)"\nwaiting_for_prev: AUDIO-BASE-100\n','parked')=={'HADI-PDF-STAMP'}
print("test_v163 PASS")

src=(D/"collect.py").read_text()
assert "running+claimed {(jf.get('running') or 0)+(jf.get('claimed') or 0)}" in src
print("test_v163 drift-label PASS")
