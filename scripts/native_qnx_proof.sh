#!/usr/bin/env bash
# Run AFTER SDP 8.0 is installed and QNX target/QEMU is up.
# Usage (WSL Ubuntu):
#   source ~/qnx800/qnxsdp-env.sh
#   bash scripts/native_qnx_proof.sh
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT_DIR="$ROOT/docs/native-test-results"
QNX_DIR="$ROOT/qnx"
STAMP="$(date -Iseconds)"

mkdir -p "$OUT_DIR" "$QNX_DIR/out"

{
  echo "SentinelRT native proof capture — $STAMP"
  echo "host=$(hostname)"
  uname -a
  echo "QNX_HOST=${QNX_HOST:-}"
  echo "QNX_TARGET=${QNX_TARGET:-}"
  command -v qcc
  qcc -V 2>&1 | head -n 20
} | tee "$OUT_DIR/compiler-version.txt"

{
  echo "=== environment ==="
  date -Iseconds
  echo "WSL/Ubuntu:"
  lsb_release -a 2>/dev/null || true
  echo "qcc: $(command -v qcc)"
  echo "QNX_HOST=$QNX_HOST"
  echo "QNX_TARGET=$QNX_TARGET"
  command -v qemu-system-x86_64 && qemu-system-x86_64 --version | head -n 1 || echo "qemu: MISSING"
} | tee "$OUT_DIR/environment.txt"

cd "$QNX_DIR"
make check-env 2>&1 | tee "$OUT_DIR/compiler-output.log"
make clean
make qnx 2>&1 | tee "$OUT_DIR/build.log"
make client 2>&1 | tee -a "$OUT_DIR/build.log"
file out/sentinel_rt_qnx out/sentinel_rt_client | tee -a "$OUT_DIR/build.log"

echo "Binaries ready under $QNX_DIR/out/"
echo "Deploy to QNX target, then capture:"
echo "  - native-engine.log"
echo "  - native-client.log"
echo "  - native-fault-tests.log"
echo "  - native-benchmark.csv"
echo "Update $OUT_DIR/proof-summary.md with real NATIVE_QNX evidence only."
