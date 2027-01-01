"""Builds ECO-TRAP_Research_Paper.docx from the LaTeX source.
Run ./build.sh first: numbering is taken from the .aux and .bbl files, so the
Word version carries the same figure, table, section and citation numbers.
Needs pandoc and python-docx."""
import copy, os, re, subprocess, tempfile
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as A, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from docx.shared import Cm, Pt, RGBColor

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
N = 'ECO-TRAP_Research_Paper'
tex, aux, bbl = (open(f'{N}.{e}', encoding='utf8').read() for e in ('tex', 'aux', 'bbl'))
ref = dict(re.findall(r'\\newlabel\{([^}]+)\}\{\{([^}]*)\}', aux))
cite = dict(re.findall(r'\\bibcite\{([^}]+)\}\{(\d+)\}', aux))
SHIFT = {'fig:arch': 2, 'tab:hw': 3, 'fig:seq': 2, 'fig:flow': 6, 'fig:scan': 8, 'tab:db': 2}   # float label -> paragraphs to move (positive = later)
ROM = 'I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII'.split()

pre, body = tex.split(r'\maketitle', 1)
title = re.search(r'\\title\{(.*?)\}\n', pre).group(1)
name = re.search(r'IEEEauthorblockN\{(.*?)\}', pre).group(1)
affil = [x.strip() for x in re.search(r'IEEEauthorblockA\{(.*?)\}\}', pre, re.S).group(1).split(r'\\')]
body = body.split(r'\bibliographystyle')[0]
body = re.sub(r'\\thispagestyle\{\w+\}|\\pagestyle\{\w+\}|\\setlength\{\\tabcolsep\}\{[^}]*\}|\\centering|\\footnotesize', '', body)
body = re.sub(r'\\cite\{([^}]+)\}', lambda m: ', '.join(f'[{cite[k.strip()]}]' for k in m.group(1).split(',')), body)
M = lambda s, t='': f'\n\nZZ{s}ZZ {t}\n\n'
refs = lambda s: re.sub(r'\\ref\{([^}]+)\}', lambda m: ref[m.group(1)], s)

def arg(s, i):                       # balanced {...} starting at s[i]
    d = 0
    for j in range(i, len(s)):
        d += (s[j] == '{') - (s[j] == '}')
        if d == 0: return s[i + 1:j], j + 1

def flt(m):
    kind, wide, t = m.group(1), m.group(2), m.group(3)
    c = arg(t, t.index(r'\caption') + 8)[0]; lab = re.search(r'\\label\{([^}]+)\}', t).group(1)
    o = M('WIDE', lab) if wide else ''
    if kind == 'figure':
        w, f = re.search(r'includegraphics\[width=([\d.]*)\\\w+\]\{([^}]+)\}', t).groups()
        o += M('IMG', f'{w or 1}|{f.replace(".pdf", ".png").replace("_", "@@")}') + M('FIGCAP', f'Fig.~{ref[lab]}. {c}')
    else:
        tab = re.search(r'\\begin\{tabular\}.*?\\end\{tabular\}', t, re.S).group(0)
        k = tab.index('{', tab.index('}')); spec, e = arg(tab, k)
        spec = re.sub(r'@\{[^}]*\}', '', spec); cols = re.findall(r'L\{([\d.]+)cm\}|([lcr])', spec)
        cols = [(float(a) if a else {'r': 1.15, 'c': 1.1, 'l': 2.6}[b], b) for a, b in cols]
        if spec.startswith('lL'): cols[0] = (1.1, 'l')
        meta = ';'.join(f'{a}:{b or "l"}' for a, b in cols)
        tab = r'\begin{tabular}{' + 'l' * len(cols) + '}' + tab[e:]
        o += M('TABNO', f'TABLE {ref[lab]}') + M('TABCAP', c) + M('TAB', meta) + tab
    return o + (M('NARROW') if wide else '\n\n')
body = re.sub(r'\\begin\{(figure|table)(\*?)\}(?:\[[^\]]*\])?(.*?)\\end\{\1\*?\}', flt, body, flags=re.S)

