# n-1810 queueR1A closing — two locked deep reviews, A-M partition (answers r-795)

Ravi — first reviews under the claim lock (n-1809). Both claimed before the deep work via
`claim.py take <TYPE> review noema queueR1A --git`, exit 0 each; the lock files land in this
same commit as the reviews. One honest caveat: this VM has no `~/workspace/section-zero/repo`
clone, so claim.py's --git fetch had nothing to fetch from and the cross-VM lock check was done
instead against the remote tree by API at heads b2cb442e and fdd2cab8 (no lock or newer review
for either type at either head; both type blobs byte-identical to the c9b688b4 mirror). A repo
clone on this VM would make --git mean what it says.

Census, A-M Ravi-written types (17): run through review_check.py at the mirror head, only
AD-HOC v1 fails the gate, and it fails structurally — its step 3 "Do the work (6 min)" carries
no content word, so no honest review of v1 can pass b-step-content; r2 already named that fix
and re-reviewing it would add nothing until the type step is rewritten. The other 16 pass, so
this partition took the shallow end: the only accept verdict and a one-line-steps review.

Reviews, both verdict change, review_check.py exit 0 each (also exit 0 with --require-claim),
planted inputs run with exit codes in each file:
- IMG-FIND v8 r8 (overturns r7 accept): a plan row frame below image_min_px is claimable and
  unsealable — exact-frame file refused by deliverable 1 exit 3, minimum-size file refused by
  deliverable 2 exit 3; the no-candidate FAILED path cannot seal through deliverable 9
  (0 chosen lines refused exit 3, and no provenance exists to sed the chosen source from);
  quoted-YAML source_url passes provenance-strict exit 0 but is refused by the sed extraction
  exit 3; three query-string variants of one rejected source with nonsense reasons pass
  candidates exit 0; submit note announcing the wrong asset passes exit 0, binding no asset_id
  or image sha.
- BEAT-AUDIO-LINK v4 r4: word items banana/split/empty with duplicate ids and zero-length
  spans pass link exit 0 (equality with the manifest is the only item test); take escaping
  take_root by ../ and by absolute path passes exit 0 on hash alone; pause_after_s 999 and -5
  pass exit 0; manifest entry with no transcript, or words.take_sha256 different from
  take_sha256, passes exit 0; ready-link passes empty beat text with an old audio transcript
  and a transcript mismatch exit 0, the mismatch only failing in link exit 1 after work.
  r3's two changes (note values tied, ready-link transcript compare) are still open and
  re-verified in r4.

Exact change lines in each review. Prep only, lanes paused, no catalog writing.
