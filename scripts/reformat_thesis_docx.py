from __future__ import annotations

import copy
import re
import shutil
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


ROOT_DIR = Path(__file__).resolve().parents[1]
ORIGINAL_DOCX = ROOT_DIR / "面向智慧课堂的智能题库系统设计与实现.docx"
TARGET_DOCX = ROOT_DIR / "面向智慧课堂的智能题库系统设计与实现_格式修订版.docx"

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
FRONT_STYLE_NAMES = {
    "扉页中文题目",
    "扉页英文题目",
    "扉页信息",
    "中文摘要标题",
    "中文摘要正文",
    "英文摘要标题",
    "英文摘要正文",
    "目录标题",
    "论文标题",
}


def local_name(element) -> str:
    return element.tag.rsplit("}", 1)[-1]


def get_text_from_element(element) -> str:
    return "".join(node.text or "" for node in element.findall(".//" + qn("w:t"))).strip()


def clear_paragraph(paragraph) -> None:
    p = paragraph._element
    for child in list(p):
        p.remove(child)


def ensure_rpr(container):
    try:
        return container.get_or_add_rPr()
    except AttributeError:
        rpr = container.find(qn("w:rPr"))
        if rpr is None:
            rpr = OxmlElement("w:rPr")
            container.insert(0, rpr)
        return rpr


def set_rfonts(target, ascii_font: str, east_asia_font: str | None = None) -> None:
    east_asia_font = east_asia_font or ascii_font
    rpr = ensure_rpr(target._element)
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:ascii"), ascii_font)
    rfonts.set(qn("w:hAnsi"), ascii_font)
    rfonts.set(qn("w:cs"), ascii_font)
    rfonts.set(qn("w:eastAsia"), east_asia_font)


def set_run_font(
    run,
    ascii_font: str,
    east_asia_font: str | None = None,
    size_pt: float | None = None,
    bold: bool | None = None,
    italic: bool | None = None,
) -> None:
    east_asia_font = east_asia_font or ascii_font
    run.font.name = ascii_font
    rpr = ensure_rpr(run._element)
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:ascii"), ascii_font)
    rfonts.set(qn("w:hAnsi"), ascii_font)
    rfonts.set(qn("w:cs"), ascii_font)
    rfonts.set(qn("w:eastAsia"), east_asia_font)
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic


def set_style_outline_level(style, level: int | None) -> None:
    ppr = style._element.find(qn("w:pPr"))
    if ppr is None:
        ppr = OxmlElement("w:pPr")
        style._element.append(ppr)
    for child in ppr.findall(qn("w:outlineLvl")):
        ppr.remove(child)
    if level is None:
        return
    outline = OxmlElement("w:outlineLvl")
    outline.set(qn("w:val"), str(level))
    ppr.append(outline)


def ensure_paragraph_style(
    doc: Document,
    name: str,
    ascii_font: str,
    east_asia_font: str,
    size_pt: float,
    *,
    bold: bool = False,
    italic: bool = False,
    alignment: WD_ALIGN_PARAGRAPH | None = None,
    line_spacing: float = 1.5,
    space_before_pt: float = 0,
    space_after_pt: float = 0,
    first_line_indent_pt: float | None = None,
    left_indent_cm: float | None = None,
    left_indent_pt: float | None = None,
    hanging_indent_pt: float | None = None,
    outline_level: int | None = None,
):
    styles = doc.styles
    try:
        style = styles[name]
    except KeyError:
        style = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)

    style.base_style = styles["Normal"]
    style.font.name = ascii_font
    style.font.size = Pt(size_pt)
    style.font.bold = bold
    style.font.italic = italic
    set_rfonts(style, ascii_font, east_asia_font)

    pf = style.paragraph_format
    pf.line_spacing = line_spacing
    pf.space_before = Pt(space_before_pt)
    pf.space_after = Pt(space_after_pt)
    pf.first_line_indent = None if first_line_indent_pt is None else Pt(first_line_indent_pt)
    if left_indent_pt is not None:
        pf.left_indent = Pt(left_indent_pt)
    else:
        pf.left_indent = None if left_indent_cm is None else Cm(left_indent_cm)
    pf.right_indent = None
    if hanging_indent_pt is not None:
        pf.first_line_indent = Pt(-hanging_indent_pt)
        pf.left_indent = Pt(hanging_indent_pt)
    if alignment is not None:
        pf.alignment = alignment

    set_style_outline_level(style, outline_level)
    return style


def set_paragraph_runs(paragraph, ascii_font: str, east_asia_font: str, size_pt: float, *, bold: bool | None = None, italic: bool | None = None) -> None:
    for run in paragraph.runs:
        set_run_font(run, ascii_font, east_asia_font, size_pt, bold=bold, italic=italic)


