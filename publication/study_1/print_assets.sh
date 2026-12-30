#!/bin/sh
# Extract the archived boards and card in the study directory with Poppler.
set -eu
mkdir -p print_assets
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git show 22c02ca:website/assets/downloads/gebaeudeplan-a3.pdf > "$tmp/board.pdf"
git show 22c02ca:website/assets/downloads/wertungsbogen-a3.pdf > "$tmp/scoring.pdf"
git show 22c02ca:website/assets/downloads/karten-a4-duplex-1mm.pdf > "$tmp/cards.pdf"
pdftocairo -singlefile -png -scale-to 1800 "$tmp/board.pdf" print_assets/board
pdftocairo -singlefile -png -scale-to 3200 "$tmp/scoring.pdf" print_assets/scoring
pdftocairo -singlefile -png -scale-to 3540 -x 882 -y 1244 -W 744 -H 1040 "$tmp/cards.pdf" print_assets/standard
