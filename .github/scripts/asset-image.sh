#!/usr/bin/env bash
# Copyright 2026 Shailesh Arora. See platforms/asset/LICENSE.
# Publish a version once. A workflow-only correction may verify that same version.
set -euo pipefail

fail() { echo "::error::$1" >&2; exit 1; }
image=${IMAGE:?}
log=$(mktemp)
trap 'rm -f "$log"' EXIT

# Keep registry diagnostics bounded and avoid including credentials or signed URLs.
diagnose() {
  local detail="unexpected Docker error"
  if grep -Eiq 'denied|unauthorized|forbidden|403|401' "$log"; then
    detail="registry denied access"
  elif grep -Eiq 'too many requests|429' "$log"; then
    detail="registry rate limit"
  elif grep -Eiq 'timeout|deadline exceeded|connection reset|unexpected EOF' "$log"; then
    detail="transport interrupted"
  elif grep -Eiq 'quota|size limit|too large' "$log"; then
    detail="registry size or quota limit"
  fi
  fail "$1 failed for $image ($detail)"
}

publish() {
  # Only an explicit missing manifest permits a new push. Preserve every existing tag.
  if docker pull "$image" > "$log" 2>&1; then
    echo "Tag exists. Verifying its metadata without pushing."
    return
  fi
  if grep -Eiq 'denied|unauthorized|forbidden|403|401' "$log" ||
     ! grep -Eiq 'manifest[_ ]unknown|no such manifest|name[_ ]unknown|ghcr.io/shai-ar/asset:[^ ]+: not found' "$log"; then
    diagnose "Container lookup"
  fi
  docker push "$image" > "$log" 2>&1 || diagnose "Container upload"
  docker pull "$image" > "$log" 2>&1 || diagnose "Registry readback"
}

publish
revision=$(docker image inspect --format '{{index .Config.Labels "org.opencontainers.image.revision"}}' "$image")
version=$(docker image inspect --format '{{index .Config.Labels "org.opencontainers.image.version"}}' "$image")
[[ "$revision" =~ ^[0-9a-f]{40}$ && "$version" == "$VERSION" ]] || fail "Image labels do not match the release"
git merge-base --is-ancestor "$revision" "$GITHUB_SHA" || fail "Image revision is outside the release history"
expected=$(git rev-parse "$GITHUB_SHA:platforms/asset")
actual=$(git rev-parse "$revision:platforms/asset")
[[ "$actual" == "$expected" ]] || fail "Existing image belongs to a different source tree"
digest=$(docker image inspect --format '{{index .RepoDigests 0}}' "$image")
[[ "$digest" =~ ^ghcr\.io/shai-ar/asset@sha256:[0-9a-f]{64}$ ]] || fail "Expected an ASSET image digest"
docker run --init --rm --network none --shm-size=512m "$digest" demo
docker run --init --rm --network none --shm-size=512m "$digest" security demo
echo "::notice::Verified $digest from $revision"
printf '%s\n' "$digest" >> "$GITHUB_STEP_SUMMARY"
