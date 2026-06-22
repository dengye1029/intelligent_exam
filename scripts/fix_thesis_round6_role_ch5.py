from __future__ import annotations

import copy
import importlib.util
import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.shared import Pt
from docx.text.paragraph import Paragraph


ROOT = Path(r"D:\BaiduNetdiskDownload\intelligent_exam")
SOURCE_DOC = ROOT / "面向智慧课堂的智能题库系统设计与实现_老师批注二次修订版_智能组卷补充版.docx"
OUTPUT_DOC = ROOT / "面向智慧课堂的智能题库系统设计与实现_第五章角色重构格式规范版.docx"
FORMATTER_PATH = ROOT / "scripts" / "reformat_thesis_docx.py"

FIGURE_IMAGE_MAP = {
    "图5.1 登录认证关键处理逻辑": "图5.1 登录认证关键处理逻辑",
    "图5.2 学生端系统页面": "图5.2 学生端系统页面",
    "图5.3 教师端系统页面": "图5.3 教师端系统页面",
    "图5.4 题库管理关键处理逻辑": "图5.4 题库管理关键处理逻辑",
    "图5.5 练习管理关键处理逻辑": "图5.5 练习管理关键处理逻辑",
    "图5.6 考试管理关键处理逻辑": "图5.6 考试管理关键处理逻辑",
    "图5.7 智能组卷页面设计图": "图5.7 智能组卷页面设计图",
    "图5.8 数据统计关键处理逻辑": "图5.8 数据统计关键处理逻辑",
    "图5.9 系统首页数据图": "图5.9 系统首页数据图",
    "图5.10 学生能力雷达图": "图5.10 学生能力雷达图",
    "图5.11 学生练习排名图": "图5.11 学生练习排名图",
    "图5.12 简答题评分关键处理逻辑": "图5.12 简答题评分关键处理逻辑",
    "图5.13 智能组卷关键处理逻辑": "图5.13 智能组卷关键处理逻辑",
    "图5.14 错题推荐关键处理逻辑": "图5.14 错题推荐关键处理逻辑",
    "图5.15 错题推荐图": "图5.15 错题推荐图",
}


