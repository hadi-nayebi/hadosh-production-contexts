# claim locks
Created only by `python3 job_types/claim.py take <TYPE> <review|fix> <ravi|noema> <stream> --git` (O_EXCL). One file per type+kind+version: `<TYPE>.<kind>.v<N>.lock`. Never edit or create by hand. Commit the lock with the work it covers.
