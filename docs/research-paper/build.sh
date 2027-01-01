#!/bin/bash
cd "$(dirname "$0")"; n=ECO-TRAP_Research_Paper
pdflatex -interaction=nonstopmode $n >/dev/null; bibtex $n | grep -iE "warn|error"; pdflatex -interaction=nonstopmode $n >/dev/null; pdflatex -interaction=nonstopmode $n >/dev/null
grep -E "^!|undefined|Overfull|multiply" $n.log | sort | uniq -c | head -40; pdfinfo $n.pdf | grep -E "Pages|Page size"