def configure_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    set_rfonts(normal, "Times New Roman", "宋体")
    normal_pf = normal.paragraph_format
    normal_pf.line_spacing = 1.5
    normal_pf.space_before = Pt(0)
    normal_pf.space_after = Pt(0)

    ensure_paragraph_style(doc, "扉页中文题目", "Times New Roman", "黑体", 16, bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after_pt=12)
    ensure_paragraph_style(doc, "扉页英文题目", "Times New Roman", "Times New Roman", 14, bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after_pt=8)
    ensure_paragraph_style(doc, "扉页信息", "Times New Roman", "楷体", 16, bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after_pt=6)
    ensure_paragraph_style(doc, "中文摘要标题", "Times New Roman", "黑体", 16, bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after_pt=12)
    ensure_paragraph_style(doc, "中文摘要正文", "Times New Roman", "楷体", 14, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY)
    ensure_paragraph_style(doc, "英文摘要标题", "Times New Roman", "Times New Roman", 16, bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after_pt=12)
    ensure_paragraph_style(doc, "英文摘要正文", "Times New Roman", "Times New Roman", 14, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY)
    ensure_paragraph_style(doc, "目录标题", "Times New Roman", "黑体", 16, bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after_pt=12)
    ensure_paragraph_style(doc, "论文标题", "Times New Roman", "黑体", 18, bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after_pt=12)
    ensure_paragraph_style(doc, "正文", "Times New Roman", "宋体", 12, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line_indent_pt=24)
    ensure_paragraph_style(doc, "正文编号项", "Times New Roman", "宋体", 12, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY, left_indent_pt=24)
    ensure_paragraph_style(doc, "正文一级标题", "Times New Roman", "黑体", 16, bold=True, space_before_pt=12, space_after_pt=6, outline_level=0)
    ensure_paragraph_style(doc, "正文二级标题", "Times New Roman", "楷体", 16, bold=True, space_before_pt=6, space_after_pt=6, outline_level=1)
    ensure_paragraph_style(doc, "正文三级标题", "Times New Roman", "宋体", 14, space_before_pt=6, space_after_pt=6, outline_level=2)
    ensure_paragraph_style(doc, "正文四级标题", "Times New Roman", "宋体", 12)
    ensure_paragraph_style(doc, "正文五级标题", "Times New Roman", "宋体", 12)
    ensure_paragraph_style(doc, "表题", "Times New Roman", "宋体", 12, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_before_pt=6, space_after_pt=3)
    ensure_paragraph_style(doc, "图题", "Times New Roman", "宋体", 12, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_before_pt=3, space_after_pt=6)
    ensure_paragraph_style(doc, "参考文献标题", "Times New Roman", "黑体", 16, bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after_pt=12, outline_level=0)
    ensure_paragraph_style(doc, "参考文献正文", "Times New Roman", "宋体", 10.5, alignment=WD_ALIGN_PARAGRAPH.LEFT, hanging_indent_pt=21)

    tune_toc_styles(doc)


def tune_toc_styles(doc: Document) -> None:
    settings = {
        "TOC1": {"size": 14, "east_asia": "宋体", "left": 0, "tab": 9072},
        "TOC2": {"size": 12, "east_asia": "宋体", "left": 420, "tab": 9072},
        "TOC3": {"size": 10.5, "east_asia": "宋体", "left": 840, "tab": 9072},
        "TOC": {"size": 16, "east_asia": "黑体", "left": 0, "tab": None},
    }
    styles_root = doc.styles.element
    for style_id, cfg in settings.items():
        style_el = styles_root.find(f"./w:style[@w:styleId='{style_id}']", NS)
        if style_el is None:
            continue

        ppr = style_el.find("./w:pPr", NS)
        if ppr is None:
            ppr = OxmlElement("w:pPr")
            style_el.append(ppr)

        for child in list(ppr):
            if local_name(child) in {"tabs", "ind", "spacing", "jc"}:
                ppr.remove(child)

        if cfg["tab"] is not None:
            tabs = OxmlElement("w:tabs")
            tab = OxmlElement("w:tab")
            tab.set(qn("w:val"), "right")
            tab.set(qn("w:leader"), "dot")
            tab.set(qn("w:pos"), str(cfg["tab"]))
            tabs.append(tab)
            ppr.append(tabs)

        ind = OxmlElement("w:ind")
        ind.set(qn("w:left"), str(cfg["left"]))
        ind.set(qn("w:firstLine"), "0")
        ppr.append(ind)

        spacing = OxmlElement("w:spacing")
        spacing.set(qn("w:before"), "0")
        spacing.set(qn("w:after"), "0")
        spacing.set(qn("w:line"), "360")
        spacing.set(qn("w:lineRule"), "auto")
        ppr.append(spacing)

        if style_id == "TOC":
            jc = OxmlElement("w:jc")
            jc.set(qn("w:val"), "center")
            ppr.append(jc)

        rpr = style_el.find("./w:rPr", NS)
        if rpr is None:
            rpr = OxmlElement("w:rPr")
            style_el.append(rpr)
        else:
            for child in list(rpr):
                rpr.remove(child)

        rfonts = OxmlElement("w:rFonts")
        rfonts.set(qn("w:ascii"), "Times New Roman")
        rfonts.set(qn("w:hAnsi"), "Times New Roman")
        rfonts.set(qn("w:cs"), "Times New Roman")
        rfonts.set(qn("w:eastAsia"), cfg["east_asia"])
        rpr.append(rfonts)

        if style_id == "TOC":
            bold = OxmlElement("w:b")
            rpr.append(bold)

        for tag in ("w:sz", "w:szCs"):
            node = OxmlElement(tag)
            node.set(qn("w:val"), str(int(cfg["size"] * 2)))
            rpr.append(node)

