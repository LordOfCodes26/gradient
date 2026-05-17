#!/bin/bash
# Pre-build images for trainer nodes (run on Linux GPU host with Docker).
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

export DOCKER_BUILDKIT="${DOCKER_BUILDKIT:-1}"

echo "Building trainer-downloader..."
docker build -t trainer-downloader:latest -f dockerfiles/trainer-downloader.dockerfile .

echo "Building standalone-text-trainer (may take 30+ minutes)..."
docker build -t standalone-text-trainer:latest -f dockerfiles/standalone-text-trainer.dockerfile .

echo "Building hf-uploader..."
docker build -t hf-uploader:latest -f dockerfiles/hf-uploader.dockerfile .

echo "Done. Images:"
docker images --format 'table {{.Repository}}\t{{.Tag}}\t{{.Size}}' \
  | grep -E 'trainer-downloader|standalone-text-trainer|hf-uploader' || true
