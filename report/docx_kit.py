# -*- coding: utf-8 -*-
"""Сборщик отчёта по практике: ГОСТ 7.32-2017, Times New Roman 14, 1.5."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

BASE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(BASE, "fig")
IMG = os.path.join(BASE, "img")


def _field(paragraph, code):
    r = paragraph.add_run()
    fld = OxmlElement('w:fldSimple')
    fld.set(qn('w:instr'), code)
    r._r.addnext(fld)


def setup(doc):
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.left_margin, s.right_margin = Cm(3.0), Cm(1.5)
    s.top_margin, s.bottom_margin = Cm(2.0), Cm(2.0)
    st = doc.styles['Normal']
    st.font.name = 'Times New Roman'
    st.font.size = Pt(14)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    pf = st.paragraph_format
    pf.line_spacing = 1.5
    pf.first_line_indent = Cm(1.25)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.space_after = Pt(0)
    pf.space_before = Pt(0)


def footer_pagenum(doc):
    s = doc.sections[0]
    s.different_first_page_header_footer = True
    p = s.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    _field(p, 'PAGE')


def para(doc, text, first_indent=True, align=None, size=14, bold=False,
         italic=False, space_after=0, line=1.5):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Cm(1.25) if first_indent else Cm(0)
    pf.line_spacing = line
    pf.space_after = Pt(space_after)
    p.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    return p


def h1(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.space_before = Pt(0)
    pf.space_after = Pt(12)
    pf.keep_with_next = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text.upper())
    r.bold = True
    r.font.name = 'Times New Roman'
    r.font.size = Pt(14)
    r._r.get_or_add_rPr().append(_style_val('a', 'a'))
    # стиль Заголовок 1 для автособираемого оглавления
    p.style = doc.styles['Heading 1']
    for run in p.runs:
        run.font.name = 'Times New Roman'
        run.font.size = Pt(14)
        run.font.color.rgb = RGBColor(0, 0, 0)
        run.bold = True
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(12)
    return p


def _style_val(a, b):
    return OxmlElement('w:noProof')


def h2(doc, text):
    p = doc.add_paragraph(style=doc.styles['Heading 2'])
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(14)
    r.bold = True
    r.font.color.rgb = RGBColor(0, 0, 0)
    pf = p.paragraph_format
    pf.first_line_indent = Cm(1.25)
    pf.space_before = Pt(12)
    pf.space_after = Pt(6)
    pf.keep_with_next = True
    pf.line_spacing = 1.5
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return p


def h3(doc, text):
    p = doc.add_paragraph(style=doc.styles['Heading 3'])
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(14)
    r.bold = True
    r.font.color.rgb = RGBColor(0, 0, 0)
    pf = p.paragraph_format
    pf.first_line_indent = Cm(1.25)
    pf.space_before = Pt(10)
    pf.space_after = Pt(6)
    pf.keep_with_next = True
    pf.line_spacing = 1.5
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return p


def pagebreak(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def set_cell(cell, text, bold=False, size=12, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)
    p.alignment = align
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(size)
    r.bold = bold


def table(doc, caption, cols, rows, widths=None, size=12, center_cols=()):
    cp = doc.add_paragraph()
    cp.paragraph_format.first_line_indent = Cm(0)
    cp.paragraph_format.space_before = Pt(6)
    cp.paragraph_format.space_after = Pt(3)
    cp.paragraph_format.line_spacing = 1.0
    cp.paragraph_format.keep_with_next = True
    r = cp.add_run(caption)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(12)
    t = doc.add_table(rows=1, cols=len(cols))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    for i, c in enumerate(cols):
        set_cell(t.rows[0].cells[i], c, bold=True, size=size, align=WD_ALIGN_PARAGRAPH.CENTER)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            al = WD_ALIGN_PARAGRAPH.CENTER if i in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            set_cell(cells[i], str(v), size=size, align=al)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    sp = doc.add_paragraph()
    sp.paragraph_format.first_line_indent = Cm(0)
    sp.paragraph_format.space_after = Pt(6)
    sp.paragraph_format.line_spacing = 1.0
    return t


def figure(doc, path, caption, width_cm=15.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width_cm))
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.first_line_indent = Cm(0)
    cp.paragraph_format.space_after = Pt(10)
    cp.paragraph_format.line_spacing = 1.0
    r = cp.add_run(caption)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(12)


def code_block(doc, text, size=9):
    for line in text.split("\n"):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.line_spacing = 1.0
        pf.space_after = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(line if line else " ")
        r.font.name = 'Consolas'
        r.font.size = Pt(size)


def title_page(doc):
    for line in ["МИНОБРНАУКИ РОССИИ",
                 "Федеральное государственное бюджетное образовательное учреждение",
                 "высшего образования",
                 "«МИРЭА – Российский технологический университет»",
                 "РТУ МИРЭА"]:
        para(doc, line, first_indent=False, align=WD_ALIGN_PARAGRAPH.CENTER,
             size=12, line=1.0)
    for _ in range(2):
        doc.add_paragraph()
    for line in ["Институт перспективных технологий и индустриального программирования",
                 "Кафедра индустриального программирования"]:
        para(doc, line, first_indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, size=12, line=1.0)
    for _ in range(5):
        doc.add_paragraph()
    para(doc, "ОТЧЁТ", first_indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, size=18, bold=True, line=1.0)
    para(doc, "по технологической (проектно-технологической) практике",
         first_indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, size=14, line=1.0)
    doc.add_paragraph()
    para(doc, "Разработка программно-аппаратного комплекса робота-ассистента «PiBot», "
              "обеспечивающего голосовое управление исполнительными устройствами "
              "в экосистеме «Friday»",
         first_indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, size=14, bold=True, line=1.0)
    for _ in range(5):
        doc.add_paragraph()
    for line in ["Студент группы ЭФБО-10-24", "________________________  Иванов И. И.", "",
                 "Руководитель практики", "________________________  ______________________", "",
                 "Оценка  ______________________", "", "", "Москва, 2026"]:
        para(doc, line, first_indent=False, align=WD_ALIGN_PARAGRAPH.LEFT, size=12, line=1.0)
    pagebreak(doc)


def toc(doc):
    h1(doc, "Содержание")
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    _field(p, r'TOC \o "1-3" \h \z \u')
    para(doc, "Оглавление собирается автоматически: выделить поле и нажать F9 "
              "(или «Обновить таблицу»).", first_indent=False, size=10, italic=True)
    pagebreak(doc)


def render(doc, blocks):
    for b in blocks:
        kind = b[0]
        if kind == 'h1':
            pagebreak(doc)
            h1(doc, b[1])
        elif kind == 'h2':
            h2(doc, b[1])
        elif kind == 'h3':
            h3(doc, b[1])
        elif kind == 'p':
            para(doc, b[1])
        elif kind == 'li':
            para(doc, b[1])
        elif kind == 'table':
            table(doc, b[1], b[2], b[3], widths=b[4] if len(b) > 4 else None,
                  center_cols=b[5] if len(b) > 5 else ())
        elif kind == 'fig':
            figure(doc, b[1], b[2], width_cm=b[3] if len(b) > 3 else 15.0)
        elif kind == 'code':
            code_block(doc, b[1])
        elif kind == 'pb':
            pagebreak(doc)
        elif kind == 'raw':
            b[1](doc)
