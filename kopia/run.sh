#!/usr/bin/env bash
set -e

OPTIONS_FILE=/data/options.json

SERVER_USERNAME=$(jq --raw-output '.server_username // "kopia"' "$OPTIONS_FILE")
SERVER_PASSWORD=$(jq --raw-output '.server_password // ""' "$OPTIONS_FILE")
ENABLE_ACTIONS=$(jq --raw-output '.enable_actions // false' "$OPTIONS_FILE")

# Persistent directories inside the addon's data volume
mkdir -p /data/kopia/logs

# HA Ingress already handles authentication at the proxy layer.
# If no password is configured, run without HTTP basic auth (safe because the
# port is only reachable within the Docker network / via the HA Ingress proxy).
# If a password IS set, enable basic auth so the addon is also usable via the
# directly-mapped port (51515/tcp) without going through Ingress.
if [[ -n "$SERVER_PASSWORD" ]]; then
    echo "[Info] Starting Kopia server with HTTP basic auth on 0.0.0.0:51515 ..."
    AUTH_ARGS=(
        --server-username="${SERVER_USERNAME}"
        --server-password="${SERVER_PASSWORD}"
    )
else
    echo "[Info] Starting Kopia server without password (HA Ingress handles auth) on 0.0.0.0:51515 ..."
    AUTH_ARGS=(
        --without-password
        --allow-extremely-dangerous-unauthenticated-server-on-the-network
    )
fi

ACTIONS_FLAG="--no-enable-actions"
if [[ "$ENABLE_ACTIONS" == "true" ]]; then
    ACTIONS_FLAG="--enable-actions"
fi

exec kopia server start \
    --address=0.0.0.0:51515 \
    --config-file=/data/kopia/repository.config \
    --log-dir=/data/kopia/logs \
    --insecure \
    "${ACTIONS_FLAG}" \
    "${AUTH_ARGS[@]}"
