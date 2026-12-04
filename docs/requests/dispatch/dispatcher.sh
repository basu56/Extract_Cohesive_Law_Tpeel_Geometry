#!/usr/bin/env bash
# dispatcher.sh — the Negishi side of the automated loop (D42).
# Every INTERVAL seconds:
#   1. fast-forward the main clone to GitHub main (skipped while a maintenance request runs or the
#      clone is dirty);
#   2. start each new entry of docs/requests/QUEUE.tsv (written only from the user's machine);
#   3. resume each job whose WAITING.json lists SLURM jobs that have all finished.
# Agents run headless (claude -p) in their own worktree; at most MAXJOBS at a time.
# Usage: dispatcher.sh [--once] [--dry-run]      (run in tmux on one login node, or from scrontab)
set -uo pipefail
REPO=${TSLID_REPO:-/scratch/negishi/basu56/Extract_Cohesive_Law_Tpeel_Geometry}
STATE=${TSLID_DISPATCH_STATE:-$HOME/.tslid_dispatch}
INTERVAL=${TSLID_DISPATCH_INTERVAL:-300}
MAXJOBS=${TSLID_DISPATCH_MAX:-2}
CLAUDE=${TSLID_CLAUDE:-claude}
FLAGS=${TSLID_CLAUDE_FLAGS:-}            # set by R4 after testing headless permissions
ONCE=0; DRY=0
for a in "$@"; do case $a in --once) ONCE=1;; --dry-run) DRY=1;; esac; done
mkdir -p "$STATE/logs"; touch "$STATE/done"
log(){ echo "$(date '+%F %T') $*" | tee -a "$STATE/dispatcher.log"; }
done_has(){ grep -qxF "$1" "$STATE/done"; }
mark(){ echo "$1" >> "$STATE/done"; }
alive(){ [ -f "$STATE/run.$1" ] && kill -0 "$(cat "$STATE/run.$1")" 2>/dev/null; }
n_alive(){ local n=0 f; for f in "$STATE"/run.*; do [ -e "$f" ] || continue
             if kill -0 "$(cat "$f")" 2>/dev/null; then n=$((n+1)); else rm -f "$f"; fi; done; echo $n; }

sync_main(){
  alive maint && { log "maintenance request running; main clone untouched"; return 1; }
  cd "$REPO" || return 1
  [ -n "$(git status --porcelain)" ] && { log "main clone dirty; not syncing"; return 1; }
  git fetch -q origin || { log "git fetch failed"; return 1; }
  git checkout -q main && git merge -q --ff-only origin/main || { log "main cannot fast-forward"; return 1; }
}

worktree(){ # job -> prints path
  local job=$1 wt; wt=$(dirname "$REPO")/tslid-$job
  if [ ! -d "$wt" ]; then
    if git -C "$REPO" ls-remote --exit-code --heads origin "$job" >/dev/null 2>&1; then
      git -C "$REPO" worktree add -q "$wt" -b "$job" --track "origin/$job" >&2
    else
      git -C "$REPO" worktree add -q "$wt" -b "$job" origin/main >&2
    fi
  fi
  git -C "$wt" pull -q --ff-only origin "$job" 2>/dev/null || true
  echo "$wt"
}

launch(){ # key slot dir prompt
  local key=$1 slot=$2 dir=$3 prompt=$4
  if [ $DRY = 1 ]; then log "DRY: would run in $dir: $prompt"; return; fi
  ( cd "$dir" && setsid nohup $CLAUDE -p "$prompt" $FLAGS > "$STATE/logs/$key.log" 2>&1 & echo $! > "$STATE/run.$slot" )
  mark "$key"; log "started $key in $dir (log $STATE/logs/$key.log)"
}

queue(){
  local q="$REPO/docs/requests/QUEUE.tsv"; [ -f "$q" ] || return
  while IFS=$'\t' read -r id kind job req dec; do
    [[ -z "$id" || "$id" == \#* || "$id" == id ]] && continue
    done_has "queue:$id" && continue
    [ -f "$REPO/$req" ] || { log "queue $id: $req not on main; skipped"; continue; }
    [ "$(n_alive)" -ge "$MAXJOBS" ] && { log "queue $id waits: $MAXJOBS agents running"; return; }
    case $kind in
      maint)
        alive maint && continue
        launch "queue:$id" maint "$REPO" "Maintenance request (D42): execute $req exactly as written, directly on main in this main clone (not /run-task). Commit, push and tag as it says, report, and stop." ;;
      start)
        alive "$job" && continue
        launch "queue:$id" "$job" "$(worktree "$job")" "/run-task $req" ;;
      decision)
        alive "$job" && continue
        [ -f "$REPO/$dec" ] || { log "queue $id: decision file $dec missing; skipped"; continue; }
        launch "queue:$id" "$job" "$(worktree "$job")" "The user's decision on your pending approval request is in $dec (read it from origin/main). Record it as the decision file says, then continue the request: /run-task $req" ;;
      *) log "queue $id: unknown kind $kind; skipped" ;;
    esac
  done < "$q"
}

resume_waiting(){
  local w job req ids key st
  for w in $(dirname "$REPO")/tslid-*/results/*/*/WAITING.json $(dirname "$REPO")/tslid-*/results/*/WAITING.json; do
    [ -f "$w" ] || continue
    job=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["job"])' "$w")
    req=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["request"])' "$w")
    ids=$(python3 -c 'import json,sys;print(",".join(map(str,json.load(open(sys.argv[1]))["slurm"])))' "$w")
    key="wait:$job:$ids"; done_has "$key" && continue
    alive "$job" && continue
    st=$(sacct -X -n -j "$ids" --format=State 2>/dev/null | tr -d ' ' | grep -vE '^(COMPLETED|FAILED|CANCELLED.*|TIMEOUT|OUT_OF_MEMORY|NODE_FAIL|PREEMPTED|BOOT_FAIL|DEADLINE)$' | head -1)
    [ -n "$st" ] && continue                       # something still pending or running
    [ "$(n_alive)" -ge "$MAXJOBS" ] && return
    launch "$key" "$job" "$(dirname "$REPO")/tslid-$job" "SLURM jobs $ids have finished. Resume: /run-task $req"
  done
}

log "dispatcher start (repo $REPO, every ${INTERVAL}s, max $MAXJOBS agents, dry=$DRY)"
while true; do
  sync_main && queue
  resume_waiting
  [ $ONCE = 1 ] && break
  sleep "$INTERVAL"
done