def normalize_label_text(text: str) -> str:
    text = re.sub(r"\s+", "", text or "")
    text = text.replace("老师", "教师").replace("：", "").replace(":", "")
    return text


def extract_front_table_info(doc: Document) -> dict[str, str]:
    info: dict[str, str] = {}
    for table in doc.tables:
        for row in table.rows:
            cell_texts = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if len(cell_texts) < 2:
                continue
            key = normalize_label_text(cell_texts[0])
            value = cell_texts[-1].strip()
            if not key or not value:
                continue
            info[key] = value
    return info


def extract_section_content(doc: Document, heading_text: str, stop_markers: tuple[str, ...]) -> tuple[str, str]:
    active = False
    body_parts: list[str] = []
    keywords = ""
    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if not active:
            if text == heading_text:
                active = True
            continue

        if text in stop_markers:
            break
        if not text:
            continue

        normalized = text.replace("：", ":")
        if heading_text == "内容摘要" and normalized.startswith("关键词:"):
            keywords = re.sub(r"^关键词[:：]\s*", "", text).strip()
            continue
        if heading_text == "Abstract" and re.match(r"^Key\s*Words?[:：]", text, re.IGNORECASE):
            keywords = re.sub(r"^Key\s*Words?[:：]\s*", "", text, flags=re.IGNORECASE).strip()
            continue

        body_parts.append(text)
    return " ".join(body_parts).strip(), keywords


def extract_front_matter(doc: Document) -> dict[str, object]:
    info = extract_front_table_info(doc)
    cn_title = info.get("中文题目", "").strip()
    en_title = info.get("英文题目", "").strip()

    if not cn_title or not en_title:
        for paragraph in doc.paragraphs:
            text = paragraph.text.strip()
            if text.startswith("中文题目："):
                cn_title = text.replace("中文题目：", "", 1).strip()
            elif text.startswith("英文题目："):
                en_title = text.replace("英文题目：", "", 1).strip()

    cn_abstract, cn_keywords = extract_section_content(doc, "内容摘要", ("Abstract", "目 录"))
    en_abstract, en_keywords = extract_section_content(doc, "Abstract", ("目 录", "一、绪论"))

    return {
        "cn_title": cn_title,
        "en_title": en_title,
        "info": {
            "学院名称": info.get("学院名称", ""),
            "专业名称": info.get("专业名称", ""),
            "班级": info.get("班级", ""),
            "指导教师": info.get("指导教师", ""),
            "论文作者": info.get("论文作者", ""),
            "学号": info.get("学号", ""),
        },
        "cn_abstract": cn_abstract,
        "cn_keywords": cn_keywords,
        "en_abstract": en_abstract,
        "en_keywords": en_keywords,
    }


def extract_structure_elements(doc: Document) -> tuple[object, list[object]]:
    body = doc.element.body
    children = list(body.iterchildren())

    toc_sdt = None
    start_index = None
    for index, child in enumerate(children):
        child_name = local_name(child)
        text = get_text_from_element(child)
        if child_name == "sdt" and toc_sdt is None:
            toc_sdt = copy.deepcopy(child)
        if child_name == "p" and text.startswith("一、"):
            start_index = index
            break

    if toc_sdt is None:
        raise RuntimeError("未在原论文中找到目录控件。")
    if start_index is None:
        raise RuntimeError("未在原论文中找到正文起始标题。")

    content = []
    for child in children[start_index:]:
        if local_name(child) == "sectPr":
            continue
        content.append(copy.deepcopy(child))
    return toc_sdt, content


def clear_body(doc: Document) -> None:
    body = doc.element.body
    for child in list(body.iterchildren()):
        if local_name(child) != "sectPr":
            body.remove(child)


def append_before_body_sectpr(doc: Document, element) -> None:
    body = doc.element.body
    if body.sectPr is None:
        body.append(element)
        return
    body.insert(len(body) - 1, element)


def set_page_layout(section) -> None:
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)
    section.header_distance = Cm(1.5)
    section.footer_distance = Cm(1.75)


def add_page_break(doc: Document) -> None:
    doc.add_page_break()


def add_blank_paragraph(doc: Document, style_name: str, *, space_after_pt: float = 0) -> None:
    paragraph = doc.add_paragraph("", style=style_name)
    paragraph.paragraph_format.space_after = Pt(space_after_pt)
    paragraph.paragraph_format.first_line_indent = None


def set_table_borders_none(table) -> None:
    tbl_pr = table._tbl.tblPr
    tbl_borders = tbl_pr.find(qn("w:tblBorders"))
    if tbl_borders is not None:
        tbl_pr.remove(tbl_borders)
    tbl_borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        edge_el = OxmlElement(f"w:{edge}")
        edge_el.set(qn("w:val"), "nil")
        tbl_borders.append(edge_el)
    tbl_pr.append(tbl_borders)


