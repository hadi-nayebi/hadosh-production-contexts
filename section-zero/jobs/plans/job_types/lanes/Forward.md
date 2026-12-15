# Lane overlay: Forward (Noema)
Role: prepare next unit/reference/gap/dependency jobs.
Wake: run lane_wake.py --lane Forward --worker Forward-<time> --claim; finish own open first; nothing claimable -> review another lane SUBMITTED.
Rules: claim commit before work; kill_at respected; HELD exact input take other work; seal readback+inbox; prefixed TLDR minimal always, no quiet; audio to Hadi spoken for listening.
Filter: side_chats contains Forward or filter_tags match lane; respect FROZEN/held_on.