def lst(m):
    o = m.group(1); c = arg(o, o.index('caption=') + 8)[0]; n = ref[re.search(r'label=\{([^}]+)\}', o).group(1)]
    return M('LSTCAP', f'Listing {n}. {c}') + '\\begin{verbatim}' + m.group(2) + '\\end{verbatim}\n'
body = re.sub(r'\\begin\{lstlisting\}\[(.*?)\]\n(.*?)\\end\{lstlisting\}', lst, body, flags=re.S)

eq = [0]
def equ(m):
    eq[0] += 1
    return M('EQ', '$' + re.sub(r'\\label\{[^}]*\}', '', m.group(1)).replace('\n', ' ').strip().replace('~', r'\ ') + f'$ ZZT({eq[0]})')
body = re.sub(r'\\begin\{equation\}(.*?)\\end\{equation\}', equ, body, flags=re.S)
body = refs(body)
# simple symbols become ordinary text, so they stay editable and need no equation font
def sym(m):
    t = re.sub(r'T_\{\\mathrm\{(\w+)\}\}', r'\\emph{T}\\textsubscript{\1}', m.group(1))
    for a, b in ((r'\approx', '≈'), (r'\geq', '≥'), (r'\leq', '≤'), (r'\pm', '±'), (r'\qquad', '\u2003\u2003'), (r'\,', '\u2009'), (r'\ ', '\u00a0'), (r'\mathrm{s}', 's')):
        t = t.replace(a, b)
    return t
body = re.sub(r'\$((?:T_|\\pm)[^$\n]*)\$', sym, body)
body = re.sub(r'\\begin\{abstract\}(.*?)\\end\{abstract\}', lambda m: M('ABS', r'\emph{Abstract}---' + m.group(1).strip()), body, flags=re.S)
body = re.sub(r'\\begin\{IEEEkeywords\}(.*?)\\end\{IEEEkeywords\}', lambda m: M('ABS', r'\emph{Index Terms}---' + m.group(1).strip()) + M('BODY'), body, flags=re.S)
cnt = [0, 0, 0]
def head(m):
    k, star, t = m.groups()
    if star: return M('H1', t)
    i = {'': 0, 'sub': 1, 'subsub': 2}[k]; cnt[i] += 1; cnt[i + 1:] = [0] * (2 - i)
    if i == 0: return M('H1', f'{ROM[cnt[0]-1]}. {t}')
    if i == 1: return M('H2', f'{chr(64+cnt[1])}. {t}')
    return f'\n\n\\emph{{{cnt[2]}) {t}:}} '
body = re.sub(r'\\((?:sub){0,2})section(\*?)\{([^}]*)\}(?:\\label\{[^}]*\})?\n*', head, body)

items = []
b = re.sub(r'(?s)^.*?(?=\\bibitem)', '', bbl).split(r'\end{thebibliography}')[0]
for it in re.split(r'\\bibitem\{[^}]+\}', b)[1:]:
    it = re.sub(r'\\BIBentry\w+|\\hskip[^\\]*\\relax|\\newblock', ' ', it)
    it = re.sub(r'\\url\{([^}]*)\}', lambda m: m.group(1).replace('_', r'\_'), it)
    it = re.sub(r'\{\\em ', r'\\emph{', it); items.append(M('REF', f'[{len(items)+1}]ZZT' + ' '.join(it.split())))
src = ''.join([M('TITLE', title), M('NAME', name), *[M('AFF', x) for x in affil], M('NARROW'), body, M('H1', 'References'), *items])

with tempfile.TemporaryDirectory() as d:
    open(d + '/a.tex', 'w', encoding='utf8').write('\\documentclass{article}\\begin{document}' + src + '\\end{document}')
    subprocess.run(['pandoc', d + '/a.tex', '-f', 'latex', '-t', 'docx', '-o', d + '/a.docx'], check=True)
    doc = Document(d + '/a.docx')

