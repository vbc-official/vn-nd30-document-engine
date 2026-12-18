#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
PYTHON_BIN="${PYTHON_BIN:-python3}"

usage() {
  cat <<'EOF'
Usage:
  run_nd30.sh build -i <spec.json> -o <out.docx>
  run_nd30.sh audit <file.docx>
  run_nd30.sh spec [-i <spec.json>]
  run_nd30.sh html -i <spec.json> -o <out.html>
EOF
}

if [[ $# -lt 1 ]]; then
  usage
  exit 1
fi

CMD="$1"
shift

case "$CMD" in
  build)
    exec "$PYTHON_BIN" "${SCRIPT_DIR}/build_nd30_docx.py" "$@"
    ;;
  audit)
    exec "$PYTHON_BIN" "${SCRIPT_DIR}/audit_nd30_docx.py" "$@"
    ;;
  spec)
    exec node "${SCRIPT_DIR}/nd30_spec_check.ts" "$@"
    ;;
  html)
    exec node "${SCRIPT_DIR}/nd30_html_export.js" "$@"
    ;;
  *)
    echo "[ERROR] Unknown command: $CMD" >&2
    usage
    exit 1
    ;;
esac
