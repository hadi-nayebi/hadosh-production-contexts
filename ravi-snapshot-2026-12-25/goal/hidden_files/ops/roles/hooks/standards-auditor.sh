#!/usr/bin/env bash
# Hook detector: Section Zero standards auditor (H130/H132). Poll every 1200 s. No secrets.
set -euo pipefail
source "$HATCH_HOOK_RUNTIME"
ROLES="$HOME/workspace/goals/section-zero-blender-film/hidden_files/ops/roles"
args=()
if [ "${HATCH_HOOK_DRY_RUN:-0}" = "1" ]; then args+=(--dry); fi
if ! out=$(timeout 240 nice -n 15 python3 "$ROLES/standards_auditor.py" "${args[@]}" 2>&1 | tail -1); then
  log "detector_failed" "$(jq -cn --arg e "$out" '{error:$e}')"; silent "detector failed (logged)"; exit 0
fi
if ! echo "$out" | jq -e . >/dev/null 2>&1; then
  log "detector_failed" "$(jq -cn --arg e "$out" '{error:$e}')"; silent "detector output unreadable (logged)"; exit 0
fi
dec=$(echo "$out" | jq -r .decision); reason=$(echo "$out" | jq -r .reason); payload=$(echo "$out" | jq -c .payload)
log "audit" "$(echo "$payload" | jq -c '{findings,recurring,closed,run_s}')"
if [ "$dec" = "wake" ]; then wake "$reason" "$payload"; else silent "$reason" "$payload"; fi
