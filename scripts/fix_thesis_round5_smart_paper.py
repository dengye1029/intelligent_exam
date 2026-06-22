from __future__ import annotations

import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"d:\BaiduNetdiskDownload\intelligent_exam")
SOURCE_DOC = ROOT / "面向智慧课堂的智能题库系统设计与实现_老师批注二次修订版.docx"
OUTPUT_DOC = ROOT / "面向智慧课堂的智能题库系统设计与实现_老师批注二次修订版_智能组卷补充版.docx"
ASSET_DIR = ROOT / "docs" / "论文二次修订素材"
DRAWIO_PATH = ASSET_DIR / "smart-paper-page.drawio"
SMART_PAGE_PNG = ASSET_DIR / "smart-paper-page.png"
SMART_PSEUDO_PNG = ASSET_DIR / "round5_smart_paper_logic.png"


TEXT_MAIN = "#303133"
TEXT_MUTED = "#606266"
BORDER = "#DCDFE6"
BG = "#F5F7FA"
SIDEBAR = "#32465A"
PRIMARY = "#409EFF"
CARD_BG = "#FFFFFF"


def ensure_asset_dir() -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)


def clear_paragraph(paragraph) -> None:
    p = paragraph._element
    for child in list(p):
        if child.tag != qn("w:pPr"):
            p.remove(child)


def set_paragraph_text(paragraph, text: str) -> None:
    clear_paragraph(paragraph)
    paragraph.add_run(text)


def replace_paragraph_with_image(paragraph, image_path: Path, width_cm: float = 14.8) -> None:
    clear_paragraph(paragraph)
    run = paragraph.add_run()
    run.add_picture(str(image_path), width=Cm(width_cm))
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER


