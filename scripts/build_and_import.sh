#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
IMAGE_TAG="${1:-iot-processor:v1}"
TAR_FILE="$(mktemp /tmp/iot-processor.XXXXXX.tar)"

cleanup() {
  rm -f "${TAR_FILE}"
}
trap cleanup EXIT

echo "[1/4] Build Docker image ${IMAGE_TAG} dari ${REPO_ROOT}/processor..."
docker build -t "${IMAGE_TAG}" "${REPO_ROOT}/processor"

echo "[2/4] Menyimpan arsip sementara ke ${TAR_FILE}..."
docker save "${IMAGE_TAG}" -o "${TAR_FILE}"

echo "[3/4] Mengimpor image ke containerd K3s..."
sudo k3s ctr images import "${TAR_FILE}"

echo "[4/4] Verifikasi image di K3s crictl (arsip sementara otomatis dihapus)..."
sudo k3s crictl images | grep -E "IMAGE|iot-processor|mosquitto|influxdb|grafana" || true
