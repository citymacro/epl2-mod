#!/bin/sh
# Rebuild the final menu and peaking runtime against the pinned E081 patch base.
set -eu
if [ "$#" -ne 3 ]; then
    echo "Usage: sh build-source.sh STOCK.BIN /path/to/mn10300-elf-gcc NEW_OUTPUT_DIRECTORY" >&2
    exit 2
fi
repo_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
stage_dir=$(mktemp -d)
trap 'rm -f "$stage_dir/base.bin"; rmdir "$stage_dir"' EXIT
python3 "$repo_dir/apply_patch.py" --base-only "$1" "$stage_dir/base.bin"
python3 "$repo_dir/src/build-peaking-menu.py" "$2" "$stage_dir/base.bin" "$3" \
    --super-test --both-layouts --trace-sampling --ram-frame-source --state-log \
    --preview-offset80 --display-power-guard --responsive-field --aspect-banks \
    --cached-filter-rows --camera-field --short-runs --yc422-luma --follow-field \
    --rolling-filter --chinese-label --smooth-refresh --usability --interaction-fix --menu-fit \
    --compact-label --peaking-colors --refresh-ms 33 --indexed-ink --rate-log
