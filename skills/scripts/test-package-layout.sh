#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PACKAGE_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

required_paths=(
  "SKILL.md"
  "RULES.md"
  "skills/SKILL.md"
  "skills/config/routing.json"
  "skills/scripts/master-route.sh"
  "skills/ops/scope-contract.md"
)

for relative_path in "${required_paths[@]}"; do
  if [[ ! -f "$PACKAGE_ROOT/$relative_path" ]]; then
    echo "FAIL: installable package is missing $relative_path" >&2
    exit 1
  fi
done

if ! grep -Eq '^name: reverse-skill$' "$PACKAGE_ROOT/SKILL.md"; then
  echo "FAIL: root SKILL.md does not expose name=reverse-skill" >&2
  exit 1
fi

if ! grep -Eq '\.\./RULES\.md' "$PACKAGE_ROOT/skills/SKILL.md"; then
  echo "FAIL: nested router lacks the root-policy integrity gate" >&2
  exit 1
fi

echo "PASS: repository root is a complete installable reverse-skill package"
