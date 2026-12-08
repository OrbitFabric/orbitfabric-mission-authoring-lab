#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
export M1_CORE="$(cd "${1:?Core checkout}" && pwd)"
out="${2:?fresh evidence directory}"
mkdir "$out"
sha256sum -c m1/SHA256SUMS
python -m m1.contract verify "$M1_CORE" m1/artifact | tee "$out/contract-digest.txt"
python -m m1.contract generate "$M1_CORE" "$out/regenerated"
diff -qr m1/artifact "$out/regenerated"
python -m unittest discover -s tests -v 2>&1 | tee "$out/ma00-tests.txt"
python -m unittest discover -s m1/tests -v 2>&1 | tee "$out/m1-tests.txt"
python -m m1.evidence "$M1_CORE" m1/artifact "$out"
cmp m1/evidence/consumer-and-bindings.zip "$out/consumer-and-bindings.zip"
cmp m1/evidence/probe-reports.json "$out/probe-reports.json"
git diff --check
git rev-parse HEAD 'HEAD^{tree}' > "$out/revision.txt"
cp m1/{REVIEW.md,FORMAT.md,INVENTORY.md,MATRIX.md} "$out"
if [[ -n "${GITHUB_RUN_ID:-}" ]]; then
  {
    echo
    echo "## Checkout receipt"
    git show -s --format='Commit %H%n%nTree %T'
    echo
    echo "Qualification run $GITHUB_SERVER_URL/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID"
  } >> "$out/REVIEW.md"
fi
python -VV > "$out/python.txt"
python -m pip freeze > "$out/packages.txt"
(cd "$out" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS && sha256sum -c SHA256SUMS)
