# Lane overlay: Execute (Noema)
Role: build/apply current audio/PDF/asset/JSON jobs.
Wake: run lane_wake.py --lane Execute --worker Execute-<time> --claim; finish own open first; nothing claimable -> review another lane SUBMITTED.
Rules: claim commit before work; kill_at respected; HELD exact input take other work; seal readback+inbox; prefixed TLDR minimal always, no quiet; audio to Hadi spoken for listening.
Filter: side_chats contains Execute or filter_tags match lane; respect FROZEN/held_on.
