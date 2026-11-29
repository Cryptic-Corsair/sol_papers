#!/bin/bash

set -euo pipefail

# 获取脚本所在目录（.zscripts）
# 使用 $0 获取脚本路径（与 build.sh 保持一致）
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

log_step_start() {
        local step_name="$1"
        echo "=========================================="
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Starting: $step_name"
        echo "=========================================="
        export STEP_START_TIME
        STEP_START_TIME=$(date +%s)
}

log_step_end() {
        local step_name="${1:-Unknown step}"
        local end_time
        end_time=$(date +%s)
        local duration=$((end_time - STEP_START_TIME))
        echo "=========================================="
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Completed: $step_name"
        echo "[LOG] Step: $step_name | Duration: ${duration}s"
        echo "=========================================="
        echo ""
}

start_mini_services() {
        local mini_services_dir="$PROJECT_DIR/mini-services"
        local started_count=0

        log_step_start "Starting mini-services"
        if [ ! -d "$mini_services_dir" ]; then
                echo "Mini-services directory not found, skipping..."
                log_step_end "Starting mini-services"
                return 0
        fi

        echo "Found mini-services directory, scanning for sub-services..."

        for service_dir in "$mini_services_dir"/*; do
                if [ ! -d "$service_dir" ]; then
                        continue
                fi

                local service_name
                service_name=$(basename "$service_dir")
                echo "Checking service: $service_name"

                if [ ! -f "$service_dir/package.json" ]; then
                        echo "[$service_name] No package.json found, skipping..."
                        continue
                fi

                if ! grep -q '"dev"' "$service_dir/package.json"; then
                        echo "[$service_name] No dev script found, skipping..."
                        continue
                fi

                echo "Starting $service_name in background..."
                (
                        cd "$service_dir"
                        echo "[$service_name] Installing dependencies..."
                        bun install
                        echo "[$service_name] Running bun run dev..."
                        exec bun run dev
                ) >"$PROJECT_DIR/.zscripts/mini-service-${service_name}.log" 2>&1 &

                local service_pid=$!
                echo "[$service_name] Started in background (PID: $service_pid)"
                echo "[$service_name] Log: $PROJECT_DIR/.zscripts/mini-service-${service_name}.log"
                disown "$service_pid" 2>/dev/null || true
                started_count=$((started_count + 1))
        done

        echo "Mini-services startup completed. Started $started_count service(s)."
        log_step_end "Starting mini-services"
}

wait_for_service() {
        local host="$1"
        local port="$2"
        local service_name="$3"
        local max_attempts="${4:-60}"
        local attempt=1

        echo "Waiting for $service_name to be ready on $host:$port..."

        while [ "$attempt" -le "$max_attempts" ]; do
                if curl -s --connect-timeout 2 --max-time 5 "http://$host:$port" >/dev/null 2>&1; then
                        echo "$service_name is ready!"
                        return 0
                fi

                echo "Attempt $attempt/$max_attempts: $service_name not ready yet, waiting..."
                sleep 1
                attempt=$((attempt + 1))
        done

        echo "ERROR: $service_name failed to start within $max_attempts seconds"
        return 1
}

cleanup() {
        if [ -n "${DEV_PID:-}" ] && kill -0 "$DEV_PID" >/dev/null 2>&1; then
                echo "Stopping Next.js dev server (PID: $DEV_PID)..."
                kill "$DEV_PID" >/dev/null 2>&1 || true
        fi
}

# The workstation must never die because a terminal went away: ignore the
# hangup signal. The disposition is inherited by bun/next/tee, so the whole
# tree survives terminal and session recycling.
trap '' HUP
trap cleanup EXIT INT TERM

cd "$PROJECT_DIR"

# Single-instance guard. Two supervisors watching the same port will
# pkill each other's server in a restart war until nothing stays up.
# If another live dev.sh supervisor exists, this invocation simply exits.
SUPERVISOR_LOCK="$PROJECT_DIR/.zscripts/supervisor.lock"
if [ -f "$SUPERVISOR_LOCK" ]; then
        LOCK_PID=$(cat "$SUPERVISOR_LOCK" 2>/dev/null || true)
        if [ -n "$LOCK_PID" ] && kill -0 "$LOCK_PID" 2>/dev/null; then
                echo "dev.sh supervisor already running (PID $LOCK_PID) - nothing to do."
                exit 0
        fi
        echo "Removing stale supervisor lock (PID ${LOCK_PID:-unknown})."
fi
echo $$ >"$SUPERVISOR_LOCK"

if ! command -v bun >/dev/null 2>&1; then
        echo "ERROR: bun is not installed or not in PATH"
        exit 1
fi

log_step_start "bun install"
echo "[BUN] Installing dependencies..."
bun install
log_step_end "bun install"

log_step_start "bun run db:push"
echo "[BUN] Setting up database..."
bun run db:push
log_step_end "bun run db:push"

log_step_start "Starting Next.js dev server"
echo "[BUN] Starting development server..."
bun run dev &
DEV_PID=$!
log_step_end "Starting Next.js dev server"

log_step_start "Waiting for Next.js dev server"
wait_for_service "localhost" "3000" "Next.js dev server"
log_step_end "Waiting for Next.js dev server"

log_step_start "Health check"
echo "[BUN] Performing health check..."
curl -fsS localhost:3000 >/dev/null
echo "[BUN] Health check passed"
log_step_end "Health check"

start_mini_services

echo "Next.js dev server is running in background (PID: $DEV_PID)."
echo "Use 'kill $DEV_PID' to stop it."
disown "$DEV_PID" 2>/dev/null || true
unset DEV_PID

# Self-healing supervisor: dev.sh stays alive for the whole session and
# revives the dev server if it ever crashes, is OOM-killed, or hangs.
# Checks run every 10 seconds and three consecutive failures (~30 seconds
# of downtime) trigger a restart, so a slow compile after a cold start is
# never mistaken for a dead server. The single-instance guard above makes
# sure exactly one supervisor exists, so this pkill can never hit another
# supervisor's server.
supervise() {
        local streak=0
        while true; do
                sleep 10
                if curl -fsS --max-time 8 -o /dev/null http://localhost:3000/ 2>/dev/null; then
                        streak=0
                        continue
                fi
                streak=$((streak + 1))
                echo "[$(date '+%F %T')] health check failed (streak $streak)" >>"$PROJECT_DIR/.zscripts/watchdog.log"
                if [ "$streak" -lt 3 ]; then
                        continue
                fi
                streak=0
                echo "[$(date '+%F %T')] dev server down - restarting it" >>"$PROJECT_DIR/.zscripts/watchdog.log"
                pkill -f "next dev -p 3000" 2>/dev/null || true
                pkill -f "next-server" 2>/dev/null || true
                sleep 2
                (bun run dev >>"$PROJECT_DIR/.zscripts/watchdog.log" 2>&1 &)
                echo "[$(date '+%F %T')] restart issued" >>"$PROJECT_DIR/.zscripts/watchdog.log"
        done
}

supervise
