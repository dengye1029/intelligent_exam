from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement

ROOT = Path(r"d:\BaiduNetdiskDownload\intelligent_exam")
DOC_PATH = ROOT / "面向智慧课堂的智能题库系统设计与实现_批注修订版.docx"


def resize_table(table, rows: int) -> None:
    while len(table.rows) > rows:
        table._tbl.remove(table.rows[-1]._tr)
    while len(table.rows) < rows:
        table.add_row()


def fill_table(table, data: list[list[str]]) -> None:
    resize_table(table, len(data))
    for r, row in enumerate(data):
        for c, value in enumerate(row):
            table.rows[r].cells[c].text = value


def add_table_after(doc: Document, paragraph, data: list[list[str]], style_name: str):
    table = doc.add_table(rows=len(data), cols=len(data[0]))
    table.style = style_name
    for r, row in enumerate(data):
        for c, value in enumerate(row):
            table.rows[r].cells[c].text = value
    paragraph._p.addnext(table._tbl)
    return table


def find_paragraph(doc: Document, text: str):
    for p in doc.paragraphs:
        if p.text.strip() == text:
            return p
    raise ValueError(f"Paragraph not found: {text}")


def main() -> None:
    doc = Document(DOC_PATH)

    # 更新数据库设计说明文字
    find_paragraph(doc, "数据库的概念结构设计不仅要满足基础增删改查，还要支撑多角色业务与智能分析。为避免学科名称、课程名称以字符串形式重复存储，论文修订稿将知识目录统一建模为自关联的 knowledge_point 表：学科节点、课程节点和叶子知识点节点共用一张目录表，通过 parent_id 与 node_type 形成层级关系；题目表再通过 subject_id、course_id 和 knowledge_point_id 与目录节点建立外键关联。这样既能保证结构规范，也便于按学科、课程和知识点三个层级开展统计与推荐。").text = \
        "数据库的概念结构设计不仅要满足基础增删改查，还要支撑多角色业务与智能分析。为使学科、课程、知识点和题目之间的关系更清晰，论文修订稿采用独立主数据表设计：学科信息存放于 subject 表，课程信息存放于 course 表，course.subject_id 外键关联 subject.id；知识点信息存放于 knowledge_point 表，knowledge_point.course_id 外键关联 course.id；题目表再通过 course_id 与 knowledge_point_id 建立关联。这样既避免了名称字段重复存储，也能用主外键关系完整表达“学科—课程—知识点—题目”的链路。"

    # 重写现有两张表：table5 -> subject, table6 -> course
    subject_data = [
        ["字段名", "类型", "是否为空", "说明"],
        ["id", "BIGINT", "否", "主键，自增"],
        ["name", "VARCHAR(64)", "否", "学科名称，如数学、英语"],
        ["code", "VARCHAR(32)", "是", "学科编码，便于唯一标识与检索"],
        ["description", "TEXT", "是", "学科描述"],
        ["created_at", "DATETIME", "是", "创建时间，默认当前时间"],
        ["updated_at", "DATETIME", "是", "更新时间，默认当前时间，更新时自动刷新"],
    ]
    fill_table(doc.tables[5], subject_data)

    course_data = [
        ["字段名", "类型", "是否为空", "说明"],
        ["id", "BIGINT", "否", "主键，自增"],
        ["subject_id", "BIGINT", "否", "所属学科 ID，外键关联 subject.id"],
        ["name", "VARCHAR(64)", "否", "课程名称，如高等数学、大学英语"],
        ["code", "VARCHAR(32)", "是", "课程编码，便于检索与唯一标识"],
        ["description", "TEXT", "是", "课程描述"],
        ["created_at", "DATETIME", "是", "创建时间，默认当前时间"],
        ["updated_at", "DATETIME", "是", "更新时间，默认当前时间，更新时自动刷新"],
    ]
    fill_table(doc.tables[6], course_data)

    # 重写已有段落为学科表与课程表
    find_paragraph(doc, "（5）知识点表（knowledge_point）").text = "（5）学科表（subject）"
    find_paragraph(doc, "表4.5 知识点表（knowledge_point）").text = "表4.5 学科表（subject）"
    find_paragraph(doc, "说明：knowledge_point 表采用自关联层级目录模型。subject、course 和 point 三类节点共用一张表，parent_id 外键指向上级目录节点；当 node_type=subject 时 parent_id 为空，当 node_type=course 时 parent_id 指向所属学科，当 node_type=point 时 parent_id 指向所属课程。这样可以用主外键关系完整表达“学科—课程—知识点”三级结构。"
                  ).text = "说明：subject 表保存学科主数据，是课程和题库组织的最上层实体。后续课程表通过 subject_id 外键关联该表，从而保证每门课程都能追溯到唯一学科。"

    find_paragraph(doc, "（6）题目表（question）").text = "（6）课程表（course）"
    find_paragraph(doc, "表4.6 题目表（question）").text = "表4.6 课程表（course）"
    find_paragraph(doc, "说明：题目表不再保存无约束的学科名称和课程名称，而是通过 subject_id、course_id 和 knowledge_point_id 三个外键与目录节点关联。其中 subject_id 指向学科节点，course_id 指向课程节点，knowledge_point_id 指向叶子知识点节点。这样既能保证题目归属唯一，也便于按学科/课程统计、分层组卷和个性化推荐。"
                  ).text = "说明：course 表通过 subject_id 外键关联 subject.id，每门课程只归属于一个学科。知识点表和题目表再继续关联课程表，从而形成清晰的多表外键链路。"

    # 在试卷表之前插入知识点表与题目表
    paper_item = find_paragraph(doc, "（7）试卷表（paper）")
    item_style = paper_item.style
    caption_style = find_paragraph(doc, "表4.7 试卷表（paper）").style
    body_style = find_paragraph(doc, "说明：course 表通过 subject_id 外键关联 subject.id，每门课程只归属于一个学科。知识点表和题目表再继续关联课程表，从而形成清晰的多表外键链路。").style
    table_style = doc.tables[5].style

    kp_item = paper_item.insert_paragraph_before("（7）知识点表（knowledge_point）", style=item_style)
    kp_caption = paper_item.insert_paragraph_before("表4.7 知识点表（knowledge_point）", style=caption_style)
    kp_expl = paper_item.insert_paragraph_before(
        "说明：knowledge_point 表通过 course_id 外键关联 course.id，每个知识点只归属于一门课程。学科信息可沿 course.subject_id 继续追溯到 subject 表，从而形成“学科—课程—知识点”的标准外键链路。",
        style=body_style,
    )

    q_item = paper_item.insert_paragraph_before("（8）题目表（question）", style=item_style)
    q_caption = paper_item.insert_paragraph_before("表4.8 题目表（question）", style=caption_style)
    q_expl = paper_item.insert_paragraph_before(
        "说明：question 表通过 course_id 与 knowledge_point_id 分别关联课程与知识点，其中 knowledge_point_id 指向具体知识点，course_id 用于直接限定题目所属课程，并与 knowledge_point.course_id 保持一致。题目所属学科可通过 course.subject_id 继续关联到 subject 表。",
        style=body_style,
    )

    kp_data = [
        ["字段名", "类型", "是否为空", "说明"],
        ["id", "BIGINT", "否", "主键，自增"],
        ["course_id", "BIGINT", "否", "所属课程 ID，外键关联 course.id"],
        ["name", "VARCHAR(100)", "否", "知识点名称"],
        ["description", "TEXT", "是", "知识点描述"],
        ["created_at", "DATETIME", "是", "创建时间，默认当前时间"],
    ]
    add_table_after(doc, kp_caption, kp_data, table_style.name)

    question_data = [
        ["字段名", "类型", "是否为空", "说明"],
        ["id", "BIGINT", "否", "主键，自增"],
        ["content", "TEXT", "否", "题干内容"],
        ["options_json", "TEXT", "是", "题目选项，JSON 格式存储"],
        ["answer", "VARCHAR(255)", "否", "标准答案"],
        ["analysis", "TEXT", "是", "题目解析"],
        ["difficulty", "TINYINT", "否", "难度等级，业务上按 1 至 5 使用"],
        ["type", "VARCHAR(20)", "否", "题型，取值包括 single、multi、judge、short"],
        ["score", "INT", "否", "默认分值，默认 5"],
        ["course_id", "BIGINT", "否", "所属课程 ID，外键关联 course.id"],
        ["knowledge_point_id", "BIGINT", "是", "关联知识点 ID，外键关联 knowledge_point.id"],
        ["creator_id", "BIGINT", "是", "创建人用户 ID"],
        ["created_at", "DATETIME", "是", "创建时间，默认当前时间"],
        ["updated_at", "DATETIME", "是", "更新时间，默认当前时间，更新时自动刷新"],
    ]
    add_table_after(doc, q_caption, question_data, table_style.name)

    # 顺延后续表号与编号
    replacements = {
        "（7）试卷表（paper）": "（9）试卷表（paper）",
        "表4.7 试卷表（paper）": "表4.9 试卷表（paper）",
        "（8）试卷日志表（paper_log）": "（10）试卷日志表（paper_log）",
        "表4.8 试卷日志表（paper_log）": "表4.10 试卷日志表（paper_log）",
        "（9）试卷题目关联表（paper_question）": "（11）试卷题目关联表（paper_question）",
        "表4.9 试卷题目关联表（paper_question）": "表4.11 试卷题目关联表（paper_question）",
        "（10）考试表（exam）": "（12）考试表（exam）",
        "表4.10 考试表（exam）": "表4.12 考试表（exam）",
        "（11）考试记录表（exam_record）": "（13）考试记录表（exam_record）",
        "表4.11 考试记录表（exam_record）": "表4.13 考试记录表（exam_record）",
        "（12）练习记录表（practice）": "（14）练习记录表（practice）",
        "表4.12 练习记录表（practice）": "表4.14 练习记录表（practice）",
        "（13）答题记录表（answer_record）": "（15）答题记录表（answer_record）",
        "表4.13 答题记录表（answer_record）": "表4.15 答题记录表（answer_record）",
        "（14）错题本表（wrong_book）": "（16）错题本表（wrong_book）",
        "表4.14 错题本表（wrong_book）": "表4.16 错题本表（wrong_book）",
    }
    for p in doc.paragraphs:
        text = p.text.strip()
        if text in replacements:
            p.text = replacements[text]

    doc.save(DOC_PATH)


if __name__ == "__main__":
    main()