def set_cell_borders(cell, **edges) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_borders = tc_pr.first_child_found_in("w:tcBorders")
    if tc_borders is None:
        tc_borders = OxmlElement("w:tcBorders")
        tc_pr.append(tc_borders)
    for edge_name, attrs in edges.items():
        edge = tc_borders.find(qn(f"w:{edge_name}"))
        if edge is None:
            edge = OxmlElement(f"w:{edge_name}")
            tc_borders.append(edge)
        for key, value in attrs.items():
            edge.set(qn(f"w:{key}"), str(value))


def build_title_page(doc: Document, front: dict[str, object]) -> None:
    add_blank_paragraph(doc, "扉页信息")

    title_table = doc.add_table(rows=2, cols=2)
    title_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    title_table.autofit = False
    set_table_borders_none(title_table)

    title_rows = [
        ("中文题目：", str(front["cn_title"]), "黑体", 16),
        ("英文题目：", str(front["en_title"]), "Times New Roman", 14),
    ]
    for row, (label, value, value_east_asia, value_size) in zip(title_table.rows, title_rows):
        row.cells[0].width = Cm(3.4)
        row.cells[1].width = Cm(12.0)
        for cell in row.cells:
            set_cell_borders(
                cell,
                top={"val": "nil"},
                left={"val": "nil"},
                bottom={"val": "nil"},
                right={"val": "nil"},
            )
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

        p1 = row.cells[0].paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p1.paragraph_format.space_before = Pt(0)
        p1.paragraph_format.space_after = Pt(6)
        r1 = p1.add_run(label)
        set_run_font(r1, "Times New Roman", "黑体", 16, bold=True)

        p2 = row.cells[1].paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p2.paragraph_format.space_before = Pt(0)
        p2.paragraph_format.space_after = Pt(6)
        r2 = p2.add_run(value)
        set_run_font(r2, "Times New Roman", value_east_asia, value_size, bold=True)

    for _ in range(6):
        add_blank_paragraph(doc, "扉页信息")

    info: dict[str, str] = front["info"]  # type: ignore[assignment]
    info_table = doc.add_table(rows=6, cols=2)
    info_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    info_table.autofit = False
    set_table_borders_none(info_table)

    labels = [
        ("学院名称：", info.get("学院名称", "")),
        ("专业名称：", info.get("专业名称", "")),
        ("班    级：", info.get("班级", "")),
        ("指导教师：", info.get("指导教师", "")),
        ("论文作者：", info.get("论文作者", "")),
        ("学    号：", info.get("学号", "")),
    ]

    for row, (label, value) in zip(info_table.rows, labels):
        label_cell = row.cells[0]
        value_cell = row.cells[1]
        label_cell.width = Cm(3.6)
        value_cell.width = Cm(7.8)

        set_cell_borders(
            label_cell,
            top={"val": "nil"},
            left={"val": "nil"},
            bottom={"val": "nil"},
            right={"val": "nil"},
        )
        set_cell_borders(
            value_cell,
            top={"val": "nil"},
            left={"val": "nil"},
            right={"val": "nil"},
            bottom={"val": "single", "sz": "12", "space": "0", "color": "000000"},
        )
        label_cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        value_cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

        lp = label_cell.paragraphs[0]
        lp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        lp.paragraph_format.space_before = Pt(0)
        lp.paragraph_format.space_after = Pt(6)
        lr = lp.add_run(label)
        set_run_font(lr, "Times New Roman", "楷体", 16, bold=True)

        vp = value_cell.paragraphs[0]
        vp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        vp.paragraph_format.space_before = Pt(0)
        vp.paragraph_format.space_after = Pt(6)
        vr = vp.add_run(value)
        set_run_font(vr, "Times New Roman", "楷体", 16, bold=True)


def build_abstract_pages(doc: Document, front: dict[str, object]) -> None:
    cn_title = doc.add_paragraph("内容摘要", style="中文摘要标题")
    set_paragraph_runs(cn_title, "Times New Roman", "黑体", 16, bold=True)
    add_blank_paragraph(doc, "中文摘要正文")

    cn_body = doc.add_paragraph(str(front["cn_abstract"]), style="中文摘要正文")
    cn_body.paragraph_format.first_line_indent = None
    set_paragraph_runs(cn_body, "Times New Roman", "楷体", 14)

    add_blank_paragraph(doc, "中文摘要正文")
    cn_keywords = doc.add_paragraph(style="中文摘要正文")
    cn_keywords.paragraph_format.first_line_indent = None
    cn_keywords.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = cn_keywords.add_run("关键词：")
    set_run_font(run, "Times New Roman", "黑体", 14, bold=True)
    run = cn_keywords.add_run(str(front["cn_keywords"]))
    set_run_font(run, "Times New Roman", "楷体", 14)

    add_page_break(doc)

    en_title = doc.add_paragraph("Abstract", style="英文摘要标题")
    set_paragraph_runs(en_title, "Times New Roman", "Times New Roman", 16, bold=True)
    add_blank_paragraph(doc, "英文摘要正文")

    en_body = doc.add_paragraph(str(front["en_abstract"]), style="英文摘要正文")
    en_body.paragraph_format.first_line_indent = None
    set_paragraph_runs(en_body, "Times New Roman", "Times New Roman", 14)

    add_blank_paragraph(doc, "英文摘要正文")
    en_keywords = doc.add_paragraph(style="英文摘要正文")
    en_keywords.paragraph_format.first_line_indent = None
    en_keywords.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = en_keywords.add_run("Key Words: ")
    set_run_font(run, "Times New Roman", "Times New Roman", 14, bold=True)
    run = en_keywords.add_run(str(front["en_keywords"]))
    set_run_font(run, "Times New Roman", "Times New Roman", 14)

