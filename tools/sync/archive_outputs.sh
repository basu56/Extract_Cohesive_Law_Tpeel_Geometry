#!/usr/bin/env bash
# archive_outputs.sh <job> <source-dir> [<source-dir> ...]
# Copies large run outputs from scratch to persistent storage and writes a manifest into the
# repository, so results stay traceable without committing large files.
# Set TSLID_ARCHIVE once (e.g. in ~/.bashrc) to a persistent location, e.g. a Depot path.
set -euo pipefail
JOB=${1:?job}; shift
ARCH=${TSLID_ARCHIVE:?set TSLID_ARCHIVE to a persistent storage path (Depot), not scratch}
DEST="$ARCH/$JOB"
MAN="results/inverse/$JOB/MANIFEST.tsv"
mkdir -p "$DEST" "$(dirname "$MAN")"
[ -f "$MAN" ] || printf "archived_path\tbytes\tsha256\tsource\tdate\tcommit\n" > "$MAN"
COMMIT=$(git rev-parse --short HEAD)
for SRC in "$@"; do
  rsync -a "$SRC" "$DEST/"
  base=$(basename "$SRC")
  find "$DEST/$base" -type f | sort | while read -r f; do
    printf "%s\t%s\t%s\t%s\t%s\t%s\n" "$f" "$(stat -c %s "$f")" \
      "$(sha256sum "$f" | cut -d' ' -f1)" "$SRC" "$(date -I)" "$COMMIT" >> "$MAN"
  done
done
echo "Archived to $DEST; manifest $MAN (commit it)."
