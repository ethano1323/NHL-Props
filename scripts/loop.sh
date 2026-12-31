#!/usr/bin/env bash
# Keeps the live job running all evening. GitHub skips most "every 30 minutes" schedules, so one run now loops until the last puck drop.
# Checks every 30 minutes, every 15 when a game starts within 90 minutes. Hands over to a fresh run after about 5 hours.
git config user.name "props-bot"; git config user.email "props-bot@users.noreply.github.com"
T0=$(date +%s); FAILS=0; H=$(date -u +%-H)
if [ "$EVENT" = "schedule" ] && [ "$H" -ge 9 ] && [ "$H" -lt 14 ]; then sleep $(( $(date -u -d "14:05" +%s) - T0 )); fi      # early start: wait for 8:05 AM CST
while true; do
  git pull -q --rebase --autostash || { git rebase --abort 2>/dev/null; git reset -q --hard origin/main; }
  if python scripts/fetch_box.py && python scripts/live.py; then FAILS=0
    git add data/site.json data/live_plays.json data/live_alerts.json data/athletes.json
    if git commit -q -m "live $(date -u +%FT%H:%M)"; then
      OK=0; for i in 1 2 3; do git pull -q --rebase --autostash && git push -q && OK=1 && break; sleep 5; done
      [ $OK = 1 ] || { echo "::error::could not save"; exit 1; }
    fi
  else FAILS=$((FAILS+1)); [ $FAILS -ge 3 ] && exit 1; sleep 120; continue; fi
  WAIT=$(python - <<'PY'
import json, datetime as d
g = json.load(open("data/site.json")).get("games_left") or []; n = d.datetime.now(d.timezone.utc)
m = min(((d.datetime.fromisoformat(x) - n).total_seconds() for x in g), default=None)
print(0 if m is None else 900 if m < 5400 else 1800)
PY
)
  H=$(date -u +%-H)
  if [ "$WAIT" = 0 ]; then echo "No games left today."; break; fi
  if [ "$H" -ge 5 ] && [ "$H" -lt 14 ]; then echo "Too early to loop."; break; fi
  if [ $(( $(date +%s) - T0 + WAIT )) -gt 19000 ]; then echo "Handing over to a fresh run."; gh workflow run live.yml || true; break; fi
  sleep "$WAIT"
done