def load_font(size: int, bold: bool = False):
    candidates = [
        Path(r"C:\Windows\Fonts\msyhbd.ttc") if bold else Path(r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\msyhbd.ttf") if bold else Path(r"C:\Windows\Fonts\msyh.ttf"),
        Path(r"C:\Windows\Fonts\simhei.ttf") if bold else Path(r"C:\Windows\Fonts\simsun.ttc"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def draw_wrapped_text(draw, text: str, font, x: int, y: int, width: int, fill: str, line_gap: float = 1.55) -> int:
    line_height = int(font.size * line_gap)
    current_y = y
    for raw_line in text.splitlines():
        if not raw_line:
            current_y += line_height
            continue
        buffer = ""
        for char in raw_line:
            candidate = buffer + char
            bbox = draw.textbbox((0, 0), candidate, font=font)
            if bbox[2] - bbox[0] <= width:
                buffer = candidate
            else:
                draw.text((x, current_y), buffer, font=font, fill=fill)
                current_y += line_height
                buffer = char
        if buffer:
            draw.text((x, current_y), buffer, font=font, fill=fill)
            current_y += line_height
    return current_y


def create_code_image(filename: str, title: str, code: str) -> Path:
    width = 1700
    padding = 48
    title_font = load_font(30, bold=True)
    code_font = load_font(24)

    temp = Image.new("RGB", (width, 2800), "#F8FAFC")
    draw = ImageDraw.Draw(temp)
    body_top = padding + 72
    end_y = draw_wrapped_text(draw, code, code_font, padding, body_top, width - padding * 2, "#1F2937")
    height = end_y + padding

    image = Image.new("RGB", (width, height), "#F8FAFC")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((18, 18, width - 18, height - 18), radius=24, outline="#CBD5E1", width=3, fill="#F8FAFC")
    draw.rounded_rectangle((30, 30, width - 30, 100), radius=18, fill="#E2E8F0")
    draw.text((padding, 46), title, font=title_font, fill="#0F172A")
    draw_wrapped_text(draw, code, code_font, padding, body_top, width - padding * 2, "#1F2937")

    output = ASSET_DIR / filename
    image.save(output)
    return output


def draw_round_card(draw, box, radius=10, shadow=True):
    x1, y1, x2, y2 = box
    if shadow:
        draw.rounded_rectangle((x1 + 6, y1 + 8, x2 + 6, y2 + 8), radius=radius, fill="#EEF1F6")
    draw.rounded_rectangle(box, radius=radius, fill=CARD_BG, outline=BORDER, width=1)


def draw_input(draw, label_font, input_font, label, value, x_label, x_input, y, input_w=216, input_h=30):
    draw.text((x_label, y + 6), label, font=label_font, fill=TEXT_MAIN)
    draw.rounded_rectangle((x_input, y, x_input + input_w, y + input_h), radius=4, fill="#FFFFFF", outline=BORDER, width=1)
    if value:
        draw.text((x_input + 10, y + 6), value, font=input_font, fill=TEXT_MUTED)


def create_smart_page_png() -> Path:
    width, height = 1860, 916
    image = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(image)

    title_font = load_font(18, bold=True)
    nav_font = load_font(16)
    small_font = load_font(14)
    label_font = load_font(16)
    value_font = load_font(14)
    card_title_font = load_font(18)
    table_font = load_font(13)
    big_number_font = load_font(20, bold=True)

    # sidebar
    draw.rectangle((0, 0, 186, height), fill=SIDEBAR)
    draw.text((18, 18), "在线练习与测试系统", font=title_font, fill="#FFFFFF")
    menu_items = ["系统首页", "题库管理", "试卷管理", "考试管理", "练习中心", "班级管理"]
    menu_y = 78
    for item in menu_items:
        draw.rounded_rectangle((24, menu_y + 4, 36, menu_y + 16), radius=2, outline="#D7E1EC", width=1)
        draw.text((46, menu_y), item, font=nav_font, fill="#EAF2FB")
        menu_y += 52

    # topbar
    draw.rectangle((186, 0, width, 56), fill="#FFFFFF")
    draw.line((186, 56, width, 56), fill=BORDER, width=1)
    draw.text((1650, 18), "个人中心", font=small_font, fill=PRIMARY)
    draw.text((1718, 18), "退出登录", font=small_font, fill="#F56C6C")
    draw.text((1795, 18), "李老师", font=small_font, fill=TEXT_MAIN)

    # breadcrumb
    draw.text((206, 82), "← 返回", font=label_font, fill=TEXT_MAIN)
    draw.line((266, 86, 266, 104), fill="#D0D3DA", width=1)
    draw.text((286, 82), "新建智能组卷", font=load_font(20), fill=TEXT_MAIN)

    # cards
    left_box = (206, 116, 535, 630)
    right_box = (555, 116, 1840, 630)
    draw_round_card(draw, left_box)
    draw_round_card(draw, right_box)
    draw.line((206, 172, 535, 172), fill=BORDER, width=1)
    draw.line((555, 172, 1840, 172), fill=BORDER, width=1)
    draw.text((225, 138), "组卷条件", font=card_title_font, fill=TEXT_MAIN)
    draw.text((574, 138), "生成结果", font=card_title_font, fill=TEXT_MAIN)

    # left fields
    draw_input(draw, label_font, value_font, "试卷名称", "高一数学诊断卷", 242, 302, 192)
    draw_input(draw, label_font, value_font, "学科", "数学", 258, 302, 240)
    draw_input(draw, label_font, value_font, "目标班级", "高一(2)班", 226, 302, 288)

    draw.text((242, 346), "时长(分)", font=label_font, fill=TEXT_MAIN)
    draw.rounded_rectangle((302, 338, 442, 370), radius=4, fill="#FFFFFF", outline=PRIMARY, width=1)
    draw.line((339, 338, 339, 370), fill=PRIMARY, width=1)
    draw.line((407, 338, 407, 370), fill=PRIMARY, width=1)
    draw.text((316, 346), "−", font=load_font(18), fill=TEXT_MUTED)
    draw.text((364, 346), "90", font=value_font, fill=TEXT_MAIN)
    draw.text((420, 346), "+", font=load_font(18), fill=PRIMARY)

    draw_input(draw, label_font, value_font, "总分", "100", 274, 302, 390)

    draw.text((210, 446), "知识点覆盖要求", font=label_font, fill=TEXT_MAIN)
    draw.rounded_rectangle((302, 438, 518, 520), radius=4, fill="#FFFFFF", outline=BORDER, width=1)
    coverage = "函数基础  4题 × 5分\n三角函数  4题 × 5分\n立体几何  2题 × 10分\n导数应用  2题 × 10分"
    draw_wrapped_text(draw, coverage, value_font, 314, 448, 190, TEXT_MUTED, line_gap=1.45)

    draw.text((260, 548), "目标班级平均正确率", font=small_font, fill=TEXT_MUTED)
    draw.text((414, 545), "62.4%", font=big_number_font, fill=PRIMARY)
    draw.rounded_rectangle((302, 585, 358, 615), radius=4, fill=PRIMARY)
    draw.text((314, 592), "智能生成", font=small_font, fill="#FFFFFF")

    # right top action
    draw.rounded_rectangle((1738, 134, 1818, 158), radius=4, fill=PRIMARY)
    draw.text((1758, 139), "重新生成", font=small_font, fill="#FFFFFF")

    # stats cards
    stat_titles = ["平均正确率", "薄弱知识点数", "已选题数", "总分"]
    stat_values = ["62.4%", "4", "12", "100"]
    stat_x = 580
    for title, value in zip(stat_titles, stat_values):
        draw.rounded_rectangle((stat_x, 196, stat_x + 274, 262), radius=8, fill="#F8FAFC", outline=BORDER, width=1)
        draw.text((stat_x + 18, 210), title, font=small_font, fill=TEXT_MUTED)
        draw.text((stat_x + 18, 230), value, font=load_font(24, bold=True), fill=TEXT_MAIN)
        stat_x += 294

    # results table
    table_x1, table_y1, table_x2, table_y2 = 580, 286, 1810, 590
    draw.rounded_rectangle((table_x1, table_y1, table_x2, table_y2), radius=8, fill="#FFFFFF", outline=BORDER, width=1)
    header_h = 42
    draw.rectangle((table_x1, table_y1, table_x2, table_y1 + header_h), fill="#F5F7FA")
    cols = [
        ("题号", 76),
        ("题型", 110),
        ("知识点", 200),
        ("难度", 90),
        ("分值", 90),
        ("适配说明", 664),
    ]
    current_x = table_x1
    for title, col_w in cols:
        draw.line((current_x, table_y1, current_x, table_y2), fill=BORDER, width=1)
        draw.text((current_x + 12, table_y1 + 12), title, font=table_font, fill=TEXT_MAIN)
        current_x += col_w
    draw.line((table_x2, table_y1, table_x2, table_y2), fill=BORDER, width=1)
    draw.line((table_x1, table_y1 + header_h, table_x2, table_y1 + header_h), fill=BORDER, width=1)

    rows = [
        ("1", "单选题", "函数基础", "2", "5", "匹配班级基础掌握水平，用于稳定得分区间"),
        ("2", "单选题", "函数基础", "2", "5", "优先补足函数基础覆盖数量"),
        ("3", "多选题", "三角函数", "3", "5", "根据近三次练习正确率选择中等难度题目"),
        ("4", "判断题", "立体几何", "3", "10", "对应班级薄弱知识点，适合巩固训练"),
        ("5", "简答题", "导数应用", "4", "10", "用于区分高掌握度学生和中等水平学生"),
    ]
    row_h = 46
    current_y = table_y1 + header_h
    for row in rows:
        current_x = table_x1
        draw.line((table_x1, current_y, table_x2, current_y), fill=BORDER, width=1)
        for value, (_, col_w) in zip(row, cols):
            draw_wrapped_text(draw, value, table_font, current_x + 12, current_y + 12, col_w - 24, TEXT_MUTED, line_gap=1.35)
            current_x += col_w
        current_y += row_h
    draw.line((table_x1, table_y2, table_x2, table_y2), fill=BORDER, width=1)

    SMART_PAGE_PNG.parent.mkdir(parents=True, exist_ok=True)
    image.save(SMART_PAGE_PNG)
    return SMART_PAGE_PNG


def create_drawio_text_cell(root_el, cell_id, value, x, y, w, h, style):
    cell = ET.SubElement(root_el, "mxCell", id=cell_id, value=value, style=style, vertex="1", parent="1")
    ET.SubElement(cell, "mxGeometry", x=str(x), y=str(y), width=str(w), height=str(h), attrib={"as": "geometry"})
    return cell


def create_smart_page_drawio() -> Path:
    mxfile = ET.Element("mxfile", host="app.diagrams.net")
    diagram = ET.SubElement(mxfile, "diagram", id="smartPaperPage", name="第 1 页")
    model = ET.SubElement(
        diagram,
        "mxGraphModel",
        dx="1360",
        dy="900",
        grid="0",
        gridSize="10",
        guides="1",
        tooltips="1",
        connect="1",
        arrows="1",
        fold="1",
        page="1",
        pageScale="1",
        pageWidth="1920",
        pageHeight="1080",
        background="#f5f7fa",
        math="0",
        shadow="0",
    )
    root_el = ET.SubElement(model, "root")
    ET.SubElement(root_el, "mxCell", id="0")
    ET.SubElement(root_el, "mxCell", id="1", parent="0")

    def box(cell_id, value, x, y, w, h, fill="#ffffff", stroke="#dcdfe6", rounded=1, font_size=14, font_style=0):
        style = f"rounded={rounded};whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};fontColor=#303133;fontSize={font_size};fontStyle={font_style};"
        return create_drawio_text_cell(root_el, cell_id, value, x, y, w, h, style)

    # layout
    box("bg_sidebar", "", 0, 0, 186, 916, fill="#32465A", stroke="#32465A")
    box("bg_top", "", 186, 0, 1674, 56, fill="#FFFFFF", stroke="#dcdfe6", rounded=0)
    box("title", "在线练习与测试系统", 18, 14, 150, 28, fill="#32465A", stroke="#32465A", rounded=0, font_size=17, font_style=1)

    menu_items = [
        ("menu1", "系统首页", 46, 78),
        ("menu2", "题库管理", 46, 130),
        ("menu3", "试卷管理", 46, 182),
        ("menu4", "考试管理", 46, 234),
        ("menu5", "练习中心", 46, 286),
        ("menu6", "班级管理", 46, 338),
    ]
    for cell_id, value, x, y in menu_items:
        box(cell_id, value, x, y, 110, 24, fill="#32465A", stroke="#32465A", rounded=0, font_size=14)

    box("user_ops", "个人中心   退出登录   李老师", 1610, 16, 220, 24, fill="#FFFFFF", stroke="#FFFFFF", rounded=0, font_size=12)
    box("breadcrumb", "← 返回    |    新建智能组卷", 206, 78, 220, 28, fill="#f5f7fa", stroke="#f5f7fa", rounded=0, font_size=18)

    box("left_card", "", 206, 116, 329, 514, fill="#FFFFFF", stroke="#dcdfe6", rounded=1)
    box("right_card", "", 555, 116, 1285, 514, fill="#FFFFFF", stroke="#dcdfe6", rounded=1)
    box("left_title", "组卷条件", 225, 136, 120, 24, fill="#FFFFFF", stroke="#FFFFFF", rounded=0, font_size=17)
    box("right_title", "生成结果", 574, 136, 120, 24, fill="#FFFFFF", stroke="#FFFFFF", rounded=0, font_size=17)
    box("regen_btn", "重新生成", 1738, 134, 80, 24, fill="#409EFF", stroke="#409EFF", rounded=1, font_size=12)

    fields = [
        ("试卷名称", "高一数学诊断卷", 192),
        ("学科", "数学", 240),
        ("目标班级", "高一(2)班", 288),
        ("总分", "100", 390),
    ]
    idx = 1
    for label, value, y in fields:
        box(f"label_{idx}", label, 232, y + 4, 70, 22, fill="#FFFFFF", stroke="#FFFFFF", rounded=0, font_size=14)
        box(f"input_{idx}", value, 302, y, 216, 30, fill="#FFFFFF", stroke="#dcdfe6", rounded=1, font_size=13)
        idx += 1
    box("label_duration", "时长(分)", 232, 344, 70, 22, fill="#FFFFFF", stroke="#FFFFFF", rounded=0, font_size=14)
    box("duration_box", "−      90      +", 302, 338, 140, 32, fill="#FFFFFF", stroke="#409EFF", rounded=1, font_size=13)
    box("label_cover", "知识点覆盖要求", 210, 446, 92, 22, fill="#FFFFFF", stroke="#FFFFFF", rounded=0, font_size=14)
    box("cover_box", "函数基础 4题×5分&#xa;三角函数 4题×5分&#xa;立体几何 2题×10分&#xa;导数应用 2题×10分", 302, 438, 216, 82, fill="#FFFFFF", stroke="#dcdfe6", rounded=1, font_size=13)
    box("avg_text", "目标班级平均正确率", 260, 548, 150, 20, fill="#FFFFFF", stroke="#FFFFFF", rounded=0, font_size=12)
    box("avg_value", "62.4%", 414, 542, 70, 28, fill="#FFFFFF", stroke="#FFFFFF", rounded=0, font_size=18, font_style=1)
    box("generate_btn", "智能生成", 302, 585, 56, 30, fill="#409EFF", stroke="#409EFF", rounded=1, font_size=12)

    stat_positions = [580, 874, 1168, 1462]
    stat_titles = ["平均正确率", "薄弱知识点数", "已选题数", "总分"]
    stat_values = ["62.4%", "4", "12", "100"]
    for i, x in enumerate(stat_positions, start=1):
        box(f"stat_box_{i}", "", x, 196, 274, 66, fill="#F8FAFC", stroke="#dcdfe6", rounded=1)
        box(f"stat_title_{i}", stat_titles[i - 1], x + 18, 210, 90, 18, fill="#F8FAFC", stroke="#F8FAFC", rounded=0, font_size=12)
        box(f"stat_value_{i}", stat_values[i - 1], x + 18, 230, 60, 20, fill="#F8FAFC", stroke="#F8FAFC", rounded=0, font_size=20, font_style=1)

    box("table_box", "", 580, 286, 1230, 304, fill="#FFFFFF", stroke="#dcdfe6", rounded=1)
    headers = [
        ("题号", 592, 296, 56),
        ("题型", 668, 296, 80),
        ("知识点", 778, 296, 120),
        ("难度", 978, 296, 70),
        ("分值", 1068, 296, 70),
        ("适配说明", 1158, 296, 160),
    ]
    for text, x, y, w in headers:
        box(f"header_{text}", text, x, y, w, 18, fill="#F5F7FA", stroke="#F5F7FA", rounded=0, font_size=12)

    rows = [
        ("1", "单选题", "函数基础", "2", "5", "匹配班级基础掌握水平"),
        ("2", "单选题", "函数基础", "2", "5", "补足函数基础覆盖数量"),
        ("3", "多选题", "三角函数", "3", "5", "根据正确率选择中等难度"),
        ("4", "判断题", "立体几何", "3", "10", "对应班级薄弱知识点"),
        ("5", "简答题", "导数应用", "4", "10", "用于提升题型区分度"),
    ]
    y = 338
    for idx, row in enumerate(rows, start=1):
        values = [
            (row[0], 592, y, 56),
            (row[1], 668, y, 80),
            (row[2], 778, y, 120),
            (row[3], 978, y, 70),
            (row[4], 1068, y, 70),
            (row[5], 1158, y, 220),
        ]
        for col_idx, (text, x, row_y, w) in enumerate(values, start=1):
            box(f"row_{idx}_{col_idx}", text, x, row_y, w, 18, fill="#FFFFFF", stroke="#FFFFFF", rounded=0, font_size=12)
        y += 46

    tree = ET.ElementTree(mxfile)
    DRAWIO_PATH.write_text(ET.tostring(mxfile, encoding="unicode"), encoding="utf-8")
    return DRAWIO_PATH


def style_new_paragraph(paragraph, style):
    try:
        paragraph.style = style
    except Exception:
        pass
    return paragraph


def insert_text_before(anchor, text: str, style=None):
    p = anchor.insert_paragraph_before(text)
    if style is not None:
        style_new_paragraph(p, style)
    return p


def insert_image_before(anchor, image_path: Path, style=None, width_cm: float = 14.8):
    p = anchor.insert_paragraph_before("")
    if style is not None:
        style_new_paragraph(p, style)
    replace_paragraph_with_image(p, image_path, width_cm=width_cm)
    return p


def build_smart_paper_pseudo() -> Path:
    pseudo = """函数 generateSmartPaperPreview(request):
    if request.subjectId 为空 或 request.targetClassId 为空:
        返回 \"组卷条件不完整\"
    // 第一步：校验学科、目标班级、知识点覆盖要求、总分和考试时长

    classRecords = 查询班级历史作答记录(request.subjectId, request.targetClassId)
    // 第二步：从 exam_record、answer_record 和 question 中汇总目标班级历史表现

    masteryMap = 统计知识点掌握度(classRecords)
    // 第三步：按知识点计算 total、correct、accuracy 和 weakness 指标

    对于 每个 rule 属于 request.coverageRules:
        avgAccuracy = masteryMap[rule.knowledgePointId].accuracy
        if avgAccuracy < 0.4:
            targetDifficulty = 2
        else if avgAccuracy < 0.7:
            targetDifficulty = 3
        else:
            targetDifficulty = 4
        // 第四步：依据班级掌握度推导当前知识点的目标难度

        candidates = 查询题库(
            subjectId = request.subjectId,
            knowledgePointId = rule.knowledgePointId,
            difficultyAround = targetDifficulty
        )
        selected = 按题型比例、题量和分值规则选择题目(
            candidates, rule.questionCount, rule.scorePerQuestion
        )
        paperQuestions 追加 selected
        // 第五步：根据覆盖规则生成候选试题集合

    校验总分与时长(paperQuestions, request.totalScore, request.durationMinutes)
    // 第六步：检查生成结果是否满足教师输入的总分和时长约束

    返回 SmartPaperPreview(paperQuestions)
    // 第七步：输出试卷预览，供教师确认后保存"""
    return create_code_image("round5_smart_paper_logic.png", "智能组卷关键处理逻辑（带注释伪码）", pseudo)


def main() -> None:
    ensure_asset_dir()
    shutil.copyfile(SOURCE_DOC, OUTPUT_DOC)

    create_smart_page_drawio()
    create_smart_page_png()
    build_smart_paper_pseudo()

    doc = Document(OUTPUT_DOC)

    body_style = doc.paragraphs[221].style
    logic_style = doc.paragraphs[223].style
    caption_style = doc.paragraphs[225].style
    algo_style = doc.paragraphs[239].style
    algo_logic_style = doc.paragraphs[244].style
    algo_caption_style = doc.paragraphs[242].style
    image_style = doc.paragraphs[224].style

    exam_logic_label = doc.paragraphs[223]
    stats_heading = doc.paragraphs[226]
    recommend_intro = doc.paragraphs[243]

    # 考试管理模块补充智能组卷扩展说明
    insert_text_before(
        exam_logic_label,
        "为满足教师端智能组卷需求，本文在现有试卷管理链路基础上补充了智能组卷扩展方案。该方案复用现有题库、考试记录与答题记录数据结构，将学科类型、目标班级、知识点覆盖要求、考试时长和总分作为组卷输入条件，并以班级历史正确率、知识点掌握度和题目难度系数作为自动选题依据，先生成试卷预览，再交由教师确认保存。",
        body_style,
    )
    insert_text_before(
        exam_logic_label,
        "在页面交互上，智能组卷页面沿用手动组卷的双栏结构：左侧维护组卷条件，右侧展示生成结果与候选题明细。由于当前系统源码仍以手动组卷为主，论文在此以页面原型和扩展流程的方式进行说明，用于补足 3.2.2 教师端功能需求中的智能组卷能力。",
        body_style,
    )

    # 图5.6 后新增智能组卷页面设计图
    insert_text_before(
        stats_heading,
        "智能组卷页面设计如下，左侧由教师填写组卷边界条件，右侧展示系统生成的试卷预览、知识点覆盖情况和题目适配说明。",
        body_style,
    )
    insert_image_before(stats_heading, SMART_PAGE_PNG, image_style, width_cm=15.5)
    insert_text_before(stats_heading, "图5.7 智能组卷页面设计图", caption_style)

    # 系统关键算法实现中新增智能组卷算法
    insert_text_before(
        recommend_intro,
        "为满足教师端按班级水平自动出题的需求，本文在现有试卷管理与学情分析链路基础上补充了智能组卷算法。该算法的输入包括学科类型、目标班级、知识点覆盖要求、考试时长和总分，输出为一份满足边界条件的试卷预览结果。",
        algo_style,
    )
    insert_text_before(
        recommend_intro,
        "算法实现时，系统先汇总目标班级在指定学科下的历史作答记录，再按知识点统计 total、correct、accuracy 与 weakness 等指标；随后根据知识点平均正确率推导目标难度，从题库中筛选同学科、同知识点且难度接近的候选题，并结合题型比例、题量、分值和时长约束完成试卷组装。该算法属于基于现有数据结构的扩展实现方案。",
        algo_style,
    )
    insert_text_before(recommend_intro, "智能组卷逻辑如下：", algo_logic_style)
    insert_image_before(recommend_intro, SMART_PSEUDO_PNG, image_style)
    insert_text_before(recommend_intro, "图5.13 智能组卷关键处理逻辑", algo_caption_style)

    # 顺延图号
    caption_map = {
        "图5.7 数据统计关键处理逻辑": "图5.8 数据统计关键处理逻辑",
        "图5.8 系统首页数据图": "图5.9 系统首页数据图",
        "图5.9 学生能力雷达图": "图5.10 学生能力雷达图",
        "图5.10 学生练习排名图": "图5.11 学生练习排名图",
        "图5.11 简答题评分关键处理逻辑": "图5.12 简答题评分关键处理逻辑",
        "图5.12 错题推荐关键处理逻辑": "图5.14 错题推荐关键处理逻辑",
        "图5.13 错题推荐图": "图5.15 错题推荐图",
    }
    for p in doc.paragraphs:
        text = p.text.strip()
        if text in caption_map:
            set_paragraph_text(p, caption_map[text])
            style_new_paragraph(p, caption_style)

    doc.save(OUTPUT_DOC)


if __name__ == "__main__":
    main()
