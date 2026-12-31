#!/usr/bin/env bash
# Run in a fresh build directory with pdfLaTeX, BibTeX, curl and unzip available.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
dest="${1:-$here/out}"
mkdir -p "$dest"
cd "$dest"
kit=icml2027.zip
curl -fsSL --retry 2 https://media.icml.cc/Conferences/ICML2027/styles/icml2027.zip -o "$kit"
echo "c0e73471172b87e63511fb402efa7aa705fe485942c206648d670304a63d8f31  $kit" | sha256sum -c -
unzip -oq "$kit" icml2027.sty icml2027.bst fancyhdr.sty algorithm.sty algorithmic.sty
export SOURCE_DATE_EPOCH=1798685400 FORCE_SOURCE_DATE=1 TZ=UTC
cp "$here/paper.tex" "$here/refs.bib" .
build() {
  local name="$1" source="$2"
  local options=(-no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error "-jobname=$name")
  pdflatex "${options[@]}" "$source" > "$name.pass1" || { tail -45 "$name.pass1"; return 1; }
  bibtex "$name" > "$name.biblog" || { cat "$name.biblog"; return 1; }
  pdflatex "${options[@]}" "$source" > "$name.pass2"
  pdflatex "${options[@]}" "$source" > "$name.pass3"
  if grep -q 'Label(s) may have changed' "$name.log"; then
    pdflatex "${options[@]}" "$source" > "$name.pass4"
  fi
  grep -A2 -E 'Warning|Overfull|Underfull|Missing character|Output written' "$name.log" || true
  grep 'Warning' "$name.biblog" || true
  sha256sum "$name.pdf"
}
build paper paper.tex
build anonymous '\def\BlindCopy{1}\input{paper.tex}'
