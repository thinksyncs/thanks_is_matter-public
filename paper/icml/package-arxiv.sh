#!/usr/bin/env bash
# Run from a clean checkout on Linux. Only the tar.gz is for the upload.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
dest="${1:-$here/out}"
mkdir -p "$dest"
cd "$dest"
if [ -n "$(ls -A)" ]; then echo "Output directory must be empty" >&2; exit 1; fi
export SOURCE_DATE_EPOCH=1798685400 FORCE_SOURCE_DATE=1 TZ=UTC
bash "$here/build.sh" "$PWD"
# All figures are in the source. Use the precomputed BibTeX bibliography and
# the four unmodified styles loaded locally from the verified author kit.
files=(paper.tex paper.bbl icml2027.sty fancyhdr.sty algorithm.sty algorithmic.sty)
archive=thanks-is-matter-arxiv.tar.gz
tar --format=ustar --mtime="@$SOURCE_DATE_EPOCH" --owner=0 --group=0 --numeric-owner --mode=644 -cf - "${files[@]}" | gzip -n -9 > "$archive"
tar -tzf "$archive"
mkdir verify
tar -xzf "$archive" -C verify
(
  cd verify
  for pass in 1 2 3; do
    pdflatex -halt-on-error -no-shell-escape -file-line-error -interaction=nonstopmode paper.tex > "pass-$pass" || { tail -40 "pass-$pass"; exit 1; }
  done
  pdftotext -layout paper.pdf paper.txt
)
pdftotext -layout paper.pdf paper.txt
pdftotext -layout anonymous.pdf anonymous.txt
pdfinfo paper.pdf
pdffonts paper.pdf
sha256sum "${files[@]}" paper.pdf refs.bib icml2027.bst anonymous.pdf "$archive" verify/paper.pdf | tee checksums
cmp paper.txt verify/paper.txt
if ! cmp -s paper.pdf verify/paper.pdf; then
  # Some pdfTeX versions incorporate the output directory into the PDF ID.
  for d in . verify; do
    pdftoppm -r 120 "$d/paper.pdf" | sha256sum > "$d/rendered.sha256"
  done
  cmp rendered.sha256 verify/rendered.sha256
fi
for log in paper.log verify/paper.log; do
  if grep -Ei 'Missing character|Overfull|undefined (references|citations)|LaTeX Warning: (Citation|Reference)|Warning:.*undefined|Label\(s\) may have changed|multiply defined|Rerun to get' "$log"; then exit 1; fi
done
if grep -E 'AUTHORERR|\?\?|Title Suppressed' paper.txt || grep -iE 'thinksyncs|Okutomi' anonymous.txt; then exit 1; fi
grep -qi 'McKenzie' paper.txt
grep -q 'Akira Okutomi' paper.txt
grep -q '10.54941/ahfe1008271' paper.bbl
echo 'Clean upload sources reproduce the preprint.'

# Build branch only. Export the two public release files and a visual proof.
if [[ "${GITHUB_REPOSITORY:-}" == "thinksyncs/thanks_is_matter-public" && "${GITHUB_REF_NAME:-}" == "build/arxiv-368e545" ]]; then
  cmp paper.pdf verify/paper.pdf
  pdftoppm -f 1 -l 1 -scale-to 960 -singlefile -jpeg paper.pdf first
  pdftoppm -f 6 -l 6 -scale-to 960 -singlefile -jpeg paper.pdf conclusion
  python3 - <<'PY'
import base64, pathlib, subprocess, tarfile
p=pathlib.Path
with tarfile.open("thanks-is-matter-arxiv.tar.gz") as t:
    assert sorted(t.getnames())==sorted("paper.tex paper.bbl icml2027.sty fancyhdr.sty algorithm.sty algorithmic.sty".split())
    for m in t:
        assert m.isfile() and t.extractfile(m).read()==p(m.name).read_bytes()
pages=p('paper.txt').read_text().strip().split('\f')
assert len(pages)==11
for n,word in [(1,'37,044'),(1,'185,220'),(1,'115,488'),(1,'8,898'),(6,'Speakers should be free'),(6,'McKenzie'),(6,'AI Use Disclosure'),(6,'independent critiques'),(7,'References'),(8,'Single-Message Experiments'),(9,'Audits with Explicit'),(10,'Earlier Model Experiments'),(11,'Proposed Human Evaluation')]:
    assert word in pages[n-1], (word,n)
text=subprocess.check_output(["pdftotext","-f","6","-l","6","-raw","paper.pdf","-"],text=True)
import re
disclosure=" ".join(re.sub(r"-\s*\n", "",text).split())
assert "The author conceived the research question and established the design requirements. ChatGPT and Codex assisted with formalization, implementation, experiments, analysis, and most of the manuscript drafting. Gemini and OpenAI models provided independent critiques. The author takes full responsibility for the manuscript." in disclosure, disclosure[-600:]
print("Checked upload, references, updated paragraphs and all 11 pages")
for file in ['paper.pdf','thanks-is-matter-arxiv.tar.gz','first.jpg','conclusion.jpg']:
    data=p(file).read_bytes()
    b=base64.b64encode(data).decode()
    print('PROOF-FILE',file,len(data),subprocess.check_output(['git','hash-object',file],text=True).strip())
    for i in range(0,len(b),2048):
        print('PROOF-BYTES',file,i,b[i:i+2048])
PY
fi
