#!/usr/bin/env bash
# Build a clean publication snapshot (method A of wispo/cleanup/PUBLISH.md) from one commit.
# Local only: it creates no repository, pushes nothing and changes nothing in this checkout.
#
#   bash wispo/integration/make_public_snapshot.sh [commit] [out-dir]
#
# Result in <out-dir>: fusionmind-public/ (the tree, no .git, no history),
# fusionmind-public-<short-sha>.tar.gz, FILES.txt (every path) and SHA256SUMS (of every file).
set -euo pipefail

commit="${1:-HEAD}"
out="${2:-/tmp/fusionmind-public-snapshot}"
sha="$(git rev-parse --short=7 "${commit}^{commit}")"
when="$(git log -1 --format=%cI "${commit}")"
tree="${out}/fusionmind-public"

if [ -e "${out}" ]; then
  echo "refusing to overwrite ${out}; remove it or pass another out-dir" >&2
  exit 1
fi
mkdir -p "${tree}"
git archive --format=tar "${commit}" | tar -x -C "${tree}"
cd "${tree}"

# 1. Not published: history (git archive carries none), archive/, agent config.
rm -rf archive .claude .agents

# 2. The jury-set poster contains organizer logos (wispo/cleanup/PUBLISH.md). Leave it out, keep the set consistent.
jury="wispo-materials/sanzhar/jury-set"
rm -f "${jury}/01-Poster-A0/FusionMind-A0-Poster.pdf"
grep -v '  01-Poster-A0/FusionMind-A0-Poster.pdf$' "${jury}/SHA256SUMS" > "${jury}/SHA256SUMS.new"
mv "${jury}/SHA256SUMS.new" "${jury}/SHA256SUMS"
cat > "${jury}/01-Poster-A0/NOT-INCLUDED.md" <<'NOTE'
# Poster not included

The jury-set poster PDF contains the event organizer's logos, so it is not part of the public snapshot.
The project's own poster is `wispo-materials/v4/poster/FusionMind-WISPO2026-poster-A0.pdf`.
`../SHA256SUMS` lists the remaining files of the set.
NOTE
python3 - <<'PY'
from pathlib import Path
p = Path("README.md")
s = p.read_text(encoding="utf-8")
link = (" · team jury set: [`wispo-materials/sanzhar/jury-set/01-Poster-A0/FusionMind-A0-Poster.pdf`]"
        "(wispo-materials/sanzhar/jury-set/01-Poster-A0/FusionMind-A0-Poster.pdf)")
assert s.count(link) == 1, "README poster link changed; update make_public_snapshot.sh"
p.write_text(s.replace(link, ""), encoding="utf-8")
PY

# 3. Checks: nothing excluded is left, no organizer file came back.
for path in archive .claude .agents "${jury}/01-Poster-A0/FusionMind-A0-Poster.pdf" \
  wispo-materials/v4/poster/src/assets/iss-organizer-logo.png \
  wispo-materials/v4/poster/src/assets/wispo-2026-event-logo.png \
  wispo-materials/v4/poster-brief/inputs/03-organizer; do
  if [ -e "${path}" ]; then echo "still present: ${path}" >&2; exit 1; fi
done
(cd "${jury}" && sha256sum -c --quiet SHA256SUMS)

# 4. Lists and a reproducible archive.
find . -type f | sed 's|^\./||' | LC_ALL=C sort > "${out}/FILES.txt"
LC_ALL=C sort -z < <(find . -type f -print0) | xargs -0 sha256sum | sed 's|  \./|  |' > "${out}/SHA256SUMS"
cd "${out}"
tar --sort=name --mtime="${when}" --owner=0 --group=0 --numeric-owner -cf - fusionmind-public \
  | gzip -n > "fusionmind-public-${sha}.tar.gz"
echo "snapshot of ${sha}: $(wc -l < FILES.txt) files, ${out}/fusionmind-public-${sha}.tar.gz"
