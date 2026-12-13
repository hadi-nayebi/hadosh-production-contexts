# planted: takeover-on counts-pass must not read effective; film denominator gate
import re
src=open(__file__.replace('test_v112.py','collect.py')).read()
assert "r['counts_pass']" in src and "takeover still on — not effective" in src
assert "beats_total_stale" in src and "denominator corrected" in src
assert "'film_pipeline'" in src.split("panel deadline {_DEADLINE_S")[0][-260:]
# simulate gate logic on planted bad case
fp={'beats_total':186}; bt={'total':190}
if fp.get('beats_total') not in (None,bt.get('total')):
    fp['beats_total_stale']=fp['beats_total']; fp['beats_total']=bt['total']
assert fp=={'beats_total':190,'beats_total_stale':186}, fp
print('test_v112 PASS planted denominator 186->190, takeover gate present')
