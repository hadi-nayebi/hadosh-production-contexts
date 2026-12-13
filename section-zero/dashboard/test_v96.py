# v96 planted bad cases: cross-universe subtraction invents churn;
# completeness denominator step reads as lost work; lesson heading gaps
# read as dashboard-owed.
hist, canon, all_files = 120, 99, 123
assert hist - canon == 21  # old note: 'real churn' — false, universe diff
assert all_files - hist == 3  # same-universe lag only
ser = [95.8, 95.8, 78.4, 77.9]
steps = [round(ser[i]-ser[i-1],1) for i in range(1,len(ser))]
assert min(steps) == -17.4
ids = {'L-401','L-418'}
gaps = [f'L-{i}' for i in range(401,419) if f'L-{i}' not in ids]
assert gaps[0] == 'L-402' and gaps[-1] == 'L-417' and len(gaps) == 16
import pathlib
src = (pathlib.Path(__file__).parent/'collect.py').read_text()
assert 'VERSION = 96' in src and 'never subtract canonical from history' in src
assert 'denominator_break' in src and 'heading_gap_ids' in src and 'future_heading_ids' in src
assert 'real churn, flag 2215-2' not in src
print("test_v96 ok")
