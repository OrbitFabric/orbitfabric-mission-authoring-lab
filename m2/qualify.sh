#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
export M1_CORE="$(realpath "${1:?pinned Core checkout}")"
out="$(realpath -m "${2:?fresh output directory}")"
mkdir -m 700 "$out"
git rev-parse HEAD 'HEAD^{tree}' > "$out/revision.txt"
python -VV > "$out/python.txt"
uname -srvmo > "$out/kernel.txt"
python -m pip freeze > "$out/packages.txt"
bash m1/qualify.sh "$M1_CORE" "$out/m1" > "$out/regression.log" 2>&1
python -m unittest discover -s m2/tests -v 2>&1 | tee "$out/m2-tests.txt"
python -m m2.journey "$out/journey" | tee "$out/golden.log"
python -m m2.principals "$out/principals.json"
(
    cd "$out"
    find . -type f ! -path ./SHA256SUMS -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > SHA256SUMS
    sha256sum --quiet -c SHA256SUMS
)
tar -C "$(dirname "$out")" -czf "$out.tar.gz" "$(basename "$out")"
(cd "$(dirname "$out")" && sha256sum "$(basename "$out").tar.gz") | tee "$out.tar.gz.sha256"
