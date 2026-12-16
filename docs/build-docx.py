#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ประกอบ .docx จาก manual.md

ใช้ insert_zwsp จาก skill thai-docx เพื่อแทรก Zero-Width Space ระหว่างคำไทย
ซึ่งทำให้ Word ตัดบรรทัดได้ถูกที่และข้อความเต็มบรรทัด

ส่วนที่เพิ่มจากตัวช่วยของ skill คือ บล็อกคำสั่งแบบ monospace, รูปภาพ, ตาราง
และการตั้งภาษาตรวจคำสะกดเป็น th-TH ทั้งเอกสาร

รูปเล่ม: หน้าปก สารบัญ หัวและท้ายกระดาษ ข้อความในเล่มมาจากไฟล์ .md เท่านั้น
ไม่ให้ Word ขีดเส้นแดงหรือน้ำเงินใต้ข้อความไทย ดู finish_proofing()
"""
import os, re, sys

from pythainlp.corpus.common import thai_words
from pythainlp.tokenize import word_tokenize
from pythainlp.util import dict_trie

ZWSP = "\u200b"
_THAI = re.compile(r"[\u0e00-\u0e7f]+")


# คำที่พจนานุกรมของ PyThaiNLP ไม่มีหรือตัดผิด ถ้าไม่ใส่จะถูกตัดกลางคำ เช่น ไอ|พี หรือ บอ|กว่า
_WORDS = {
    "ไอพี", "เดมอน", "แพ็กเก็ต", "แพ็กเกต", "แพคเก็ต", "แอตทริบิวต์", "รีสตาร์ต", "รีสตาร์ท",
    "โรมมิ่ง", "เนเธอเลนด์", "ฟินแลน", "บอกว่า", "ถูกลอง", "จำลองเครื่อง",
}
_DICT = dict_trie(set(thai_words()) | _WORDS)
# ช่วงที่ห้ามแทรก: อักษร ASCII ที่ติดกัน (URL อีเมล path) รวมคำไทยใน <...> ที่อยู่ใน path
# และชื่อไฟล์ภาษาไทยที่มีนามสกุล
_KEEP = re.compile(r"((?:[!-;=?-~]|<[^<>\s]*>)+|[\u0e00-\u0e7f]+\.(?:docx|xlsx|pdf|md|txt|conf|pem)\b)")


def _join_words(m):
    out = []
    for w in word_tokenize(m.group(0), engine="newmm", custom_dict=_DICT):
        # พยัญชนะเดี่ยวคือเศษของคำที่ตัดไม่ออก ให้ติดกับคำก่อนหน้า ยกเว้น ณ ซึ่งเป็นคำ
        # ส่วนสระ วรรณยุกต์ ๆ และ ฯ ต้องไม่ขึ้นต้นบรรทัด
        if out and ((len(w) == 1 and w != "ณ") or w[0] in "ะัาำิีึืฺุูๅๆ็่้๊๋์ํ๎ฯ"):
            out[-1] += w
        else:
            out.append(w)
    return ZWSP.join(out)


def insert_zwsp(text):
    """แทรก Zero-Width Space ระหว่างคำไทย เฉพาะช่วงที่เป็นอักษรไทย

    ภาษาไทยไม่มีช่องว่างระหว่างคำ Word จึงไม่รู้ว่าตัดบรรทัดตรงไหนได้
    ถ้าไม่แทรก ข้อความจะตัดบรรทัดเร็วเกินไปและเหลือที่ว่างด้านขวามาก
    ZWSP มองไม่เห็นและไม่กินความกว้าง แต่บอก Word ว่าตรงนี้ตัดบรรทัดได้
    """
    parts = _KEEP.split(text)       # ตำแหน่งคี่คือช่วงที่ห้ามแทรก
    return "".join(p if n % 2 else _THAI.sub(_join_words, p) for n, p in enumerate(parts))

import docx
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.text.run import Run
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FONT_TH = "TH SarabunPSK"
FONT_MONO = "Courier New"
# จัดกระจายแบบไทย (w:jc val="thaiDistribute") ตามที่กำหนดสำหรับย่อหน้าเนื้อหา
# เป็นการจัดชิดขอบทั้งสองข้างแบบที่ยืด/บีบระยะห่างอักขระไทยได้ บรรทัดสุดท้ายของย่อหน้ายังชิดซ้าย
ALIGN_BODY = WD_ALIGN_PARAGRAPH.THAI_JUSTIFY
SIZE_TH = Pt(16)
SIZE_MONO = Pt(11)
HEAD_SIZE = {1: Pt(22), 2: Pt(19), 3: Pt(16)}
VERSION = "2026-12-16d"

# ไฟล์ต้นทางรับจากบรรทัดคำสั่งได้ ไม่ส่งมาก็ใช้ manual.md เหมือนเดิม
#   python3 build-docx.py
#   python3 build-docx.py wireless-controller.md
SRC = sys.argv[1] if len(sys.argv) > 1 else "manual.md"
_STEM = {
    "manual.md":               "eduroam-setup-workshop-debian-main",
    "wireless-controller.md":  "eduroam-setup-workshop-wireless-controller",
    "sub-realm.md":            "eduroam-setup-workshop-debian-sub",
}
OUT = "%s-%s.docx" % (_STEM.get(SRC, os.path.splitext(SRC)[0]), VERSION)

def set_lang(el, thai=True):
    """ตั้งภาษาตรวจคำสะกดบน rPr เพื่อไม่ให้ Word ขีดเส้นแดงใต้คำไทย"""
    lang = el.find(qn("w:lang"))
    if lang is None:
        lang = OxmlElement("w:lang")
        el.append(lang)
    lang.set(qn("w:val"), "th-TH" if thai else "en-US")
    lang.set(qn("w:eastAsia"), "th-TH")
    lang.set(qn("w:bidi"), "th-TH")

def style_run(run, mono=False, bold=False, italic=False):
    f = run.font
    f.name = FONT_MONO if mono else FONT_TH
    f.size = SIZE_MONO if mono else SIZE_TH
    f.bold = f.cs_bold = bold       # Word ใช้ bCs กับอักษรไทย ตั้ง b อย่างเดียวคำไทยจะไม่หนา
    rpr = run._element.get_or_add_rPr()
    for tag in ("w:rFonts",):
        e = rpr.find(qn(tag))
        if e is None:
            e = OxmlElement(tag); rpr.insert(0, e)
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            e.set(qn(a), FONT_MONO if mono else FONT_TH)
    szcs = rpr.find(qn("w:szCs"))
    if szcs is None:
        szcs = OxmlElement("w:szCs"); rpr.append(szcs)
    szcs.set(qn("w:val"), str(int((SIZE_MONO if mono else SIZE_TH).pt * 2)))
    if italic:
        run.italic = True
    set_lang(rpr, thai=bool(_THAI.search(run.text)))

def add_para(doc, text, bold=False, mono=False, space_after=6, keep=False, italic=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    # บล็อกคำสั่งต้องชิดซ้ายเสมอ ห้ามจัดกระจาย เพราะจะยืดช่องว่างในคำสั่งจนคัดลอกไปใช้ผิด
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT if mono else ALIGN_BODY
    pf.space_after = Pt(space_after)
    pf.space_before = Pt(0)
    pf.line_spacing = 1.0
    if keep:
        pf.keep_with_next = True
    if text:
        run = p.add_run(text if mono else insert_zwsp(text))
        style_run(run, mono=mono, bold=bold, italic=italic)
    return p

# ระยะเยื้องบรรทัดแรกของย่อหน้า เท่ากับหนึ่งแท็บ ตามหลักการของเอกสารภาษาไทย
INDENT = Cm(1.27)
# ย่อหน้าที่เป็นตัวหนาทั้งย่อหน้าถือเป็นหัวข้อย่อย ไม่เยื้องและให้เกาะกับย่อหน้าถัดไป
PSEUDO_HEAD = re.compile(r"^\*\*[^*]+\*\*$")

NOTE_FILL = "EDF3F8"      # พื้นหลังอ่อน ๆ ของกรอบหมายเหตุ
NOTE_LINE = "7F9DB9"      # สีเส้นกรอบ
WARN_FILL = "FDF2E3"      # พื้นหลังของกรอบคำเตือน ใช้กับบรรทัดที่ขึ้นต้นด้วย >!
WARN_LINE = "D9A441"      # สีเส้นกรอบคำเตือน

def _shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), fill)
    tcPr.append(sh)

def _box(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        e = OxmlElement("w:" + side)
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "8")
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), color)
        borders.append(e)
    tcPr.append(borders)

def add_note(doc, paras, warn=False):
    """กรอบหมายเหตุ ตีกรอบและใส่พื้นหลังอ่อน ไม่ใช้ไอคอน

    ทำเป็นตารางช่องเดียว เพราะเป็นวิธีที่ Word แสดงกรอบพร้อมพื้นหลัง
    ได้ตรงกันทุกรุ่น"""
    t = doc.add_table(rows=1, cols=1)
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))     # กรอบไม่ขาดกลางหน้า
    c = t.rows[0].cells[0]
    _box(c, WARN_LINE if warn else NOTE_LINE)       # tcBorders ต้องมาก่อน shd ตาม schema
    _shade(c, WARN_FILL if warn else NOTE_FILL)
    first = True
    for md in paras:
        p = c.paragraphs[0] if first else c.add_paragraph()
        first = False
        pf = p.paragraph_format
        pf.alignment = ALIGN_BODY
        pf.line_spacing = 1.0
        pf.space_before = Pt(2)
        pf.space_after = Pt(2)
        emit_runs(p, md)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)
    return t

def emit_runs(p, md, bold=False):
    """ใส่ข้อความลงย่อหน้า รองรับ **ตัวหนา** และ `โค้ด` ในบรรทัด"""
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)", md):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            emit_runs(p, part[2:-2], bold=True)     # ในตัวหนามี `โค้ด` ได้
        elif part.startswith("`") and part.endswith("`"):
            r = p.add_run(part[1:-1]); style_run(r, mono=True, bold=bold)
        elif part.startswith("*") and part.endswith("*"):
            r = p.add_run(insert_zwsp(part[1:-1])); style_run(r, bold=bold); r.font.italic = r.font.cs_italic = True
        else:
            r = p.add_run(insert_zwsp(part)); style_run(r, bold=bold)
    return p

THAI = re.compile(r"[\u0E00-\u0E7F]")

def join_lines(parts):
    """ต่อบรรทัดเป็นย่อหน้าเดียว ถ้ารอยต่อเป็นอักษรไทยทั้งสองข้างจะไม่แทรกช่องว่าง
    เพราะภาษาไทยไม่มีช่องว่างระหว่างคำ การแทรกจะทำให้คำขาดกลางคัน"""
    out = parts[0]
    for nxt in parts[1:]:
        if not nxt:
            continue
        sep = "" if (out and THAI.match(out[-1]) and THAI.match(nxt[0])) else " "
        out = out + sep + nxt
    return out

def add_inline(doc, md, space_after=6):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = ALIGN_BODY
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.0
    if PSEUDO_HEAD.match(md.strip()):
        pf.keep_with_next = True
    else:
        pf.first_line_indent = INDENT
    return emit_runs(p, md)

# ระยะเยื้องของรายการ ระดับ 1 และ 2  HANG คือระยะแขวนให้บรรทัดที่ตัดลงมาตรงกับข้อความ
LIST_LEFT = {1: Cm(0.9), 2: Cm(1.75)}
HANG = Cm(0.6)

def add_list(doc, md, level=1, marker=None, space_after=4):
    """รายการ ใช้เครื่องหมายเป็นข้อความพร้อมระยะแขวน ไม่ใช้เลขอัตโนมัติของ Word
    เพราะเลขอัตโนมัติจะนับต่อเนื่องข้ามรายการคนละชุดในเอกสารเดียวกัน"""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = ALIGN_BODY
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.0
    pf.left_indent = LIST_LEFT[level]
    pf.first_line_indent = -HANG
    pf.tab_stops.add_tab_stop(LIST_LEFT[level])
    style_run(p.add_run((marker or ("\u2022" if level == 1 else "\u2013")) + "\t"))
    return emit_runs(p, md)

def add_cont(doc, md, level=1, space_after=6):
    """ย่อหน้าคำบรรยายที่อยู่ใต้รายการ ไม่มีเครื่องหมายนำ แต่เยื้องให้อยู่ในระดับเดียวกัน"""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = ALIGN_BODY
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.0
    pf.left_indent = LIST_LEFT[level]
    return emit_runs(p, md)

def shade(p, fill="F2F2F2"):
    pr = p._p.get_or_add_pPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:fill"), fill)
    pr.insert_element_before(sh, *AFTER_SHD)

# ลำดับของ element ใน pPr ตาม schema ใช้บอกว่า pBdr และ shd ต้องอยู่ก่อนอะไร
AFTER_SHD = ("w:tabs", "w:spacing", "w:ind", "w:jc", "w:outlineLvl", "w:rPr", "w:sectPr")

def rule(p, side, color=NOTE_LINE, sz=8, space=4):
    """เส้นคั่นบนหรือล่างของย่อหน้า"""
    bdr = OxmlElement("w:pBdr")
    e = OxmlElement("w:" + side)
    for k, v in (("val", "single"), ("sz", sz), ("space", space), ("color", color)):
        e.set(qn("w:" + k), str(v))
    bdr.append(e)
    p._p.get_or_add_pPr().insert_element_before(bdr, "w:shd", *AFTER_SHD)

def set_size(run, pt):
    run.font.size = Pt(pt)
    run._element.rPr.find(qn("w:szCs")).set(qn("w:val"), str(int(pt * 2)))

def add_field(p, kind, instr=None):
    """ส่วนหนึ่งของ field: begin, separate, end หรือ instr"""
    r = p.add_run()
    if instr:
        e = OxmlElement("w:instrText")
        e.set(qn("xml:space"), "preserve")
        e.text = instr
    else:
        e = OxmlElement("w:fldChar")
        e.set(qn("w:fldCharType"), kind)
    r._r.append(e)
    return r

def add_cover(doc, title, subtitle):
    """หน้าปก ข้อความมาจากหัวข้อบนสุดของไฟล์ .md"""
    for text, size, bold, before, after in ((title, 30, True, 190, 14), (subtitle, 20, False, 0, 14),
                                            ("รุ่น " + VERSION, 16, False, 14, 0)):
        if not text:
            continue
        p = doc.add_paragraph()
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        r = p.add_run(insert_zwsp(text))
        style_run(r, bold=bold)
        set_size(r, size)
    rule(p, "top", sz=18, space=10)

def add_toc(doc, heads):
    """สารบัญเป็น field ของ Word กดอัปเดตได้ คืน run ของเลขหน้าเพื่อเติมภายหลัง"""
    p = doc.add_paragraph()
    p.paragraph_format.page_break_before = True
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("สารบัญ")
    style_run(r, bold=True)
    set_size(r, 22)
    pages = []
    for n, (lvl, txt) in enumerate(heads):
        p = doc.add_paragraph(style="toc %d" % lvl)
        if n == 0:
            add_field(p, "begin")
            add_field(p, "", ' TOC \\o "2-3" \\h \\z ')
            add_field(p, "separate")
        runs = [p.add_run(insert_zwsp(txt)), p.add_run("\t"), p.add_run("")]
        link = OxmlElement("w:hyperlink")
        link.set(qn("w:anchor"), BOOKMARK % n)
        link.set(qn("w:history"), "1")
        for r in runs:
            style_run(r, bold=(lvl == 2))
            link.append(r._r)
        p._p.append(link)
        pages.append(runs[2])
    add_field(p, "end")
    return pages

BOOKMARK = "_Toc2569%05d"

def add_bookmark(p, n):
    for tag in ("w:bookmarkStart", "w:bookmarkEnd"):
        e = OxmlElement(tag)
        e.set(qn("w:id"), str(n))
        if tag == "w:bookmarkStart":
            e.set(qn("w:name"), BOOKMARK % n)
            p._p.insert(1, e)           # ถัดจาก pPr
        else:
            p._p.append(e)

def add_header_footer(sec, title):
    """หัวกระดาษเป็นชื่อคู่มือ ท้ายกระดาษเป็นเลขรุ่นและเลขหน้า หน้าปกไม่แสดงและไม่นับเลข"""
    sec.different_first_page_header_footer = True
    sec.header_distance = sec.footer_distance = Cm(0.9)     # เว้นระหว่างเส้นคั่นกับเนื้อหา
    num = OxmlElement("w:pgNumType")
    num.set(qn("w:start"), "0")
    sec._sectPr.insert_element_before(num, "w:cols", "w:titlePg", "w:docGrid")
    h = sec.header.paragraphs[0]
    f = sec.footer.paragraphs[0]
    h.add_run(insert_zwsp(title))
    f.paragraph_format.tab_stops.clear_all()
    f.paragraph_format.tab_stops.add_tab_stop(Cm(17.0), WD_TAB_ALIGNMENT.RIGHT)
    f.add_run("รุ่น " + VERSION + "\tหน้า ")
    add_field(f, "begin")
    add_field(f, "", " PAGE ")
    add_field(f, "separate")
    f.add_run("1")
    add_field(f, "end")
    for p, side in ((h, "bottom"), (f, "top")):
        # สไตล์ Header/Footer มาตรฐานมีแท็บกลางหน้า ใช้ Normal เพื่อให้แท็บชิดขวาตรงขอบ
        p.style = doc.styles["Normal"]
        p.paragraph_format.space_after = Pt(0)
        rule(p, side, sz=4)
        for r in p.runs:
            style_run(r)
            set_size(r, 13)

def finish_proofing(doc):
    """ไม่ให้ Word ขีดเส้นแดงหรือน้ำเงินใต้ข้อความไทย

    ภาษาเริ่มต้นเป็นไทย ทุก run ที่มีอักษรไทยมี noProof และซ่อนเส้นทั้งเอกสาร"""
    set_lang(doc.styles.element.find(".//" + qn("w:rPrDefault") + "/" + qn("w:rPr")))
    sec = doc.sections[0]
    for root in (doc.element.body, sec.header._element, sec.footer._element):
        for r in root.iter(qn("w:r")):
            run = Run(r, None)
            if _THAI.search(run.text):
                run.font.no_proof = True
    # แม่แบบของ python-docx ไม่มีค่านี้ ทั้งที่ schema บังคับ
    doc.settings.element.find(qn("w:zoom")).set(qn("w:percent"), "100")
    proof = doc.settings.element.find(qn("w:proofState"))
    for tag in ("w:hideSpellingErrors", "w:hideGrammaticalErrors"):
        proof.addprevious(OxmlElement(tag))

def word_pages(path, count):
    """ถามเลขหน้าของหัวข้อจาก Word ในโปรเซสแยก ไม่แตะหน้าต่าง Word ที่เปิดอยู่
    คืน None ถ้าเครื่องไม่มี Word หรือ pywin32"""
    try:
        import win32com.client
        word = win32com.client.DispatchEx("Word.Application")
    except Exception as exc:
        print("  ใช้ Word ไม่ได้: %s" % exc)
        return None
    try:
        d = word.Documents.Open(os.path.abspath(path), False, True, False)
        d.Repaginate()
        out = [d.Bookmarks(BOOKMARK % n).Range.Information(1) for n in range(count)]
        d.Close(False)
        return out
    finally:
        word.Quit(False)

lines = open(SRC, encoding="utf-8").read().split("\n")
doc = Document()

sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
for a in ("top", "bottom", "left", "right"):
    setattr(sec, a + "_margin", Cm(2.0))

st = doc.styles["Normal"]
st.font.name = FONT_TH
st.font.size = SIZE_TH
st.paragraph_format.line_spacing = 1.0
set_lang(st.element.get_or_add_rPr())

for lvl in (1, 2, 3):
    hs = doc.styles["Heading %d" % lvl]
    hs.font.name = FONT_TH
    hs.font.size = HEAD_SIZE[lvl]
    hs.font.bold = True
    hs.font.color.rgb = RGBColor(0, 0, 0)
    rpr = hs.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.insert(0, rf)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(attr), FONT_TH)
    set_lang(rpr)

for lvl in (2, 3):
    ts = doc.styles.add_style("toc %d" % lvl, WD_STYLE_TYPE.PARAGRAPH, builtin=True)
    ts.base_style = doc.styles["Normal"]
    # Word สร้างรายการใหม่จากสไตล์เมื่อกดอัปเดตสารบัญ จึงต้องกำหนดอักษรไทย (cs) ที่สไตล์ด้วย
    ts.font.name, ts.font.size = FONT_TH, SIZE_TH
    ts.font.bold = ts.font.cs_bold = (lvl == 2)
    rpr = ts.element.get_or_add_rPr()
    rpr.find(qn("w:rFonts")).set(qn("w:cs"), FONT_TH)
    szcs = OxmlElement("w:szCs")
    szcs.set(qn("w:val"), str(int(SIZE_TH.pt * 2)))
    rpr.append(szcs)
    ts.paragraph_format.line_spacing = 1.0
    tf = ts.paragraph_format
    tf.space_before = Pt(6 if lvl == 2 else 0)
    tf.space_after = Pt(0)
    tf.left_indent = Cm(0 if lvl == 2 else 0.8)
    tf.right_indent = Cm(1.0)       # ชื่อหัวข้อยาวให้ตัดบรรทัดก่อนถึงคอลัมน์เลขหน้า
    tf.tab_stops.add_tab_stop(Cm(17.0), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)

FENCE = chr(96) * 3
# รั้วเปิดแบบ ```norun คือบล็อกที่ไม่ต้องการให้ผู้ใช้รัน แสดงเป็นตัวเอียงทั้งบล็อก
FENCE_NORUN = FENCE + "norun"
SEPARATOR = re.compile(r"^-{4,}$")


def is_fence(s):
    return s == FENCE or s == FENCE_NORUN

# หัวข้อระดับ 1 บนสุดและหัวข้อระดับ 2 ที่ไม่มีเลขซึ่งตามมา คือชื่อเรื่องและชื่อรองของหน้าปก
heads, fenced = [], False
for l in lines:
    if is_fence(l.strip()):
        fenced = not fenced
    elif not fenced and l.strip().startswith("#"):
        t = l.strip()
        heads.append((min(len(t) - len(t.lstrip("#")), 3), t.lstrip("#").strip()))
assert heads[0][0] == 1, "ไฟล์ต้องขึ้นต้นด้วยหัวข้อระดับ 1"
title, subtitle = heads[0][1], ""
n_cover = 1
if heads[1][0] == 2 and not heads[1][1][0].isdigit():
    subtitle, n_cover = heads[1][1], 2
for _ in range(n_cover):            # ย้ายไปหน้าปกแล้ว เอาออกจากเนื้อหา
    del lines[next(k for k, l in enumerate(lines) if l.strip().startswith("#"))]
heads = heads[n_cover:]

doc.core_properties.title = title
doc.core_properties.author = ""
doc.core_properties.comments = ""
add_cover(doc, title, subtitle)
toc_pages = add_toc(doc, heads)
add_header_footer(sec, title)
head_count = 0

i = 0
img_count = tbl_count = code_count = list_count = note_count = 0
while i < len(lines):
    l = lines[i]
    st_l = l.strip()

    if is_fence(st_l):
        norun = st_l == FENCE_NORUN
        i += 1
        buf = []
        while i < len(lines) and not is_fence(lines[i].strip()):
            # แปลงแท็บเป็นช่องว่างทีละ 4 คอลัมน์ เพื่อให้การเยื้องของโค้ด
            # เท่ากันเสมอใน Word ไม่ขึ้นกับระยะ tab stop ที่ผู้อ่านตั้งไว้
            buf.append(lines[i].rstrip().expandtabs(4))
            i += 1
        i += 1
        code_count += 1
        # บรรทัดเส้นคั่นเป็นจุดแบ่งระหว่างคำสั่งที่ให้รันกับผลลัพธ์หรือเนื้อไฟล์
        # ส่วนที่อยู่หลังเส้นคั่นไม่ใช่สิ่งที่ผู้ใช้ต้องพิมพ์ จึงแสดงเป็นตัวเอียง
        # บล็อก ```norun เอียงทั้งบล็อก ส่วนบล็อกปกติเอียงเฉพาะหลังเส้นคั่น
        shown = 0 if norun else next(
            (n for n, cl in enumerate(buf) if SEPARATOR.match(cl.strip())), len(buf))
        for n, cl in enumerate(buf):
            p = add_para(doc, cl if cl else " ", mono=True,
                         space_after=(6 if n == len(buf) - 1 else 0),
                         italic=(n >= shown))
            shade(p)
        continue

    m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", st_l)
    if m:
        path = m.group(2)
        if os.path.exists(path):
            p = doc.add_paragraph()
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(8)
            try:
                pic = p.add_run().add_picture(path, width=Cm(15.5))
                if pic.height > Cm(22):     # รูปแนวตั้งต้องไม่ล้นหน้า
                    pic.width, pic.height = int(pic.width * Cm(22) / pic.height), Cm(22)
                img_count += 1
            except Exception as exc:
                print("  ใส่รูปไม่ได้ %s: %s" % (path, exc))
        i += 1
        continue

    if st_l.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s\-|]+\|$", lines[i+1].strip()):
        rows = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            r = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not re.match(r"^[\s\-|]+$", "".join(r)):
                rows.append(r)
            i += 1
        if rows:
            w = max(len(r) for r in rows)
            t = doc.add_table(rows=0, cols=w)
            t.style = "Table Grid"
            for ri, r in enumerate(rows):
                row = t.add_row()
                trPr = row._tr.get_or_add_trPr()
                trPr.append(OxmlElement("w:cantSplit"))
                if ri == 0:
                    trPr.append(OxmlElement("w:tblHeader"))
                cells = row.cells
                for ci in range(w):
                    txt = r[ci] if ci < len(r) else ""
                    cp = cells[ci].paragraphs[0]
                    cp.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    cp.paragraph_format.line_spacing = 1.0
                    cp.paragraph_format.space_after = Pt(2)
                    emit_runs(cp, txt, bold=(ri == 0))
                    if ri == 0:
                        _shade(cells[ci], NOTE_FILL)
            tbl_count += 1
            add_para(doc, "", space_after=4)
        continue

    if st_l.startswith("#"):
        hashes = len(st_l) - len(st_l.lstrip("#"))
        lvl = min(hashes, 3)  # #### ขึ้นไปใช้สไตล์ Heading 3 แต่ต้องตัด # ออกให้ครบ
        txt = st_l[hashes:].strip()
        # ใช้สไตล์หัวข้อจริงของ Word เพื่อให้บานหน้าต่างนำทางและสารบัญอัตโนมัติใช้ได้
        p = doc.add_paragraph(style="Heading %d" % lvl)
        # บทขึ้นหน้าใหม่เสมอ บทแรกจึงขึ้นหน้าใหม่ต่อจากสารบัญไปในตัว
        if head_count == 0 or lvl == 2:
            p.paragraph_format.page_break_before = True
        pf = p.paragraph_format
        # ชื่อเอกสารและชื่อบทจัดกลาง หัวข้อย่อยในบทชิดซ้าย
        pf.alignment = (WD_ALIGN_PARAGRAPH.CENTER if lvl <= 2
                        else WD_ALIGN_PARAGRAPH.LEFT)
        pf.space_before = Pt(18 if lvl == 1 else (14 if lvl == 2 else 10))
        pf.space_after = Pt(6)
        pf.keep_with_next = True
        run = p.add_run(insert_zwsp(txt))
        style_run(run, bold=True)
        set_size(run, HEAD_SIZE[lvl].pt)
        add_bookmark(p, head_count)
        head_count += 1
        i += 1
        continue

    if not st_l:
        i += 1
        continue

    if st_l.startswith(">"):
        warn = st_l.startswith(">!")
        chunk = []
        while i < len(lines) and lines[i].strip().startswith(">"):
            chunk.append(re.sub(r"^>!?\s?", "", lines[i].strip()))
            i += 1
        paras, cur = [], []
        for c in chunk:
            if c.strip():
                cur.append(c.strip())
            elif cur:
                paras.append(join_lines(cur)); cur = []
        if cur:
            paras.append(join_lines(cur))
        add_note(doc, paras, warn=warn)
        note_count += 1
        continue

    m = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", l)
    if m:
        lvl = 2 if len(m.group(1)) >= 2 else 1
        mk = m.group(2)
        add_list(doc, m.group(3).strip(), lvl,
                 marker=(mk if mk[0].isdigit() else None))
        list_count += 1
        i += 1
        continue

    if re.match(r"^\s{2,}\S", l):
        add_cont(doc, st_l, 1)
        i += 1
        continue

    # บรรทัดเนื้อหาที่ติดกันโดยไม่มีบรรทัดว่างคั่น คือย่อหน้าเดียวกัน
    buf = [st_l]
    i += 1
    while i < len(lines):
        nxt = lines[i]
        t = nxt.strip()
        if (not t or is_fence(t) or t.startswith("#") or t.startswith("|")
                or t.startswith(">")
                or re.match(r"^!\[", t)
                or re.match(r"^(\s*)([-*+]|\d+[.)])\s", nxt)
                or re.match(r"^\s{2,}\S", nxt)):
            break
        buf.append(t)
        i += 1
    add_inline(doc, join_lines(buf))
    continue

finish_proofing(doc)
doc.save(OUT)
pages = word_pages(OUT, head_count)
if pages:
    for r, n in zip(toc_pages, pages):
        r.text = str(n)
else:       # ไม่มี Word ให้ Word ของผู้อ่านเติมเลขหน้าเองเมื่อเปิดไฟล์
    doc.settings.element.find(qn("w:compat")).addprevious(OxmlElement("w:updateFields"))
doc.save(OUT)
print("เขียน %s แล้ว" % OUT)
print("  รูป %d  ตาราง %d  บล็อกคำสั่ง %d  รายการ %d  กรอบหมายเหตุ %d"
      % (img_count, tbl_count, code_count, list_count, note_count))
print("  ขนาด %.1f MB" % (os.path.getsize(OUT) / 1048576))