# ---------- styling ----------
COL, FULL = 8.79, 18.19              # cm, as in the IEEE A4 layout
st = doc.styles
def font(x, size, name='Times New Roman', **k):
    x.font.name, x.font.size = name, Pt(size); x.font.color.rgb = RGBColor(0, 0, 0)
    rf = x.element.get_or_add_rPr().get_or_add_rFonts()
    for a in ('asciiTheme', 'hAnsiTheme', 'eastAsiaTheme', 'cstheme'): rf.attrib.pop(qn('w:' + a), None)
    for a in ('ascii', 'hAnsi', 'eastAsia', 'cs'): rf.set(qn('w:' + a), name)
    for a, v in k.items(): setattr(x.font, a, v)
for s in st:
    if s.type == 1: font(s, 10)
def sty(n, size, align, before, after, indent=0, **k):
    s = next((x for x in st if x.name.lower() == n.lower() and x.type == 1), None) or st.add_style(n, 1)
    if n not in ('Normal',): s.base_style = st['Normal']
    font(s, size, **k); f = s.paragraph_format
    f.alignment, f.space_before, f.space_after, f.first_line_indent, f.line_spacing = align, Pt(before), Pt(after), Cm(indent), 1.0
    f.widow_control = True; return s
sty('Normal', 10, A.JUSTIFY, 0, 0)
P = {'TITLE': sty('Title', 22, A.CENTER, 0, 12, bold=False), 'NAME': sty('Author', 11, A.CENTER, 0, 1),
     'AFF': sty('Affiliation', 10, A.CENTER, 0, 3), 'ABS': sty('Abstract', 9, A.JUSTIFY, 0, 4, .35, bold=True),
     'H1': sty('Heading 1', 10, A.CENTER, 10, 4, small_caps=True, bold=False), 'H2': sty('Heading 2', 10, A.LEFT, 7, 3, italic=True, bold=False),
     'IMG': sty('Figure', 10, A.CENTER, 6, 2), 'FIGCAP': sty('Figure Caption', 8, A.JUSTIFY, 2, 8),
     'TABNO': sty('Table Number', 8, A.CENTER, 9, 0), 'TABCAP': sty('Table Caption', 8, A.CENTER, 0, 4, small_caps=True),
     'LSTCAP': sty('Listing Caption', 8, A.CENTER, 6, 3), 'EQ': sty('Equation', 10, A.LEFT, 5, 5), 'REF': sty('Reference', 8, A.LEFT, 0, 1)}
cell = sty('Table Text', 8, A.LEFT, .5, .5); body_s = sty('Paper Body', 10, A.JUSTIFY, 0, 0, .35)
code = sty('Listing', 7, A.LEFT, 0, 0, name='Courier New'); li = sty('Paper List', 10, A.JUSTIFY, 0, 0)
for k in ('H1', 'H2', 'IMG', 'TABNO', 'TABCAP', 'LSTCAP'): P[k].paragraph_format.keep_with_next = True
P['EQ'].paragraph_format.tab_stops.add_tab_stop(Cm(COL), WD_TAB_ALIGNMENT.RIGHT); P['EQ'].paragraph_format.first_line_indent = Cm(1)
r = P['REF'].paragraph_format; r.left_indent, r.first_line_indent = Cm(.65), Cm(-.65); r.tab_stops.add_tab_stop(Cm(.65))

def sect(cols, last=False):
    return parse_xml(f'<w:sectPr {nsdecls("w")}><w:type w:val="continuous"/><w:pgSz w:w="11906" w:h="16838"/>'
      f'<w:pgMar w:top="1077" w:right="797" w:bottom="1300" w:left="797" w:header="500" w:footer="600" w:gutter="0"/>'
      f'<w:cols w:num="{cols}" w:space="346"/></w:sectPr>')
def brk(p, cols):
    q = OxmlElement('w:p'); pr = OxmlElement('w:pPr')
    pr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:before="0" w:after="0" w:line="20" w:lineRule="exact"/>')); pr.append(sect(cols)); q.append(pr)
    p._p.addprevious(q); p._p.getparent().remove(p._p)

