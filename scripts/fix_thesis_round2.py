from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"d:\BaiduNetdiskDownload\intelligent_exam")
DOC_PATH = ROOT / "面向智慧课堂的智能题库系统设计与实现_批注修订版.docx"
ASSET_DIR = ROOT / "docs" / "论文修订素材"
ASSET_DIR.mkdir(parents=True, exist_ok=True)


def clear_paragraph(paragraph) -> None:
    p = paragraph._element
    for child in list(p):
        if child.tag != qn("w:pPr"):
            p.remove(child)


def set_paragraph_text(paragraph, text: str) -> None:
    clear_paragraph(paragraph)
    paragraph.add_run(text)


def replace_paragraph_with_image(paragraph, image_path: Path, width_cm: float = 14.5) -> None:
    clear_paragraph(paragraph)
    run = paragraph.add_run()
    run.add_picture(str(image_path), width=Cm(width_cm))
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER


def load_font(size: int):
    candidates = [
        Path(r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\msyh.ttf"),
        Path(r"C:\Windows\Fonts\simhei.ttf"),
        Path(r"C:\Windows\Fonts\simsun.ttc"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def draw_wrapped_text(draw, text: str, font, x: int, y: int, width: int, fill: str) -> int:
    line_height = int(font.size * 1.55)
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
    title_font = load_font(30)
    code_font = load_font(24)

    temp = Image.new("RGB", (width, 2200), "#F8FAFC")
    draw = ImageDraw.Draw(temp)
    body_top = padding + 60
    end_y = draw_wrapped_text(draw, code, code_font, padding, body_top, width - padding * 2, "#1F2937")
    height = end_y + padding

    image = Image.new("RGB", (width, height), "#F8FAFC")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((18, 18, width - 18, height - 18), radius=24, outline="#CBD5E1", width=3, fill="#F8FAFC")
    draw.rounded_rectangle((30, 30, width - 30, 90), radius=16, fill="#E2E8F0")
    draw.text((padding, 42), title, font=title_font, fill="#0F172A")
    draw_wrapped_text(draw, code, code_font, padding, body_top, width - padding * 2, "#1F2937")

    output = ASSET_DIR / filename
    image.save(output)
    return output


def set_table_row(table, row_idx: int, values: list[str]) -> None:
    row = table.rows[row_idx]
    for idx, value in enumerate(values):
        row.cells[idx].text = value


def main() -> None:
    doc = Document(DOC_PATH)

    # 数据库设计：改为自关联知识目录模型，补齐外键关系
    set_paragraph_text(
        doc.paragraphs[119],
        "数据库的概念结构设计不仅要满足基础增删改查，还要支撑多角色业务与智能分析。为避免学科名称、课程名称以字符串形式重复存储，论文修订稿将知识目录统一建模为自关联的 knowledge_point 表：学科节点、课程节点和叶子知识点节点共用一张目录表，通过 parent_id 与 node_type 形成层级关系；题目表再通过 subject_id、course_id 和 knowledge_point_id 与目录节点建立外键关联。这样既能保证结构规范，也便于按学科、课程和知识点三个层级开展统计与推荐。"
    )
    set_paragraph_text(
        doc.paragraphs[137],
        "说明：knowledge_point 表采用自关联层级目录模型。subject、course 和 point 三类节点共用一张表，parent_id 外键指向上级目录节点；当 node_type=subject 时 parent_id 为空，当 node_type=course 时 parent_id 指向所属学科，当 node_type=point 时 parent_id 指向所属课程。这样可以用主外键关系完整表达“学科—课程—知识点”三级结构。"
    )
    set_paragraph_text(
        doc.paragraphs[140],
        "说明：题目表不再保存无约束的学科名称和课程名称，而是通过 subject_id、course_id 和 knowledge_point_id 三个外键与目录节点关联。其中 subject_id 指向学科节点，course_id 指向课程节点，knowledge_point_id 指向叶子知识点节点。这样既能保证题目归属唯一，也便于按学科/课程统计、分层组卷和个性化推荐。"
    )

    knowledge_table = doc.tables[5]
    set_table_row(knowledge_table, 5, [
        "parent_id",
        "BIGINT",
        "是",
        "上级目录节点 ID，自关联 knowledge_point.id；学科根节点为空，课程节点指向学科节点，知识点节点指向课程节点",
    ])
    set_table_row(knowledge_table, 6, [
        "node_type",
        "VARCHAR(16)",
        "否",
        "目录类型，取值为 subject、course、point，用于区分学科、课程和叶子知识点节点",
    ])

    question_table = doc.tables[6]
    set_table_row(question_table, 9, [
        "knowledge_point_id",
        "BIGINT",
        "是",
        "关联叶子知识点节点 ID，外键关联 knowledge_point.id，要求 node_type=point",
    ])
    set_table_row(question_table, 13, [
        "subject_id",
        "BIGINT",
        "是",
        "关联学科目录节点 ID，外键关联 knowledge_point.id，要求 node_type=subject",
    ])
    set_table_row(question_table, 14, [
        "course_id",
        "BIGINT",
        "是",
        "关联课程目录节点 ID，外键关联 knowledge_point.id，要求 node_type=course",
    ])

    # 统一简答题评分关键逻辑展示格式
    set_paragraph_text(
        doc.paragraphs[234],
        "关键处理逻辑如下（为便于论文阅读，使用带注释的伪代码表示）："
    )

    short_answer_code = """public double evaluateShortAnswer(String userAnswer, String standardAnswer) {
    if (userAnswer == null || standardAnswer == null) {
        return 0.0; // 任一答案为空时直接返回 0 分相似度
    }

    List<String> userTokens = preprocess(userAnswer);
    // 先对学生答案执行 HanLP 分词、去停用词和词项规范化

    List<String> standardTokens = preprocess(standardAnswer);
    // 对标准答案执行同样的预处理，保证比较口径一致

    double similarity = calculateCosineSimilarity(userTokens, standardTokens);
    // 根据两个词项集合构建词频向量并计算余弦相似度

    return similarity; // 把 0~1 的相似度返回给上层判分逻辑
}"""

    image_path = create_code_image(
        "short_answer_logic_v2.png",
        "简答题评分关键处理逻辑（带注释伪代码）",
        short_answer_code,
    )
    replace_paragraph_with_image(doc.paragraphs[235], image_path, width_cm=14.8)
    for idx in range(236, 243):
        clear_paragraph(doc.paragraphs[idx])

    doc.save(DOC_PATH)


if __name__ == "__main__":
    main()
