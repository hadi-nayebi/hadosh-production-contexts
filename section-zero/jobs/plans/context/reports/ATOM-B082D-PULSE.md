# ATOM-B082D-PULSE producer report · row 6495 · 2026-12-14 12:20 EST

STATS: gaps_closed=0 json_writes=0 pulses=0 voice_clips_b082.4=0 beat_span_s=2.000
CLAIMS:
- Row premise superseded: pre-lock narration "boat, houseboat, house" (onsets 3.47/3.86/4.42 s, B082.4.md audio.pulses) was removed by the Unit 8 lock 2026-12-13 02:18 EST; B082.4 = "(silent)" rise off the surface (plans/context/units/unit-08/TRANSCRIPT_LOCKED.md).
- Measured current staging fragment system/scenes/section-zero/b081-082d.json blob 562d718c == stage state.json rem (head aa5bdbb4); queued row-6450 spool 3b7d0c2c is identical for B082.4: narration "(no narration: silent rise off the surface)", timing.src span 2.000 s, 0 voice clips with beat B082.4, 1 visual layer (skel-cap-b082.4 skeleton caption), 0 pulse signals/keys in the fragment (sole "pulse" hit is _readme prose).
- Pulse rule (plans/knowledge/SYNC.md rules 1+9): peak -40..0 ms vs a spoken stressed onset, one pulse per onset, peaks >=0.5 s apart. With 0 spoken onsets in B082.4, 0 pulses is compliant; window/spacing pass vacuously. Adding boat/house pulses would pulse unspoken words on absent objects — fake pulses, refused.
- validate_compartments.py on pristine tree: 0 errors/15 warnings; validate_scene.py --no-smooth: 24 errors/50 warnings, pre-existing set; 0 validator lines mention B082.4 (outputs work/6495-out/val_comp.txt, val_scene.txt).
- No staging enqueue (any spool would equal base 562d718c), no live edit, no GitHub. Deep link ?t=B082.4. If a future ALT restores spoken boat/houseboat/house, re-mint a pulse row against that take's measured onsets.