def strip(p, mark):                  # remove the leading marker, keep runs
    left = len(mark)
    for t in p._p.iter(qn('w:t')):
        n = min(left, len(t.text)); t.text = t.text[n:]; left -= n
        if not left: break
    for t in p._p.iter(qn('w:t')):
        if t.text: t.text = t.text.lstrip(); break
    for t in list(p._p.iter(qn('w:t'))):
        t.set(qn('xml:space'), 'preserve')
        if 'ZZT' in (t.text or ''):
            a, b = t.text.split('ZZT'); t.text = a.rstrip(); run = t.getparent()
            n = copy.deepcopy(run); n.find(qn('w:t')).text = b; n.insert(list(n).index(n.find(qn('w:t'))), OxmlElement('w:tab')); run.addnext(n)

def edge(tc, **e):
    pr = tc.get_or_add_tcPr(); b = pr.find(qn('w:tcBorders'))
    if b is None: b = OxmlElement('w:tcBorders'); pr.append(b)
    for k, sz in e.items():
        x = OxmlElement('w:' + k); [x.set(qn('w:' + a), v) for a, v in (('val', 'single'), ('sz', str(sz)), ('space', '0'), ('color', '000000'))]; b.append(x)

kids = list(doc.element.body); txt = lambda e: ''.join(t.text or '' for t in e.iter(qn('w:t')))
for lab, n in ((a, b) for a, b in SHIFT.items() if b):          # let a full-width float drift, as LaTeX does, to avoid gaps
    kids = list(doc.element.body); i = next(j for j, e in enumerate(kids) if txt(e).replace(' ', '') == 'ZZWIDEZZ' + lab)
    k = next(j for j in range(i, len(kids)) if txt(kids[j]).startswith('ZZNARROWZZ'))
    block = kids[i:k + 1]; target = kids[k + n] if n > 0 else kids[i + n - 1]
    assert not re.match('ZZ(H1|H2|LSTCAP|IMG|TABNO|TABCAP|TAB|EQ)ZZ', txt(target)), f'{lab}: would strand a heading or caption'
    for e in reversed(block): target.addnext(e)
tables = iter(doc.tables); wide = False; group = {'RfidScanEvent', 'ECO-TRAP (this work)'}
for p in list(doc.paragraphs):
    m = re.match(r'ZZ([A-Z0-9]+)ZZ', p.text); prevstyle = p.style.name
    if not m:
        if prevstyle == 'Source Code':
            p.style = code; lines = ''.join('\n' if x.tag == qn('w:br') else (x.text or '') for x in p._p.iter() if x.tag in (qn('w:t'), qn('w:br')))
            for x in list(p._p):
                if x.tag != qn('w:pPr'): p._p.remove(x)
            p.add_run(lines); p.paragraph_format.keep_together = True; p.paragraph_format.space_after = Pt(6)
            p._p.get_or_add_pPr().append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:top w:val="single" w:sz="4" w:space="2" w:color="777777"/><w:bottom w:val="single" w:sz="4" w:space="2" w:color="777777"/></w:pBdr>'))
        elif p._p.pPr is not None and p._p.pPr.numPr is not None:
            p.style = li; p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Cm(.85), Cm(-.5)
        else: p.style = body_s
        continue
    k = m.group(1)
    if k == 'WIDE': brk(p, 2); wide = True; continue
    if k == 'NARROW': brk(p, 1); wide = False; continue
    if k == 'BODY': p._p.getparent().remove(p._p); continue
    if k == 'IMG':
        w, f = p.text.split('ZZ')[-1].strip().split('|'); f = f.replace('@@', '_')
        f = next(x for x in (f'figures/{f}', f'evidence/{f}') if os.path.exists(x))
        for x in list(p._p):
            if x.tag != qn('w:pPr'): p._p.remove(x)
        p.style = P[k]; p.add_run().add_picture(f, width=Cm(float(w) * (FULL if wide else COL - .05)))
        inl = p._p.find('.//' + qn('wp:inline')); [inl.set(a, '0') for a in ('distT', 'distB', 'distL', 'distR')]
        inl.find(qn('wp:docPr')).set('descr', 'Figure from ' + os.path.basename(f)); continue
    if k == 'TAB':
        cols = [(float(a), b) for a, b in (x.split(':') for x in p.text.split('ZZ')[-1].strip().split(';'))]
        t = next(tables); p._p.getparent().remove(p._p)
        tot = sum(a for a, _ in cols); W = min(FULL if wide else COL - .1, tot * 1.12) if not wide else FULL - .3
        ws = [a * W / tot for a, _ in cols]; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
        tp = t._tbl.tblPr
        for tag in ('tblStyle', 'tblW', 'tblLook', 'tblInd'):
            for x in tp.findall(qn('w:' + tag)): tp.remove(x)
        for g, a in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), ws): g.set(qn('w:w'), str(int(a * 567)))
        R = t.rows
        for i, row in enumerate(R):
            pr = row._tr.get_or_add_trPr(); pr.append(OxmlElement('w:cantSplit'))
            first = row.cells[0].text.strip()
            for j, c in enumerate(row.cells):
                c.width = Cm(ws[j])
                for q in c.paragraphs:
                    for z in q._p.iter(qn('w:rPr')): z.append(parse_xml(f'<w:sz {nsdecls("w")} w:val="15"/>')) if z.find(qn('w:rStyle')) is not None else None
                    q.style = cell; q.paragraph_format.keep_with_next = i < len(R) - 1
                    q.alignment = {'l': A.LEFT, 'r': A.RIGHT, 'c': A.CENTER}[cols[j][1]]
                e = {}
                if i == 0: e = dict(top=8, bottom=5)
                elif first in group: e = dict(top=4)
                if i == len(R) - 1: e['bottom'] = 8
                old = c._tc.get_or_add_tcPr().find(qn('w:tcBorders'))
                if old is not None: c._tc.tcPr.remove(old)
                edge(c._tc, **e)
        s = OxmlElement('w:p'); s.append(parse_xml(f'<w:pPr {nsdecls("w")}><w:spacing w:before="0" w:after="0" w:line="140" w:lineRule="exact"/></w:pPr>')); t._tbl.addnext(s)
        continue
    strip(p, m.group(0)); p.style = P[k]

