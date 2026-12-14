# CTX-TOOLS-1652 STATS
STATS new_items 8 sourced_items 8 gaps_closed 0 json_writes 0
## CLAIMS
1. 8 stale keys reconciled to fm ids, old-key grep in STATS.csv 8->0.
2. review.job fixed in 0286/1460/1463/1464/1465/1468/1476/1477 to equal fm id.
3. STATS 1852 data rows vs jobstats reviewed 1737 diff115 = fm-only placeholder-excluded vs body/inline-inclusive denominators.
4. jobviews --check old1852 new1852 identical key fields True before rename.
5. No parser re-fix made.
