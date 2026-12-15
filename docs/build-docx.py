#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ประกอบ .docx จาก manual.md

ใช้ insert_zwsp จาก skill thai-docx เพื่อแทรก Zero-Width Space ระหว่างคำไทย
ซึ่งทำให้ Word ตัดบรรทัดได้ถูกที่และข้อความเต็มบรรทัด

ส่วนที่เพิ่มจากตัวช่วยของ skill คือ บล็อกคำสั่งแบบ monospace, รูปภาพ, ตาราง
และการตั้งภาษาตรวจคำสะกดเป็น th-TH ทั้งเอกสาร
"""
import os, re, sys

from pythainlp.tokenize import word_tokenize

ZWSP = "\u200b"
_THAI = re.compile(r"[\u0e00-\u0e7f]+")


def insert_zwsp(text):
    """แทรก Zero-Width Space ระหว่างคำไทย เฉพาะช่วงที่เป็นอักษรไทย

    ภาษาไทยไม่มีช่องว่างระหว่างคำ Word จึงไม่รู้ว่าตัดบรรทัดตรงไหนได้
    ถ้าไม่แทรก ข้อความจะตัดบรรทัดเร็วเกินไปและเหลือที่ว่างด้านขวามาก
    ZWSP มองไม่เห็นและไม่กินความกว้าง แต่บอก Word ว่าตรงนี้ตัดบรรทัดได้

    อังกฤษ ตัวเลข และ URL ไม่ถูกแตะ เพราะ Word ตัดที่ช่องว่างได้อยู่แล้ว
    """
    def repl(m):
        return ZWSP.join(word_tokenize(m.group(0), engine="newmm"))
    return _THAI.sub(repl, text)

import docx
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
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
VERSION = "2026-12-15c"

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

def set_lang(el, val="th-TH"):
    """ตั้งภาษาตรวจคำสะกดบน rPr เพื่อไม่ให้ Word ขีดเส้นแดงใต้คำไทย"""
    lang = el.find(qn("w:lang"))
    if lang is None:
        lang = OxmlElement("w:lang")
        el.append(lang)
    lang.set(qn("w:val"), "en-US")
    lang.set(qn("w:bidi"), val)
    lang.set(qn("w:eastAsia"), val)

def style_run(run, mono=False, bold=False):
    f = run.font
    f.name = FONT_MONO if mono else FONT_TH
    f.size = SIZE_MONO if mono else SIZE_TH
    f.bold = bold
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
    set_lang(rpr)

def add_para(doc, text, bold=False, mono=False, space_after=6, keep=False):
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
        style_run(run, mono=mono, bold=bold)
    return p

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
    c = t.rows[0].cells[0]
    _shade(c, WARN_FILL if warn else NOTE_FILL)
    _box(c, WARN_LINE if warn else NOTE_LINE)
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
            r = p.add_run(insert_zwsp(part[1:-1])); style_run(r, bold=bold); r.italic = True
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
    pr.append(sh)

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

FENCE = chr(96) * 3
i = 0
img_count = tbl_count = code_count = list_count = note_count = 0
while i < len(lines):
    l = lines[i]
    st_l = l.strip()

    if st_l == FENCE:
        i += 1
        buf = []
        while i < len(lines) and lines[i].strip() != FENCE:
            # แปลงแท็บเป็นช่องว่างทีละ 4 คอลัมน์ เพื่อให้การเยื้องของโค้ด
            # เท่ากันเสมอใน Word ไม่ขึ้นกับระยะ tab stop ที่ผู้อ่านตั้งไว้
            buf.append(lines[i].rstrip().expandtabs(4))
            i += 1
        i += 1
        code_count += 1
        for n, cl in enumerate(buf):
            p = add_para(doc, cl if cl else " ", mono=True,
                         space_after=(6 if n == len(buf) - 1 else 0))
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
                p.add_run().add_picture(path, width=Cm(15.5))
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
                cells = t.add_row().cells
                for ci in range(w):
                    txt = r[ci] if ci < len(r) else ""
                    cp = cells[ci].paragraphs[0]
                    cp.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    cp.paragraph_format.line_spacing = 1.0
                    cp.paragraph_format.space_after = Pt(2)
                    emit_runs(cp, txt, bold=(ri == 0))
            tbl_count += 1
            add_para(doc, "", space_after=4)
        continue

    if st_l.startswith("#"):
        hashes = len(st_l) - len(st_l.lstrip("#"))
        lvl = min(hashes, 3)  # #### ขึ้นไปใช้สไตล์ Heading 3 แต่ต้องตัด # ออกให้ครบ
        txt = st_l[hashes:].strip()
        # ใช้สไตล์หัวข้อจริงของ Word เพื่อให้บานหน้าต่างนำทางและสารบัญอัตโนมัติใช้ได้
        p = doc.add_paragraph(style="Heading %d" % lvl)
        pf = p.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.space_before = Pt(18 if lvl == 1 else (14 if lvl == 2 else 10))
        pf.space_after = Pt(6)
        pf.keep_with_next = True
        run = p.add_run(insert_zwsp(txt))
        style_run(run, bold=True)
        run.font.size = HEAD_SIZE[lvl]
        rpr = run._element.get_or_add_rPr()
        szcs = rpr.find(qn("w:szCs"))
        if szcs is not None:
            szcs.set(qn("w:val"), str(int(HEAD_SIZE[lvl].pt * 2)))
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
        if (not t or t == FENCE or t.startswith("#") or t.startswith("|")
                or t.startswith(">")
                or re.match(r"^!\[", t)
                or re.match(r"^(\s*)([-*+]|\d+[.)])\s", nxt)
                or re.match(r"^\s{2,}\S", nxt)):
            break
        buf.append(t)
        i += 1
    add_inline(doc, join_lines(buf))
    continue

doc.save(OUT)
print("เขียน %s แล้ว" % OUT)
print("  รูป %d  ตาราง %d  บล็อกคำสั่ง %d  รายการ %d  กรอบหมายเหตุ %d"
      % (img_count, tbl_count, code_count, list_count, note_count))
print("  ขนาด %.1f MB" % (os.path.getsize(OUT) / 1048576))