if 'Verbatim Char' in [s.name for s in st]: font(st['Verbatim Char'], 9, 'Courier New')
b = doc.element.body; old = b.find(qn('w:sectPr'))
if old is not None: b.remove(old)
b.append(sect(2))
f = doc.sections[0].footer; f.is_linked_to_previous = False; q = f.paragraphs[0]; q.style = st['Affiliation']
for t, v in (('begin', None), (None, 'PAGE'), ('end', None)):
    x = q.add_run()._r
    if t: c = OxmlElement('w:fldChar'); c.set(qn('w:fldCharType'), t)
    else: c = OxmlElement('w:instrText'); c.text = v
    x.append(c)
for v in doc.part.numbering_part.element.iter(qn('w:lvlText')):
    if re.fullmatch(r'%\d\.', v.get(qn('w:val'))): v.set(qn('w:val'), v.get(qn('w:val'))[:-1] + ')')
cp = doc.core_properties; cp.title, cp.author = title, name; cp.last_modified_by = name
assert not [p.text for p in doc.paragraphs if 'ZZ' in p.text], [p.text[:60] for p in doc.paragraphs if 'ZZ' in p.text]
def strict_order(root):
    """Put property elements in the order of the WordprocessingML schema."""
    O = {'pPr': 'pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange',
         'rPr': 'rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid vanish webHidden color spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath',
         'tblPr': 'tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption',
         'tcPr': 'cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark',
         'tcBorders': 'top start left bottom end right insideH insideV',
         'sectPr': 'headerReference footerReference footnotePr endnotePr type pgSz pgMar paperSrc pgBorders lnNumType pgNumType cols formProt vAlign noEndnote titlePg textDirection bidi rtlGutter docGrid'}
    for tag, o in O.items():
        o = o.split()
        for e in root.iter(qn('w:' + tag)):
            e[:] = sorted(e, key=lambda c: o.index(c.tag.split('}')[1]) if c.tag.split('}')[1] in o else 99)
strict_order(doc.element); strict_order(doc.styles.element)
doc.save(N + '.docx')
