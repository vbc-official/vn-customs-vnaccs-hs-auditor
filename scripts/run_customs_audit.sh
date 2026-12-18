#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
INPUT_FILE="${1:-${REPO_ROOT}/templates/sample-import-shipment.json}"

if [ ! -f "${INPUT_FILE}" ]; then
  echo "Loi: Khong tim thay file ho so '${INPUT_FILE}'." >&2
  exit 1
fi

PYTHON_BIN="${PYTHON_BIN:-python3}"
if ! command -v "${PYTHON_BIN}" >/dev/null 2>&1; then
  PYTHON_BIN="python"
fi

echo "==> [1/2] Doi soat chung tu VNACCS/VCIS..."
"${PYTHON_BIN}" "${SCRIPT_DIR}/customs_doc_reconciler.py" --input "${INPUT_FILE}"

echo ""
echo "==> [2/2] Kiem tra hop le C/O..."
node "${SCRIPT_DIR}/co_validity_checker.js" "${INPUT_FILE}"
