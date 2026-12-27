KIT-DRAWN-OPACITY started 2026-12-26 00:52 EST worker db1c2e47
Cause: check_text_overlap open=min(scale_x/full, col alpha); GEN fades sz_fade, col alpha const 1.0 live. check_label_inframe ignores alpha (pres only). check_fades own 1-fade.
Fix: kit/drawn_opacity.py single source: pres x scale_fraction(both axes, settled modal full_scale) x (1-sz_fade via fades spec member->control->dump channel look|obj-prop|<control>|["sz_fade"]|0); fade member/control missing channel refused by name; children_recursive needs parents map else refuse.
Consumers: unit3 check_text_overlap (builder+cap overlap_tol_px), unit3 check_label_inframe (drawn/readable/full from opacity, optional fades spec in table), unit2 check_fades (opacity value). No film_gate wiring (freeze).
Known-bads: sz_fade dissolve read drawn; faded card under visible text read open; missing control channel; overlap_tol 10000; y-only card grow; pulse-max full_scale; NaN/bool.
Reference: U2 GEN dump + spec/fades.json; U3 v6 (no sz_fade channels, no fade spec -> pres x scale); U3 GEN C1 dump channels controls+members.
Limits: compositor fades, true half_extents (job boundary); screen_floors/gate_u3_gen keep own alpha reads (outside boundary, flag).
