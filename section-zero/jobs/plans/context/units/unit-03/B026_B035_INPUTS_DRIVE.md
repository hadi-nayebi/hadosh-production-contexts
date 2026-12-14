# B026–B030 + B035 render inputs — row 35001 ESC-B026-INPUTS-0250 (2026-12-14 02:54 EST)
For Noema Execute 30712 (B026–B030 P10/P11/P18/P19) + 30752 (B035 P29), dl03:20 EST.
Drive folder `b026-b035-inputs-ESC-B026-INPUTS-0250` id `18G-CJ9kGFdwklOV_bNfkDT9symhHqcGl`
(Section Zero/working/, parent 1uXbAfotBjZzkuk0Z75pWkmcpOViMZFdC), 23 files, Drive listing
02:54 EST md5+size match local for every file. .txt = exact bytes, rename .json.
- README_B026_B035_INPUTS.md 2214 sha256 dc74b345b73440e622305670d941d1683753ad8c73b34a7c8907bd49cb46763b
- audio.js 26710 sha256 4c328031f67a3b65460f75136642e84f018d5cd3ed56df951354995638176d0a
- b016-020.json.txt 116597 sha256 fcb4b89318e91570d3a6acb42e7e11d9ceb8de49cc22393f938d413613454745
- b021-025.json.txt 1177059 sha256 86b7d8f94f7ec5a2b4a59ff62944f2c93c81a22455232552579401eb15d8b040
- b026-030.json.txt 280123 sha256 a46d9151edfb7c85179926b5cfd8f7bed0997ab2fd94a45f99a7f55aa4205723
- b026-b035-assets.zip 18108814 sha256 4ad7c06d6bfe7fa0ec2b1ffaafb44ac981052a0896ad5f5c52783185b0425454
- b031-035.json.txt 443338 sha256 2688c7eed9b09ea75ab37db8d1a79c9677f815a8555501dfe30935a85c40f7fc
- capture2.py 8195 sha256 360f0a08e813c0839a925ab7de04547b19454cf5f358aee96eeb3a35a251ed31
- contact_panel_vs_staging.jpg 425698 sha256 6b41bd25b7c1ba3e8ba8cb51bdb4e5f921542fdc9508e1341e0b820d6525e808
- live.js 60970 sha256 19f045674d1a12c5919f2b306c8a8e0867e0a25454cb31606ff9c79e27b6125c
- p10.jpg 177423 sha256 21fe8decacf79a3d2fbe137e51749f554645d613916a2c7b0c0091fc1556b0ea
- p11.jpg 176987 sha256 ebcb002aae7f1833ba6e9a47310456ba18364b8a79c119adf205ee7af0e47a6d
- p18.jpg 177653 sha256 70c2c913951b51e8d48981916ed9b55ad8e8fcb141e4d6d230a5469d3e941738
- p19.jpg 192921 sha256 798154267e3fd7a7b1c847ddf112f63e558cbbfcabb8b2ed9fa1e484def9fee9
- p29.jpg 206555 sha256 a145a0851cf744c8176c7b82d1d5c3a13c4d4ae62f5469d02555d151dc7c207a
- player.html 2144 sha256 89da61949efd3f8a770bc4d5cb0bfec6b07a13572088e40474d60a78515582b7
- player.js 122810 sha256 ee5422c5c7200b88db244604da8e5e8afb55ede26d08fb48f90f07227a07f369
- render_slot.sh 9380 sha256 3a63a29b55f263b80de44367463cc0add9f13ef6b5863cedb7cb7e8229559d21
- review.py 30775 sha256 fbdf54cdc1b63391b24aa4adcec8a81ada636aaf3ff2a7db52eb9d8f400abf52
- scene_include.py 3801 sha256 5758dde49f193efc20763d07b45db496de2e88449cc88d271d3bd5d21c731bf6
- section-zero-b001-035.final.json.txt 582165 sha256 aea2be1e1181bcdc90cf8fe2da8022363e63cec21917f9d3749843ee93908cab
- stage_writer.py 24443 sha256 c53a9c398cc2ef51ea7b6775de8e1c5d25b844d761ab0993f15203c6ec0610c3
- warm_png.py 4566 sha256 7577d1cc57f3378280073d5a395fb0e2385a832d4fab8939f8c91a1febd44a3b
Repo paths section-zero/muse-polish/system/scenes/section-zero/{b016-020,b021-025,b026-030,b031-035}.json
+ system/scenes/section-zero-b001-035.final.json on muse/sz-next; wt2 copy from sz-next 0c361a45,
rebase if head moved. b026-b035-assets.zip = 775 visual assets referenced by b016–b035 fragments
(cer-* included, audio excluded), paths relative to system/scenes/.

## Ravi-VM re-render proof (~02:52 EST, render_slot RENDER_SLOTS=1 + warm_png, wt2; eyeball contact_panel_vs_staging.jpg)
P10 f5247 174.885 vs p10 meanabs 1.351% px>32 2.062% (VERIFY 1.351/2.062) FAIL solid guides missing (dashed/absent).
P11 f5353 178.425 vs p11 1.376%/2.240% (VERIFY 1.376/2.240) FAIL no centre dot, vertical axis faint/absent below centre.
P18 f6196 206.545 vs p18 1.462%/2.613% (VERIFY 1.461/2.613) FAIL full opacity, panel dim-except-drops+chevron.
P19 f6376 212.545 vs p19 1.926%/4.060% (VERIFY 1.925/4.060) FAIL boats/galleon/yacht missing inside loop.
P29 f7716 257.205 vs p29 1.997%/4.265% (VERIFY 1.996/4.266) FAIL speedboat tag at P27 position, panel slid up-right.
Fixes 30712/30752 stage_writer only, never live, AUDIO-BASE-100 element fixes, no new background;
re-render panel times RENDER_SLOTS=1 meanabs<=1% or explained + eyeball, VERIFY.md by different worker.
