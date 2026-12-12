---
id: N-205
row: "?"
beat: B062
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 16:54 EST"
attempts: 1
report:
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: pending-review
  sourced_items: 3
  minutes: 1
start: "16:53"
end: "16:54"
branch: muse/sz-noema-ctx
plan_ready: no
json_writes: 0
---
# B062 W primary (N-205, supersedes N-126 primary-unread)
SOURCES READ (primary, assets-intake/computer/ synced N-188): Direction-section-transcript.txt:29, notes.py '54a'/'55'/'56', review-word-timing.json beat '55', review-clock.json, polish-ledger.txt:107, purpose_return.py:19-26,165-172, voice55.wav 6.78s. oned/ is B001-B020 only, not B062 primary. Cross-check N-126/N-147.
CLAIMS (3 load-bearing, 0 duplicates):
1. Mapping/wording decision: film B062 = computer beat '55' (7.9s = final_script dur 7.9), NOT computer 62. Primary line "Here's the houseboat. That little step from the tip of boatness sets it apart. Where does that direction come from?" (transcript 1:46, word-timing start 105.94) vs final_script "Look at the houseboat..." — first sentence reworded, voice55.wav is wrong take for final wording; pulses/onsets must re-measure on placed Ravi take. Primary onsets (section clock): houseboat 106.50, little step 107.97/108.22, boatness 109.25, direction 111.46; sentence gaps 0.56/0.44s. src: transcript:29, review-word-timing '55'
2. Picture intent primary: "Draw the short dashed step from the mean tip to the houseboat. Let the viewer see both endpoints in the local pose before beginning the larger turn" (notes '55'); ledger 52: local difference given room before copy travels, step read against houseboat AND mean. Entry = B061/54a purpose map settled, ceramic cruise+houseboat pair faded before turn; exit = B063/56 original step stays visible while parallel copy translates/lengthens to origin. Staged CODE N-147 static hold 411.07-414.38 (>3s still candidate, no houseboat/step pulse) contradicts primary room-to-read + endpoints emphasis — defect stands, fix = step draw timed to "little step", endpoint pulses houseboat/step/boatness/direction. src: notes.py:27-31, polish-ledger:107
3. Mean construction primary: purpose map = 13 workshop vessels + cruise ship joins purpose comparison only (14 targets, pts=targets-mean, delta=houseboat pts) purpose_return.py:19-26; step drawn bmean->houseboat end via difference() :169-172, boatness label at mean. So staged avg-b062 mean-of-14-tips is right family, but recompute must use purpose targets incl cruise, not 13-boat speed mean — N-147 recompute gap now has primary formula. src: purpose_return.py:19-26,165-172
GAPS: placed Ravi-take onsets unmeasured; pose-clock (purpose_return u=t-68.8) to placed-clock conversion unquantified; avg tip recompute vs primary targets not done; not live (ends B039), plan_ready no. gaps_closed=1 (primary-unread blocker N-126).
HADI: none primary for B062; N-147 comment #22 carried, no quote invented.
STATS: N-205,B062,W,16:53,16:54,1,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y
