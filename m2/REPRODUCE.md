# Independent Linux / NewMac reproduction

Use the exact final commit and tree in the Draft PR receipt. Its final push triggers three workflows. The M2 Actions artifact contains m2-review.tar.gz, its SHA-256 and the M2 logs. Inside the archive, revision.txt identifies the tested checkout and SHA256SUMS covers each retained file, including the M1 evidence and manifest.

## Disposable reproduction from Debian 12

Prerequisites are Docker, GitHub/Python package network access, and a fresh output directory. The container uses its own Python environment and existing nobody account. The host needs no account, package, permission or evidence-directory changes. Set FINAL_HEAD and FINAL_TREE to the full identifiers from the review receipt. The container runs actual Core, all three suites, the Golden CLI and the OS test. Store the resulting archive in a new directory.

```bash
mkdir m2-independent && cd m2-independent
export FINAL_HEAD='REPLACE_WITH_EXACT_REVIEWED_SHA'
export FINAL_TREE='REPLACE_WITH_EXACT_REVIEWED_TREE'
docker run --rm -e FINAL_HEAD -e FINAL_TREE python:3.12-bookworm bash -ceu '
  cd /tmp
  git clone -q --branch research/m2-mission-authoring-gateway https://github.com/OrbitFabric/orbitfabric-mission-authoring-lab.git lab
  git -C lab checkout -q --detach "$FINAL_HEAD"
  test "$(git -C lab rev-parse HEAD)" = "$FINAL_HEAD"
  test "$(git -C lab rev-parse "HEAD^{tree}")" = "$FINAL_TREE"
  git clone -q https://github.com/OrbitFabric/orbitfabric.git core
  git -C core checkout -q --detach 8037759580f251714b3d0ddd9b5ed7058e161d3c
  cd lab
  python -m pip install -c m1/requirements.txt /tmp/core >&2
  bash m2/qualify.sh /tmp/core /tmp/m2-review >&2
  cat /tmp/m2-review.tar.gz
' > m2-review.tar.gz
tar -xzf m2-review.tar.gz
(cd m2-review && sha256sum --quiet -c SHA256SUMS)
cat m2-review/revision.txt m2-review/principals.json
```

On an already provisioned disposable Linux runner, run the same bash m2/qualify.sh command after installing the pinned checkout in a dedicated Python 3.12 environment. The full qualification uses an existing nobody principal and either container root or noninteractive sudo on the disposable runner. For a single unprivileged user, `python -m m2.journey /absolute/fresh/output` exercises the full CLI journey independently of the separate-principal test.

Each execution generates fresh session IDs. Candidate/review event hashes therefore vary across sessions. Verify relative paths, YAML digests, Core and Contract identity, diagnostic codes, dispositions, permission errno, interruption outcomes, source revision and archive manifest for that run. Dependencies controlling the Contract are pinned in m1/requirements.txt. Each archive records the complete installed inventory, Python and kernel versions. The Docker base tag and transitive package repository are not immutable images. Linux CI is the executed independent environment. The Docker command is provided for REGIA reproduction on NewMac.
