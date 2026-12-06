#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/lean"
lake clean >&2
lake build >&2
exec lake env lean TYSignFree/VerifyAxioms.lean
