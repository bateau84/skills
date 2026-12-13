#!/usr/bin/env bash
# Stop the brainstorm companion server
# Usage: stop-server.sh <session_dir> [--remove]

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SESSION_DIR="${1:-}"
REMOVE_WORK="false"

if [[ -z "$SESSION_DIR" || $# -gt 2 || ( $# -eq 2 && "$2" != "--remove" ) ]]; then
  echo '{"error": "Usage: stop-server.sh <session_dir> [--remove]"}'
  exit 1
fi
[[ "${2:-}" == "--remove" ]] && REMOVE_WORK="true"

# Validate before touching PID/state files. Unknown legacy directories may be
# stopped, but their contents are never automatically treated as disposable.
node "$SCRIPT_DIR/session-workspace.cjs" inspect "$SESSION_DIR" >/dev/null || exit 1

STATE_DIR="${SESSION_DIR}/state"
PID_FILE="${STATE_DIR}/server.pid"
SERVER_ID_FILE="${STATE_DIR}/server-instance-id"

finish() {
  node "$SCRIPT_DIR/session-workspace.cjs" cleanup "$SESSION_DIR" "$REMOVE_WORK" "$1"
}

mark_stopped() {
  local reason="$1"
  [[ -d "$STATE_DIR" ]] || return 0
  rm -f "${STATE_DIR}/server-info"
  printf '{"reason":"%s","timestamp":%s}\n' "$reason" "$(date +%s)" > "${STATE_DIR}/server-stopped"
}

process_state() {
  local state
  state="$(node "$SCRIPT_DIR/session-workspace.cjs" process-state "$1" 2>/dev/null)" || state="unknown"
  case "$state" in
    running|stopped) printf '%s\n' "$state" ;;
    *) printf 'unknown\n' ;;
  esac
}

unknown_process_state() {
  echo '{"status":"failed","cleanup":"retained","error":"process state unknown; restore process inspection and retry; session and metadata retained"}'
  exit 1
}

read_expected_server_id() {
  [[ -f "$SERVER_ID_FILE" ]] || return 1
  local id
  id="$(tr -d '\r\n' < "$SERVER_ID_FILE" 2>/dev/null || true)"
  [[ "$id" =~ ^[A-Za-z0-9_-]{32,64}$ ]] || return 1
  printf '%s\n' "$id"
}

command_line_for_pid() {
  local pid="$1"
  if [[ -r "/proc/$pid/cmdline" ]]; then
    tr '\0' '\n' < "/proc/$pid/cmdline" 2>/dev/null || true
    return 0
  fi
  ps -ww -p "$pid" -o command= 2>/dev/null || ps -f -p "$pid" 2>/dev/null | sed '1d' || true
}

command_has_server_id() {
  local pid="$1"
  local expected="$2"
  local expected_arg="--brainstorm-server-id=$expected"
  if [[ -r "/proc/$pid/cmdline" ]]; then
    local arg
    while IFS= read -r -d '' arg || [[ -n "$arg" ]]; do
      [[ "$arg" == "$expected_arg" ]] && return 0
    done < "/proc/$pid/cmdline"
    return 1
  fi
  local command_line
  command_line="$(command_line_for_pid "$pid")"
  [[ -n "$command_line" ]] || return 1
  case " $command_line " in
    *" $expected_arg "*) return 0 ;;
    *) return 1 ;;
  esac
}

is_brainstorm_server() {
  local expected_id
  expected_id="$(read_expected_server_id)" || return 1
  command_has_server_id "$1" "$expected_id" || return 1
  return 0
}

if [[ -f "$PID_FILE" ]]; then
  pid=$(cat "$PID_FILE")
  if ! [[ "$pid" =~ ^[1-9][0-9]*$ ]]; then
    echo '{"status":"failed","cleanup":"retained","error":"invalid PID metadata; inspect the running session before cleanup"}'
    exit 1
  fi

  state="$(process_state "$pid")"
  [[ "$state" == "unknown" ]] && unknown_process_state
  if [[ "$state" == "stopped" ]]; then
    rm -f "$PID_FILE" "$SERVER_ID_FILE"
    mark_stopped "stale_pid"
    finish "stale_pid"
    exit $?
  fi
  if ! is_brainstorm_server "$pid"; then
    echo '{"status":"stale_pid","cleanup":"retained","reason":"PID belongs to an unverified running process"}'
    exit 0
  fi

  kill "$pid" 2>/dev/null || true

  for _ in {1..20}; do
    state="$(process_state "$pid")"
    [[ "$state" == "unknown" ]] && unknown_process_state
    if [[ "$state" == "stopped" ]]; then
      break
    fi
    sleep 0.1
  done

  if [[ "$state" == "running" ]] && is_brainstorm_server "$pid"; then
    kill -9 "$pid" 2>/dev/null || true
    sleep 0.1
  fi

  state="$(process_state "$pid")"
  [[ "$state" == "unknown" ]] && unknown_process_state
  if [[ "$state" == "running" ]]; then
    echo '{"status": "failed", "error": "process still running"}'
    exit 1
  fi

  rm -f "$PID_FILE" "$SERVER_ID_FILE"
  mark_stopped "stop-server.sh"
  finish "stopped"
else
  if [[ -f "${STATE_DIR}/server-info" ]]; then
    echo '{"status":"failed","cleanup":"retained","error":"PID missing for a possibly running session"}'
    exit 1
  fi
  finish "not_running"
fi
