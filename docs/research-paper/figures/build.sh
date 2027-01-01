#!/bin/bash
# Rebuilds every diagram as PDF, SVG and 300-dpi PNG
cd "$(dirname "$0")"
ls fig_*.tex | xargs -P4 -I{} sh -c 'f=$(basename {} .tex); pdflatex -interaction=nonstopmode $f.tex >/dev/null || { echo "FAIL $f"; grep -A3 "^!" $f.log | head -8; }; pdf2svg $f.pdf $f.svg; pdftoppm -r 300 -png -singlefile $f.pdf $f'
rm -f *.aux *.log
