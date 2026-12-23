#!/bin/sh
set -ex
podman-remote build \
    --tag local-workflow-dispatcher:latest \
    https://github.com/lineageos-infra/fly-apps.git#$1:workflow-dispatcher
echo | nc -U /run/podman/auto-update.sock
