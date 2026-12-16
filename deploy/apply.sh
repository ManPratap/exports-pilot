#!/bin/sh
# Applies the manifests, then restarts the pods so config map changes actually
# reach them (pods only read the config map when they start).
set -eu
cd "$(dirname "$0")/k8s"
kubectl apply -f config.yaml
kubectl apply -f .
for d in exports-api exports-worker; do
  kubectl -n exports rollout restart "deployment/$d"
  kubectl -n exports rollout status "deployment/$d" --timeout=5m
done
