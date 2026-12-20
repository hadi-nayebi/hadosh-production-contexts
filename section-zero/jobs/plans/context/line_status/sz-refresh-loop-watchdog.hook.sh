#!/usr/bin/env bash
set -euo pipefail
source "$HATCH_HOOK_RUNTIME"
ENSURE="$HOME/workspace/goals/section-zero-polish-through-language-space/hidden_files/assets_line/refresh_loop_ensure.sh"
STATE="$HATCH_HOOK_STATE_DIR/restarts.log"
mkdir -p "$HATCH_HOOK_STATE_DIR"
OUT="$(bash "$ENSURE" 2>&1)" && RC=0 || RC=$?
OUT="$(printf '%s' "$OUT" | tr -cd '[:print:]' | tr '"' "'")"
log "ensure" "{\"rc\":$RC,\"out\":\"$OUT\"}"
if [ "$RC" -ne 0 ]; then
  wake "refresh loop ensure failed" "{\"out\":\"$OUT\"}"
  exit 0
fi
case "$OUT" in
  *recovered*)
    if [ "$HATCH_HOOK_DRY_RUN" != "1" ]; then
      echo "$(date +%s)" >> "$STATE"
      # keep last hour only
      NOW=$(date +%s); awk -v n="$NOW" '$1 > n-3600' "$STATE" > "$STATE.tmp" && mv "$STATE.tmp" "$STATE"
      COUNT=$(wc -l < "$STATE")
      if [ "$COUNT" -gt 2 ]; then
        wake "refresh loop flapping: $COUNT restarts in an hour" "{\"out\":\"$OUT\"}"
        exit 0
      fi
    fi
    silent "refresh loop recovered" "{\"out\":\"$OUT\"}"
    ;;
  *)
    silent "refresh loop healthy" "{\"out\":\"$OUT\"}"
    ;;
esac