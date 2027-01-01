# ECO-TRAP research paper

| File | Purpose |
|---|---|
| `ECO-TRAP_Research_Paper.pdf` | Final paper, 18 pages, A4, IEEE two-column layout |
| `ECO-TRAP_Research_Paper.docx` | Editable Word version with the same text, numbering and references |
| `ECO-TRAP_Research_Paper.tex`, `references.bib` | LaTeX source |
| `figures/` | Diagrams as `.tex` (TikZ), PDF, SVG and PNG; photo composites |
| `evidence/` | Photographs, video frames and repository screenshots |
| `backend_tests/` | Test script and recorded output for Table VIII |
| `Research_Validation_Report.md` | What was verified, what was not, and how |

## Before submitting

1. Add the remaining authors, college and e-mail addresses in the `\author` block. Only the name credited in the repository is there now. If there is more than one author, change "The author thanks" in the Acknowledgement.
2. Read sections 2, 3 and 6 of the validation report.
3. Check the page limit and the rules on AI assistance of the chosen journal or conference, and disclose its use where required.

## Compile

Needs TeX Live with IEEEtran, TikZ and pgfplots.

```bash
./build.sh
```

On Overleaf, upload the folder, set the main file to `ECO-TRAP_Research_Paper.tex` and use pdfLaTeX.

Rebuild the diagrams after editing a `.tex` file in `figures/`:

```bash
bash figures/build.sh
```

Recreate the Word file from the LaTeX source. This overwrites edits made in Word. Needs pandoc and python-docx, and `build.sh` must have run first:

```bash
python3 tools/build_docx.py
```

The Word file was checked in LibreOffice, where it also has 18 pages. Microsoft Word may break pages slightly differently. The PDF is the version to submit.