def mark_toc_dirty(toc_element) -> None:
    for fld_char in toc_element.findall(".//" + qn("w:fldChar")):
        if fld_char.get(qn("w:fldCharType")) == "begin":
            fld_char.set(qn("w:dirty"), "true")
            break


def prepare_toc_element(toc_element) -> None:
    sdt_content = toc_element.find(".//" + qn("w:sdtContent"))
    if sdt_content is None:
        return

    paragraphs = [child for child in list(sdt_content) if local_name(child) == "p"]
    if paragraphs:
        first_text = get_text_from_element(paragraphs[0])
        first_style = paragraphs[0].find("./" + qn("w:pPr") + "/" + qn("w:pStyle"))
        style_val = first_style.get(qn("w:val")) if first_style is not None else ""
        if "目录" in first_text and style_val == "TOC":
            sdt_content.remove(paragraphs[0])

    indent_map = {"TOC1": 0, "TOC2": 420, "TOC3": 840}
    for para in sdt_content.findall("./" + qn("w:p")):
        ppr = para.find("./" + qn("w:pPr"))
        if ppr is None:
            ppr = OxmlElement("w:pPr")
            para.insert(0, ppr)
        pstyle = ppr.find("./" + qn("w:pStyle"))
        style_val = pstyle.get(qn("w:val")) if pstyle is not None else ""
        if style_val not in indent_map:
            continue

        for child in list(ppr):
            if local_name(child) in {"tabs", "ind"}:
                ppr.remove(child)

        tabs = OxmlElement("w:tabs")
        tab = OxmlElement("w:tab")
        tab.set(qn("w:val"), "right")
        tab.set(qn("w:leader"), "dot")
        tab.set(qn("w:pos"), "9072")
        tabs.append(tab)
        ppr.append(tabs)

        ind = OxmlElement("w:ind")
        ind.set(qn("w:left"), str(indent_map[style_val]))
        ind.set(qn("w:firstLine"), "0")
        ppr.append(ind)


def create_toc_page(doc: Document, toc_element) -> None:
    add_page_break(doc)
    title = doc.add_paragraph("目 录", style="目录标题")
    set_paragraph_runs(title, "Times New Roman", "黑体", 16, bold=True)
    prepare_toc_element(toc_element)
    mark_toc_dirty(toc_element)
    append_before_body_sectpr(doc, toc_element)


def set_update_fields_on_open(doc: Document) -> None:
    settings = doc.settings._element
    update = settings.find(qn("w:updateFields"))
    if update is None:
        update = OxmlElement("w:updateFields")
        settings.append(update)
    update.set(qn("w:val"), "true")


def clear_footer(footer) -> None:
    for paragraph in footer.paragraphs:
        clear_paragraph(paragraph)


def set_section_page_number_start(section, start: int) -> None:
    sect_pr = section._sectPr
    pg_num = sect_pr.find(qn("w:pgNumType"))
    if pg_num is None:
        pg_num = OxmlElement("w:pgNumType")
        sect_pr.append(pg_num)
    pg_num.set(qn("w:start"), str(start))


def add_page_number_field(paragraph) -> None:
    fld_simple = OxmlElement("w:fldSimple")
    fld_simple.set(qn("w:instr"), "PAGE")

    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rfonts = OxmlElement("w:rFonts")
    rfonts.set(qn("w:ascii"), "SimSun")
    rfonts.set(qn("w:hAnsi"), "SimSun")
    rfonts.set(qn("w:eastAsia"), "SimSun")
    rfonts.set(qn("w:cs"), "SimSun")
    rpr.append(rfonts)

    for tag in ("w:sz", "w:szCs"):
        size = OxmlElement(tag)
        size.set(qn("w:val"), "15")
        rpr.append(size)

    run.append(rpr)
    text = OxmlElement("w:t")
    text.text = "1"
    run.append(text)
    fld_simple.append(run)
    paragraph._element.append(fld_simple)


def add_body_section(doc: Document) -> None:
    doc.add_section(WD_SECTION_START.NEW_PAGE)
    set_page_layout(doc.sections[0])
    set_page_layout(doc.sections[1])
    doc.sections[1].footer.is_linked_to_previous = False
    clear_footer(doc.sections[0].footer)
    clear_footer(doc.sections[1].footer)
    footer = doc.sections[1].footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number_field(footer)
    set_section_page_number_start(doc.sections[1], 1)


def insert_body_title(doc: Document, title_text: str) -> None:
    title = doc.add_paragraph(title_text, style="论文标题")
    set_paragraph_runs(title, "Times New Roman", "黑体", 18, bold=True)
    add_blank_paragraph(doc, "正文")

