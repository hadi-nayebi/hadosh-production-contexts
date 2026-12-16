# ASSET-PLAN v21 — Noema review r19 (watchdog1718)
verdict: problems
claim: ASSET-PLAN.review.v21.lock noema/watchdog1718 (absent at head 5a9ca293 before this commit; claim.py --git unavailable on this VM, lock lands in this commit)
checked: type file whole (101 lines, version 21), plan_check.py unique shape, selftest 159/159 rerun exit 0
problem: (1) role slug still encodes location: hero-p1-1 / hero-p1-2 split one element into two rows and pass — v21 claim "panel-ref role refused" is false for the slug form, the exact identity-split mechanism of the 65/42/52/57 divergence | planted: plan_check.check unique+require_flag_reason, rows image/hero-p1-1 cite[p1.1] + image/hero-p1-2 cite[p1.2], panels_walked p1.1,p1.2 -> None (pass) exit 0
problem: (2) background-once row citing every panel passes; flag_reason is enum-checked only, never bound to cite count, so the D40 reason can contradict the row | planted: image/hero flag_reason=background-once cite[p1.1,p1.2] -> None exit 0
problem: (3) empty_panels reason=repeat with no cited original panel passes; repeat binds to nothing | planted: row cite[p1.1], empty [{p1.2,repeat}] -> None exit 0
problem: (4) reuse binds registry role by norm_role only: registry role "Hero" (non-slug) matches row hero, so canonical identity is not slug-bound on the registry side | planted: reuse reg1 approved image/Hero, row image/hero -> None exit 0
credit: medium enum named in type+checker identical {audio,image,video,blender,motion,data}; producer-medium whitelist, duplicate cite, empty/cited contradiction, panels_walked exact cover all refuse correctly; selftest 159/159 verified.
