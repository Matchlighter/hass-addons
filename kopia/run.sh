#!/usr/bin/env bash
set -e

OPTIONS_FILE=/data/options.json

SERVER_USERNAME=$(jq --raw-output '.server_username // "kopia"' "$OPTIONS_FILE")
SERVER_PASSWORD=$(jq --raw-output '.server_password // ""' "$OPTIONS_FILE")
REPO_PASSWORD=$(jq --raw-output '.repository_password // ""' "$OPTIONS_FILE")
ENABLE_ACTIONS=$(jq --raw-output '.enable_actions // false' "$OPTIONS_FILE")

# Persistent directories inside the addon's data volume
mkdir -p /data/kopia/logs

echo "[Info] Starting Kopia server on 127.0.0.1:51516 ..."

export KOPIA_PASSWORD="$REPO_PASSWORD"

AUTH_ARGS=(
    --server-username="${SERVER_USERNAME}"
    --server-password="${SERVER_PASSWORD}"
)
ACTIONS_FLAG="--no-enable-actions"
if [[ "$ENABLE_ACTIONS" == "true" ]]; then
    ACTIONS_FLAG="--enable-actions"
fi

# Start Kopia server on localhost (only) on port 51516
kopia server start \
    --address=0.0.0.0:51515 \
    --config-file=/data/kopia/repository.config \
    --log-dir=/data/kopia/logs \
    --insecure \
    "${ACTIONS_FLAG}" \
    "${AUTH_ARGS[@]}" \
    &

KOPIA_PID=$!
echo "[Info] Kopia server PID: $KOPIA_PID"

# Wait for Kopia to be ready
sleep 2

# TODO This doesn't actually work due to kopia sending assets as absolute paths
echo "[Info] Starting HTTP basic auth proxy on 0.0.0.0:51516 -> 127.0.0.1:51515"

# Start the auth proxy on port 51516
python3 /auth-proxy.py \
    --listen-port 51516 \
    --target-host 127.0.0.1 \
    --target-port 51515 \
    --username "${SERVER_USERNAME}" \
    --password "${SERVER_PASSWORD}"

# Keep the container alive if proxy exits
wait