def load_formatter():
    spec = importlib.util.spec_from_file_location("thesis_formatter", FORMATTER_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


fmt = load_formatter()


def find_paragraph_index(doc: Document, text: str, start: int = 0) -> int:
    for index in range(start, len(doc.paragraphs)):
        if doc.paragraphs[index].text.strip() == text:
            return index
    raise ValueError(f"未找到段落：{text}")


def delete_paragraph(paragraph) -> None:
    element = paragraph._element
    parent = element.getparent()
    if parent is not None:
        parent.remove(element)


def insert_paragraph_after(anchor, text: str = "", style_name: str = "正文"):
    new_p = OxmlElement("w:p")
    anchor._p.addnext(new_p)
    new_para = Paragraph(new_p, anchor._parent)
    if style_name:
        new_para.style = style_name
    if text:
        new_para.text = text
    return new_para


def insert_image_after(anchor, image_element):
    clone = copy.deepcopy(image_element)
    anchor._p.addnext(clone)
    return Paragraph(clone, anchor._parent)


def capture_figure_images(doc: Document) -> dict[str, object]:
    images: dict[str, object] = {}
    for caption in FIGURE_IMAGE_MAP:
        caption_index = find_paragraph_index(doc, caption)
        image_para = doc.paragraphs[caption_index - 1]
        if not fmt.paragraph_has_drawing(image_para):
            raise RuntimeError(f"图题前未找到图片段落：{caption}")
        images[caption] = copy.deepcopy(image_para._p)
    return images


def add_figure_block(anchor, image_element, caption: str):
    image_para = insert_image_after(anchor, image_element)
    caption_para = insert_paragraph_after(image_para, caption, "图题")
    return caption_para


def build_chapter_five(doc: Document) -> None:
    figure_images = capture_figure_images(doc)
    ch5_index = find_paragraph_index(doc, "五、系统详细实现")
    ch6_index = find_paragraph_index(doc, "六、系统测试", start=ch5_index + 1)

    original_paragraphs = list(doc.paragraphs)
    for index in range(ch6_index - 1, ch5_index, -1):
        delete_paragraph(original_paragraphs[index])

    anchor = doc.paragraphs[ch5_index]

    anchor = insert_paragraph_after(
        anchor,
        "本章结合系统在学生端与教师端的真实业务链路，对核心功能的代码实现过程进行说明。叙述重点放在前端页面、控制器、服务层与数据落库之间的调用关系，不再按照功能模块分别展开。",
        "正文",
    )

    anchor = insert_paragraph_after(anchor, "（一）学生端实现", "正文二级标题")

    anchor = insert_paragraph_after(anchor, "1. 登录与身份恢复实现", "正文三级标题")
    anchor = insert_paragraph_after(
        anchor,
        "学生端认证入口由 Login.vue、AuthController、UserServiceImpl 和 JwtAuthenticationFilter 共同构成。前端将用户名和密码封装为 LoginDto 提交到 /api/auth/login，控制器接收请求后调用 UserServiceImpl.login 完成用户查询、密码校验和最近登录时间更新，并把 userId、username 和 role 写入 HttpSession。这一过程决定了学生后续访问练习、考试和报告接口时所使用的身份上下文。",
        "正文",
    )
    anchor = insert_paragraph_after(
        anchor,
        "登录成功后，前端路由守卫与 /auth/me 接口负责登录态回填；后端每次请求进入时，JwtAuthenticationFilter 都会从会话中读取用户信息，再组装 UsernamePasswordAuthenticationToken 写入 SecurityContextHolder。因此，学生端并不是在每个业务接口里重复校验账号，而是复用了统一的认证恢复链路。",
        "正文",
    )
    anchor = insert_paragraph_after(anchor, "登录认证关键处理逻辑如图5.1所示。", "正文")
    anchor = add_figure_block(anchor, figure_images["图5.1 登录认证关键处理逻辑"], "图5.1 登录认证关键处理逻辑")
    anchor = insert_paragraph_after(anchor, "学生登录后的系统主界面如图5.2所示。", "正文")
    anchor = add_figure_block(anchor, figure_images["图5.2 学生端系统页面"], "图5.2 学生端系统页面")

    anchor = insert_paragraph_after(anchor, "2. 在线练习与错题巩固实现", "正文三级标题")
    anchor = insert_paragraph_after(
        anchor,
        "学生进入练习页后，Practice.vue 会把 mode、knowledgePointIds 和 onlyUnmastered 等参数提交到 /api/practices/start。PracticeController 从会话中读取 userId 后调用 PracticeServiceImpl.createPractice，先写入 Practice 记录，再根据随机练习、专项练习和错题练习三种模式分别调用 QuestionService 或 WrongBookService 生成题目集合。这样，练习入口参数、练习主记录和题目来源在一次请求中被串联起来。",
        "正文",
    )
    anchor = insert_paragraph_after(
        anchor,
        "作答阶段的核心处理集中在 PracticeController.submit。该方法先读取 Question 实体，再按题型进入不同判分分支：单选题、判断题直接比对标准答案，多选题转为集合后再比较，简答题则交由 ScoringServiceImpl 计算相似度。判分完成后，系统同步写入 AnswerRecord，在达到结束条件时回写 Practice.finishedAt，并根据正误结果调用 WrongBookServiceImpl.addWrongQuestion 或 recordCorrectAnswer 更新 wrong_book。",
        "正文",
    )
    anchor = insert_paragraph_after(anchor, "练习主链路的关键处理逻辑如图5.5所示。", "正文")
    anchor = add_figure_block(anchor, figure_images["图5.5 练习管理关键处理逻辑"], "图5.5 练习管理关键处理逻辑")
    anchor = insert_paragraph_after(
        anchor,
        "在练习闭环之外，错题巩固功能继续复用这批行为数据。练习报告接口会聚合 AnswerRecord、Question 和 KnowledgePoint 生成知识点正确率分析；getWrongQuestions 负责按“仅看未掌握题目”和“限定知识点”等条件筛选错题；getRecommendedQuestions 则基于近期错题知识点推荐同知识点题目。论文在此基础上进一步补充了错题推荐的扩展逻辑，即把错题次数、最近答错时间、掌握状态与难度适配系数纳入推荐分值，用于描述更细粒度的推荐策略。",
        "正文",
    )
    anchor = insert_paragraph_after(anchor, "错题推荐的扩展处理逻辑与推荐结果示意分别如图5.14和图5.15所示。", "正文")
    anchor = add_figure_block(anchor, figure_images["图5.14 错题推荐关键处理逻辑"], "图5.14 错题推荐关键处理逻辑")
    anchor = add_figure_block(anchor, figure_images["图5.15 错题推荐图"], "图5.15 错题推荐图")

    anchor = insert_paragraph_after(anchor, "3. 在线考试与结果反馈实现", "正文三级标题")
    anchor = insert_paragraph_after(
        anchor,
        "学生进入考试详情页时，ExamDetail.vue 会向后端请求考试基本信息和试卷明细。后端由 ExamServiceImpl.getExamDetail 调用 paperService.getPaperDetail 动态拼装题目列表，前端则在页面内维护倒计时、答案缓存和答题卡状态。由于考试是否对学生可见取决于 exam.targetClass 与当前班级的匹配结果，因此学生端拿到的是按班级动态过滤后的考试数据，而不是预先生成的独立试卷副本。",
        "正文",
    )
    anchor = insert_paragraph_after(
        anchor,
        "交卷请求提交到 /api/exams/{id}/submit 后，ExamServiceImpl.submitExam 会先校验考试是否存在、当前学生是否重复交卷，再按照试卷明细逐题读取题型、标准答案和分值，完成客观题自动判分与答题记录写入。处理结果统一落入 exam_record 和 answer_record，两张表既支撑学生查看成绩与答题详情，也为后续统计分析提供原始数据来源。",
        "正文",
    )
    anchor = insert_paragraph_after(
        anchor,
        "简答题评分链路嵌入在这一提交过程中。ScoringServiceImpl.evaluateShortAnswer 先校验输入，再调用 preprocess 完成 HanLP 分词、停用词过滤和词项规范化，随后由 getTermFrequencyMap 构建学生答案与标准答案的词频向量，并在 calculateCosineSimilarity 中计算点积、模长与最终相似度。业务层拿到相似度后，再由 submitExam 或 PracticeController.submit 按阈值决定是否给分；若考试开启人工批改，则自动评分仅保留为参考信息，最终成绩仍以教师确认结果为准。",
        "正文",
    )
    anchor = insert_paragraph_after(anchor, "简答题自动评分的关键处理逻辑如图5.12所示。", "正文")
    anchor = add_figure_block(anchor, figure_images["图5.12 简答题评分关键处理逻辑"], "图5.12 简答题评分关键处理逻辑")

    anchor = insert_paragraph_after(anchor, "4. 学习分析与个性化反馈实现", "正文三级标题")
    anchor = insert_paragraph_after(
        anchor,
        "学生端的学习反馈不是从独立统计表直接读取，而是基于练习记录、考试记录和答题明细的聚合结果生成。DashboardController 调用 DashboardServiceImpl.getStats 后，服务层会先划定本周时间范围，再分别查询已完成 Practice、已提交 ExamRecord 和对应 AnswerRecord，进而计算本周练习正确率、本周学习时长和连续学习天数。",
        "正文",
    )
    anchor = insert_paragraph_after(
        anchor,
        "在个人分析场景中，系统进一步把答题得分、知识点正确率和历史成绩序列组织为前端图表所需的数据结构。学生能力雷达图来自知识点维度的正确率汇总，历史趋势与练习报告则建立在 exam_record.total_score、Practice 完成记录及知识点分析结果之上。这样，学生端形成了“登录—练习/考试—反馈—再练习”的闭环。",
        "正文",
    )
    anchor = insert_paragraph_after(anchor, "学生个人能力分析页面如图5.10所示。", "正文")
    anchor = add_figure_block(anchor, figure_images["图5.10 学生能力雷达图"], "图5.10 学生能力雷达图")

    anchor = insert_paragraph_after(anchor, "（二）教师端实现", "正文二级标题")

    anchor = insert_paragraph_after(anchor, "1. 教师端入口与题库维护实现", "正文三级标题")
    anchor = insert_paragraph_after(
        anchor,
        "教师端入口复用了与学生端一致的认证链路，但在会话中额外依赖 role 字段区分可见菜单与可访问接口。教师登录完成后，前端通过路由守卫恢复登录状态，再根据角色装配题库管理、试卷管理、考试管理、班级管理和统计分析等页面入口。因此，教师端首页实际上是统一认证机制在教学组织场景下的延伸。",
        "正文",
    )
    anchor = insert_paragraph_after(
        anchor,
        "题库维护由 Question.vue、QuestionController 和 QuestionService 共同完成。前端组件负责维护分页数据、筛选条件和弹窗表单，并根据单选、多选、判断和简答四类题型动态组装 answer 与 optionsJson；后端分页查询时使用 QueryWrapper 按知识点、难度、题型和题干关键字拼接条件，保存和更新时直接接收 Question 实体，删除时进入 QuestionServiceImpl.deleteQuestion 同步清理 paper_question、answer_record 和 wrong_book 中的关联数据。题库主数据的稳定性由此得到保证。",
        "正文",
    )
    anchor = insert_paragraph_after(anchor, "教师端主界面和题库管理关键处理逻辑分别如图5.3和图5.4所示。", "正文")
    anchor = add_figure_block(anchor, figure_images["图5.3 教师端系统页面"], "图5.3 教师端系统页面")
    anchor = add_figure_block(anchor, figure_images["图5.4 题库管理关键处理逻辑"], "图5.4 题库管理关键处理逻辑")

    anchor = insert_paragraph_after(anchor, "2. 手动组卷与智能组卷扩展实现", "正文三级标题")
    anchor = insert_paragraph_after(
        anchor,
        "当前系统中已落地的组卷方式是教师手动组卷。PaperEdit.vue 将试卷名称、科目、时长、描述以及题目列表封装为 PaperDTO 提交给 PaperController；服务层在 PaperServiceImpl 中先保存 paper 主体，再保存 paper_question 关联明细，记录题目编号、显示顺序和分值。这样的实现方式把试卷结构维护在关联表中，避免了对题库原始题目数据的重复改写。",
        "正文",
    )
    anchor = insert_paragraph_after(
        anchor,
        "为满足教师端智能组卷需求，论文在现有试卷管理链路基础上补充了智能组卷扩展方案。该方案复用现有题库、考试记录与答题记录数据结构，将学科类型、目标班级、知识点覆盖要求、考试时长和总分作为组卷输入条件，并以班级历史正确率、知识点掌握度和题目难度系数作为自动选题依据，先生成试卷预览，再交由教师确认保存。由于当前系统源码仍以手动组卷为主，论文中的智能组卷内容仍以页面原型和伪码设计的形式呈现。",
        "正文",
    )
    anchor = insert_paragraph_after(
        anchor,
        "在算法处理上，系统先汇总目标班级在指定学科下的历史作答记录，再按知识点统计 total、correct、accuracy 与 weakness 等指标；随后根据知识点平均正确率推导目标难度，从题库中筛选同学科、同知识点且难度接近的候选题，并结合题型比例、题量、分值和时长约束完成试卷预览。该实现属于基于现有数据结构的扩展实现方案，而不是当前源码中的既有后端能力。",
        "正文",
    )
    anchor = insert_paragraph_after(anchor, "智能组卷页面设计图与关键处理逻辑分别如图5.7和图5.13所示。", "正文")
    anchor = add_figure_block(anchor, figure_images["图5.7 智能组卷页面设计图"], "图5.7 智能组卷页面设计图")
    anchor = add_figure_block(anchor, figure_images["图5.13 智能组卷关键处理逻辑"], "图5.13 智能组卷关键处理逻辑")

    anchor = insert_paragraph_after(anchor, "3. 考试发布、阅卷与成绩管理实现", "正文三级标题")
    anchor = insert_paragraph_after(
        anchor,
        "教师创建考试时，ExamController.save 会把 paperId、targetClass、needsManualGrading 等字段写入 exam 表，用于确定试卷来源、目标班级和批改策略。系统并不会为每个学生预生成独立考试副本，而是在学生访问考试详情时按班级动态匹配可见考试。这一设计减少了冗余数据，也方便教师在考试发布阶段统一维护考试配置。",
        "正文",
    )
    anchor = insert_paragraph_after(
        anchor,
        "考试结束后，阅卷与成绩回写继续沿用同一条数据链路。ExamServiceImpl.submitExam 完成自动判分后，把总分和作答明细写入 exam_record 与 answer_record；若开启人工批改，getManualGradingDetail 会汇总待批改的简答题，saveManualGrading 负责校验教师录入分数、重算总分并刷新状态。学生成绩查询、班级统计以及后续排行，都建立在这两张记录表之上。",
        "正文",
    )
    anchor = insert_paragraph_after(anchor, "考试管理的关键处理逻辑如图5.6所示。", "正文")
    anchor = add_figure_block(anchor, figure_images["图5.6 考试管理关键处理逻辑"], "图5.6 考试管理关键处理逻辑")

    anchor = insert_paragraph_after(anchor, "4. 班级学情统计与可视化实现", "正文三级标题")
    anchor = insert_paragraph_after(
        anchor,
        "教师端统计分析模块的核心不在页面绘制，而在后端聚合逻辑。DashboardController 调用 DashboardServiceImpl.getStats 后，服务层会根据时间范围查询 Practice、ExamRecord 和 AnswerRecord，再计算本周练习正确率、本周学习时长、连续学习天数等首页指标。这里的统计值并非数据库独立字段，而是对教学行为记录按需计算得到。",
        "正文",
    )
    anchor = insert_paragraph_after(
        anchor,
        "在班级分析维度，成绩分布来自 ExamRecord.totalScore 的分段聚合，趋势图来自 submitTime 与 totalScore 的序列组合，题型对比数据则由试卷题型满分与 AnswerRecord.score 汇总后共同生成。教师端首页据此展示总体教学概览，学生练习排名等列表也由同一批聚合结果驱动。",
        "正文",
    )
    anchor = insert_paragraph_after(anchor, "统计分析关键处理逻辑、系统首页数据图和学生练习排名图分别如图5.8、图5.9和图5.11所示。", "正文")
    anchor = add_figure_block(anchor, figure_images["图5.8 数据统计关键处理逻辑"], "图5.8 数据统计关键处理逻辑")
    anchor = add_figure_block(anchor, figure_images["图5.9 系统首页数据图"], "图5.9 系统首页数据图")
    anchor = add_figure_block(anchor, figure_images["图5.11 学生练习排名图"], "图5.11 学生练习排名图")


FIGURE_CAPTION_RE = re.compile(r"^图\s*(\d+\.\d+)\s*(.+)$")


def normalize_figure_captions(doc: Document) -> None:
    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        match = FIGURE_CAPTION_RE.match(text)
        if not match:
            continue
        paragraph.text = f"图{match.group(1)} {match.group(2).strip()}"
        paragraph.style = "图题"
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.first_line_indent = None
        paragraph.paragraph_format.left_indent = None
        paragraph.paragraph_format.space_before = Pt(3)
        paragraph.paragraph_format.space_after = Pt(6)
        fmt.set_paragraph_runs(paragraph, "Times New Roman", "宋体", 12)


TABLE_CAPTION_RE = re.compile(r"^表\d+\.\d+\s+.+$")


def normalize_table_captions(doc: Document) -> None:
    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if not TABLE_CAPTION_RE.match(text):
            continue
        paragraph.style = "表题"
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.first_line_indent = None
        paragraph.paragraph_format.left_indent = None
        paragraph.paragraph_format.space_before = Pt(6)
        paragraph.paragraph_format.space_after = Pt(3)
        fmt.set_paragraph_runs(paragraph, "Times New Roman", "宋体", 12)


def normalize_document_format(doc: Document) -> None:
    fmt.configure_styles(doc)
    for section in doc.sections:
        fmt.set_page_layout(section)
    fmt.set_update_fields_on_open(doc)
    fmt.normalize_body_paragraphs(doc)
    normalize_figure_captions(doc)
    normalize_table_captions(doc)


def verify_output(doc: Document) -> None:
    texts = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    required_headings = [
        "（一）学生端实现",
        "（二）教师端实现",
        "1. 登录与身份恢复实现",
        "2. 在线练习与错题巩固实现",
        "3. 在线考试与结果反馈实现",
        "4. 学习分析与个性化反馈实现",
        "1. 教师端入口与题库维护实现",
        "2. 手动组卷与智能组卷扩展实现",
        "3. 考试发布、阅卷与成绩管理实现",
        "4. 班级学情统计与可视化实现",
    ]
    for heading in required_headings:
        if heading not in texts:
            raise RuntimeError(f"缺少预期标题：{heading}")

    forbidden = {
        "（一）登录认证模块实现",
        "（二）题库管理模块实现",
        "（三）练习管理模块实现",
        "（四）考试管理模块实现",
        "（五）数据统计与可视化模块实现",
        "（六）系统关键算法实现",
    }
    for item in forbidden:
        if item in texts:
            raise RuntimeError(f"仍存在旧的模块化标题：{item}")

    figure_captions = [t for t in texts if re.match(r"^图5\.\d+\s+", t)]
    if len(figure_captions) != 15:
        raise RuntimeError(f"第五章图题数量异常：{len(figure_captions)}")


def main() -> None:
    doc = Document(str(SOURCE_DOC))
    fmt.configure_styles(doc)
    build_chapter_five(doc)
    normalize_document_format(doc)
    verify_output(doc)
    doc.save(str(OUTPUT_DOC))
    print(f"saved: {OUTPUT_DOC}")


if __name__ == "__main__":
    main()



