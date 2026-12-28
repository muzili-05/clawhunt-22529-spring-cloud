#!/usr/bin/env bash
# Requires jars built by Maven and frontend built by npm ci && npm run build.
set -euo pipefail
cd "$(dirname "$0")"
catalog_port="${CATALOG_PORT:-8081}"
booking_port="${BOOKING_PORT:-8082}"
gateway_port="${GATEWAY_PORT:-8080}"
web_port="${WEB_PORT:-5173}"
# Reject invalid, duplicate and already-listening loopback ports before starting any service.
# /dev/tcp is a Bash feature; it does not require nc or Python.
declare -A selected_ports=()
for variable in catalog_port booking_port gateway_port web_port; do
  raw="${!variable}"
  if [[ ! "$raw" =~ ^[0-9]{1,5}$ ]] || (( 10#$raw < 1 || 10#$raw > 65535 )); then
    echo "Invalid port for $variable: $raw (expected 1..65535)" >&2
    exit 2
  fi
  port=$((10#$raw))
  if [[ -n "${selected_ports[$port]:-}" ]]; then
    echo "Duplicate port: $variable and ${selected_ports[$port]} use $port" >&2
    exit 2
  fi
  selected_ports[$port]="$variable"
  printf -v "$variable" '%d' "$port"
done
for port in "${!selected_ports[@]}"; do
  if ( : >"/dev/tcp/127.0.0.1/$port" ) 2>/dev/null; then
    echo "Port $port already in use on 127.0.0.1; choose an unused port" >&2
    exit 2
  fi
done
logdir="${LOG_DIR:-./logs}"
mkdir -p "$logdir"
pids=()
cleanup() {
  if [ "${#pids[@]}" -gt 0 ]; then
    kill "${pids[@]}" 2>/dev/null || true
    wait "${pids[@]}" 2>/dev/null || true
  fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
wait_url(){
  local url=$1 service_pid=$2
  for ((i=0;i<90;i++)); do
    if ! kill -0 "$service_pid" 2>/dev/null; then
      echo "Spawned service exited before readiness: $url; see $logdir" >&2
      return 1
    fi
    if curl --noproxy '*' -fsS --max-time 2 "$url" >/dev/null 2>&1 && kill -0 "$service_pid" 2>/dev/null; then return 0; fi
    sleep 1
  done
  echo "Service did not become ready: $1; see $logdir" >&2
  return 1
}
if [ ! -d frontend/dist ] || [ ! -f frontend/node_modules/vite/bin/vite.js ]; then
  echo "Build the frontend first (npm ci and npm run build)" >&2; exit 1
fi
for module in catalog-service booking-service gateway-service; do
  if [ ! -f "$module/target/$module-1.0.0.jar" ]; then
    echo "Missing compiled $module JAR; run Maven package first" >&2; exit 1
  fi
done
SERVER_ADDRESS=127.0.0.1 SERVER_PORT="$catalog_port" java -jar catalog-service/target/catalog-service-1.0.0.jar >"$logdir/catalog.log" 2>&1 &
pids+=("$!")
wait_url "http://127.0.0.1:$catalog_port/actuator/health" "$!"
SERVER_ADDRESS=127.0.0.1 SERVER_PORT="$booking_port" CATALOG_URL="http://127.0.0.1:$catalog_port" java -jar booking-service/target/booking-service-1.0.0.jar >"$logdir/booking.log" 2>&1 &
pids+=("$!")
wait_url "http://127.0.0.1:$booking_port/actuator/health" "$!"
SERVER_ADDRESS=127.0.0.1 SERVER_PORT="$gateway_port" BOOKING_URL="http://127.0.0.1:$booking_port" java -jar gateway-service/target/gateway-service-1.0.0.jar >"$logdir/gateway.log" 2>&1 &
pids+=("$!")
wait_url "http://127.0.0.1:$gateway_port/api/equipment?date=2030-05-10" "$!"
(cd frontend; export GATEWAY_URL="http://127.0.0.1:$gateway_port"; exec node node_modules/vite/bin/vite.js preview --host 127.0.0.1 --port "$web_port" --strictPort) >"$logdir/web.log" 2>&1 &
pids+=("$!")
wait_url "http://127.0.0.1:$web_port/api/equipment?date=2030-05-10" "$!"
echo "Ready: web http://127.0.0.1:$web_port; gateway http://127.0.0.1:$gateway_port"
wait -n