def paragraph_has_drawing(paragraph) -> bool:
    return bool(paragraph._element.findall(".//" + qn("w:drawing")))


def normalize_numbered_item_text(text: str) -> str:
    text = re.sub(r"^\((\d+)\)\s*", r"（\1）", text.strip())
    text = re.sub(r"^（(\d+)）\s*", r"（\1）", text)
    text = re.sub(r"^([①②③④⑤⑥⑦⑧⑨⑩])\s*", r"\1", text)
    return text


def normalize_heading_text(text: str, level: int) -> str:
    text = text.strip()
    if level == 1:
        text = re.sub(r"^([一二三四五六七八九十]+、)\s*", r"\1", text)
    elif level == 2:
        text = re.sub(r"^（([一二三四五六七八九十]+)）\s*", r"（\1）", text)
    elif level == 3:
        text = re.sub(r"^(\d+\.)\s*", r"\1 ", text)
    return text.strip()


def looks_like_reference(text: str) -> bool:
    return bool(re.match(r"^\[\d+\]", text.strip()))


def looks_like_table_caption(text: str) -> bool:
    return bool(re.match(r"^表\d+\.\d+\s+\S+", text.strip()))


def is_level_three_heading(paragraph, text: str) -> bool:
    style_name = paragraph.style.name if paragraph.style else ""
    if style_name in {"正文三级标题", "Heading 3", "标题 3"}:
        return True
    if not re.match(r"^\d+\.\s*", text):
        return False
    if len(text) > 40 or re.search(r"[。；：!?！？]", text):
        return False
    return True


def is_non_outline_numbered_paragraph(text: str) -> bool:
    return bool(re.match(r"^[（(]\d+[）)]", text) or re.match(r"^[①②③④⑤⑥⑦⑧⑨⑩]", text))


def chinese_numeral_to_int(text: str) -> int:
    mapping = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}
    if text == "十":
        return 10
    if len(text) == 2 and text.startswith("十"):
        return 10 + mapping[text[1]]
    if len(text) == 2 and text.endswith("十"):
        return mapping[text[0]] * 10
    if len(text) == 3 and text[1] == "十":
        return mapping[text[0]] * 10 + mapping[text[2]]
    return mapping.get(text, 0)


def infer_table_title(previous_text: str, chapter_no: int, chapter_index: int) -> str:
    text = previous_text.strip()
    if re.match(r"^[（(]\d+[）)]", text):
        return re.sub(r"^[（(]\d+[）)]\s*", "", text).strip()

    match = re.match(r"^表\d+(?:\.\d+)?给出了(.+?)(设计|设置与判定阈值|。)$", text)
    if match:
        return match.group(1).strip()

    default_titles = {
        (4, 1): "用户表结构",
        (4, 2): "角色表结构",
        (4, 3): "班级信息表结构",
        (4, 4): "班级教师关联表结构",
        (4, 5): "知识点表结构",
        (4, 6): "题目表结构",
        (4, 7): "试卷表结构",
        (4, 8): "试卷日志表结构",
        (4, 9): "试卷题目关联表结构",
        (4, 10): "考试表结构",
        (4, 11): "考试记录表结构",
        (4, 12): "练习记录表结构",
        (4, 13): "答题记录表结构",
        (4, 14): "错题本表结构",
        (6, 1): "后端核心接口测试用例",
        (6, 2): "学生端核心页面测试用例",
        (6, 3): "教师端核心流程测试用例",
        (6, 4): "压力测试场景设置",
    }
    return default_titles.get((chapter_no, chapter_index), "数据表")


def add_table_caption_before(doc: Document, table, caption_text: str) -> None:
    caption = doc.add_paragraph(caption_text, style="表题")
    set_paragraph_runs(caption, "Times New Roman", "宋体", 12)
    table._tbl.addprevious(caption._element)


def mark_table_header_repeat(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    for node in tr_pr.findall(qn("w:tblHeader")):
        tr_pr.remove(node)
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.append(header)


def style_table(table) -> None:
    tbl_pr = table._tbl.tblPr
    tbl_borders = tbl_pr.find(qn("w:tblBorders"))
    if tbl_borders is not None:
        tbl_pr.remove(tbl_borders)
    tbl_borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        edge_el = OxmlElement(f"w:{edge}")
        edge_el.set(qn("w:val"), "single")
        edge_el.set(qn("w:sz"), "8")
        edge_el.set(qn("w:space"), "0")
        edge_el.set(qn("w:color"), "000000")
        tbl_borders.append(edge_el)
    tbl_pr.append(tbl_borders)

    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    if table.rows:
        mark_table_header_repeat(table.rows[0])

    for row in table.rows:
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for paragraph in cell.paragraphs:
                paragraph.style = "正文"
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                paragraph.paragraph_format.first_line_indent = None
                paragraph.paragraph_format.left_indent = None
                paragraph.paragraph_format.right_indent = None
                paragraph.paragraph_format.space_before = Pt(0)
                paragraph.paragraph_format.space_after = Pt(0)
                paragraph.paragraph_format.line_spacing = 1.0
                set_paragraph_runs(paragraph, "SimSun", "宋体", 10.5, bold=False)


def update_figure_references(doc: Document) -> None:
    replacements = {
        "本系统架构图如图所示": "本系统架构图如图4.1所示。",
        "功能模块与技术组件划分图如图2所示。": "功能模块与技术组件划分图如图4.2所示。",
        "下图 3展示了系统整体之间的 E-R 图。": "系统整体 E-R 图如图4.3所示。",
    }
    for paragraph in doc.paragraphs:
        style_name = paragraph.style.name if paragraph.style else ""
        if style_name in FRONT_STYLE_NAMES:
            continue
        for old, new in replacements.items():
            if old in paragraph.text:
                paragraph.text = paragraph.text.replace(old, new)
                paragraph.style = "正文"
                set_paragraph_runs(paragraph, "Times New Roman", "宋体", 12)


def insert_table_captions(doc: Document) -> None:
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    blocks = []
    for child in doc.element.body.iterchildren():
        name = local_name(child)
        if name == "p":
            blocks.append(("p", Paragraph(child, doc)))
        elif name == "tbl":
            blocks.append(("t", Table(child, doc)))

    chapter_no = 0
    chapter_table_counts: defaultdict[int, int] = defaultdict(int)
    previous_text = ""
    body_started = False

    for index, (kind, item) in enumerate(blocks):
        if kind == "p":
            text = item.text.strip()
            if re.match(r"^[一二三四五六七八九十]+、", text):
                body_started = True
                numerals = re.match(r"^([一二三四五六七八九十]+)、", text)
                if numerals:
                    chapter_no = chinese_numeral_to_int(numerals.group(1))
            if text and not looks_like_table_caption(text):
                previous_text = text
            continue

        if not body_started or chapter_no == 0:
            continue

        chapter_table_counts[chapter_no] += 1
        caption_title = infer_table_title(previous_text, chapter_no, chapter_table_counts[chapter_no])
        caption_text = f"表{chapter_no}.{chapter_table_counts[chapter_no]} {caption_title}"
        previous_block = blocks[index - 1] if index > 0 else None
        if previous_block and previous_block[0] == "p" and looks_like_table_caption(previous_block[1].text):
            caption_para = previous_block[1]
            caption_para.text = caption_text
            caption_para.style = "表题"
            caption_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            caption_para.paragraph_format.first_line_indent = None
            caption_para.paragraph_format.left_indent = None
            caption_para.paragraph_format.space_before = Pt(6)
            caption_para.paragraph_format.space_after = Pt(3)
            set_paragraph_runs(caption_para, "Times New Roman", "宋体", 12)
        else:
            add_table_caption_before(doc, item, caption_text)
        style_table(item)

def insert_blank_paragraph_after(paragraph, style_name: str):
    from docx.text.paragraph import Paragraph

    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    new_para = Paragraph(new_p, paragraph._parent)
    new_para.style = style_name
    new_para.paragraph_format.first_line_indent = None
    new_para.paragraph_format.left_indent = None
    new_para.paragraph_format.space_before = Pt(0)
    new_para.paragraph_format.space_after = Pt(0)
    new_para.paragraph_format.line_spacing = 1.5
    return new_para


def ensure_blank_after_heading(doc: Document, heading_text: str, blank_style: str = "正文") -> None:
    paragraphs = list(doc.paragraphs)
    for index, paragraph in enumerate(paragraphs[:-1]):
        if paragraph.text.strip() != heading_text:
            continue
        next_paragraph = paragraphs[index + 1]
        if next_paragraph.text.strip():
            insert_blank_paragraph_after(paragraph, blank_style)
        break


def normalize_body_paragraphs(doc: Document) -> None:
    in_references = False

    for paragraph in doc.paragraphs:
        style_name = paragraph.style.name if paragraph.style else ""
        style_id = paragraph.style.style_id if paragraph.style else ""
        text = paragraph.text.strip()

        if style_name in FRONT_STYLE_NAMES or style_id.startswith("TOC"):
            continue

        if text == "参考文献":
            paragraph.text = "参考文献"
            paragraph.style = "参考文献标题"
            paragraph.paragraph_format.page_break_before = True
            set_paragraph_runs(paragraph, "Times New Roman", "黑体", 16, bold=True)
            in_references = True
            continue

        if in_references:
            if not text:
                paragraph.style = "正文"
                paragraph.paragraph_format.first_line_indent = None
                paragraph.paragraph_format.left_indent = None
                continue
            if text in {"致谢", "附录"}:
                paragraph.style = "参考文献标题"
                paragraph.paragraph_format.page_break_before = True
                set_paragraph_runs(paragraph, "Times New Roman", "黑体", 16, bold=True)
                in_references = False
                continue
            if looks_like_reference(text):
                paragraph.text = re.sub(r"^\[(\d+)\]\s*", r"[\1]  ", text)
                paragraph.style = "参考文献正文"
                paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
                paragraph.paragraph_format.first_line_indent = Pt(-21)
                paragraph.paragraph_format.left_indent = Pt(21)
                paragraph.paragraph_format.line_spacing = 1.5
                if re.search(r"[\u4e00-\u9fff]", paragraph.text):
                    set_paragraph_runs(paragraph, "SimSun", "宋体", 10.5)
                else:
                    set_paragraph_runs(paragraph, "Times New Roman", "Times New Roman", 10.5)
            continue

        if text.startswith("图1 "):
            paragraph.text = "图4.1 智能题库系统架构图"
            text = paragraph.text
        elif text.startswith("图2 "):
            paragraph.text = "图4.2 功能模块与技术组件划分图"
            text = paragraph.text
        elif text.startswith("图三 "):
            paragraph.text = "图4.3 系统E-R图"
            text = paragraph.text

        if style_name == "论文标题":
            set_paragraph_runs(paragraph, "Times New Roman", "黑体", 18, bold=True)
            continue

        if re.match(r"^[一二三四五六七八九十]+、", text):
            paragraph.text = normalize_heading_text(text, 1)
            paragraph.style = "正文一级标题"
            set_paragraph_runs(paragraph, "Times New Roman", "黑体", 16, bold=True)
            continue

        if re.match(r"^（[一二三四五六七八九十]+）", text):
            paragraph.text = normalize_heading_text(text, 2)
            paragraph.style = "正文二级标题"
            set_paragraph_runs(paragraph, "Times New Roman", "楷体", 16, bold=True)
            continue

        if is_level_three_heading(paragraph, text):
            paragraph.text = normalize_heading_text(text, 3)
            paragraph.style = "正文三级标题"
            set_paragraph_runs(paragraph, "Times New Roman", "宋体", 14)
            continue

        if is_non_outline_numbered_paragraph(text) or style_name == "正文四级标题":
            paragraph.text = normalize_numbered_item_text(text)
            paragraph.style = "正文编号项"
            paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            paragraph.paragraph_format.first_line_indent = None
            paragraph.paragraph_format.left_indent = Pt(24)
            paragraph.paragraph_format.space_before = Pt(0)
            paragraph.paragraph_format.space_after = Pt(0)
            paragraph.paragraph_format.line_spacing = 1.5
            set_paragraph_runs(paragraph, "Times New Roman", "宋体", 12)
            continue

        if text.startswith("图4."):
            paragraph.style = "图题"
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.first_line_indent = None
            paragraph.paragraph_format.left_indent = None
            set_paragraph_runs(paragraph, "Times New Roman", "宋体", 12)
            continue

        if looks_like_table_caption(text):
            paragraph.style = "表题"
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.first_line_indent = None
            paragraph.paragraph_format.left_indent = None
            set_paragraph_runs(paragraph, "Times New Roman", "宋体", 12)
            continue

        if paragraph_has_drawing(paragraph):
            paragraph.style = "正文"
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.first_line_indent = None
            paragraph.paragraph_format.left_indent = None
            paragraph.paragraph_format.space_before = Pt(0)
            paragraph.paragraph_format.space_after = Pt(0)
            continue

        paragraph.style = "正文"
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        paragraph.paragraph_format.first_line_indent = Pt(24)
        paragraph.paragraph_format.left_indent = None
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.line_spacing = 1.5
        if not text:
            paragraph.paragraph_format.first_line_indent = None
        set_paragraph_runs(paragraph, "Times New Roman", "宋体", 12)

    ensure_blank_after_heading(doc, "参考文献")


def append_preserved_content(doc: Document, content_elements: list[object]) -> None:
    for element in content_elements:
        append_before_body_sectpr(doc, element)


def choose_input_docx() -> Path:
    if TARGET_DOCX.exists():
        return TARGET_DOCX
    if ORIGINAL_DOCX.exists():
        return ORIGINAL_DOCX
    raise FileNotFoundError(f"未找到可用论文文件：{TARGET_DOCX} / {ORIGINAL_DOCX}")


def backup_target_docx(target_path: Path) -> Path | None:
    if not target_path.exists():
        return None
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = target_path.with_name(f"{target_path.stem}_备份_{timestamp}{target_path.suffix}")
    shutil.copy2(target_path, backup_path)
    return backup_path


def main() -> None:
    input_docx = choose_input_docx()
    backup_path = backup_target_docx(TARGET_DOCX) if input_docx == TARGET_DOCX else None

    doc = Document(str(input_docx))
    front = extract_front_matter(doc)
    toc_sdt, body_content = extract_structure_elements(doc)

    configure_styles(doc)
    clear_body(doc)
    set_page_layout(doc.sections[0])
    set_update_fields_on_open(doc)

    build_title_page(doc, front)
    add_page_break(doc)
    build_abstract_pages(doc, front)
    create_toc_page(doc, toc_sdt)
    add_body_section(doc)
    insert_body_title(doc, str(front["cn_title"]))
    append_preserved_content(doc, body_content)

    update_figure_references(doc)
    insert_table_captions(doc)
    normalize_body_paragraphs(doc)

    doc.save(str(TARGET_DOCX))
    if backup_path is not None:
        print(f"backup: {backup_path}")
    print(f"saved: {TARGET_DOCX}")


if __name__ == "__main__":
    main()
