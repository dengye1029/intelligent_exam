from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"d:\BaiduNetdiskDownload\intelligent_exam")
SOURCE_DOC = ROOT / "面向智慧课堂的智能题库系统设计与实现-老师批注.docx"
OUTPUT_DOC = ROOT / "面向智慧课堂的智能题库系统设计与实现_老师批注二次修订版.docx"
ASSET_DIR = ROOT / "docs" / "论文二次修订素材"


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


def replace_paragraph_with_image(paragraph, image_path: Path, width_cm: float = 14.6) -> None:
    clear_paragraph(paragraph)
    run = paragraph.add_run()
    run.add_picture(str(image_path), width=Cm(width_cm))
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER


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


def find_paragraph_exact(doc: Document, text: str):
    for p in doc.paragraphs:
        if p.text.strip() == text:
            return p
    raise ValueError(f"Paragraph not found: {text}")


def next_table_element(paragraph):
    element = paragraph._p.getnext()
    while element is not None and element.tag != qn("w:tbl"):
        element = element.getnext()
    if element is None:
        raise ValueError(f"No table found after paragraph: {paragraph.text}")
    return element


def replace_table_after_paragraph(doc: Document, paragraph, data: list[list[str]]) -> None:
    old_tbl = next_table_element(paragraph)
    style = doc.tables[0].style
    for table in doc.tables:
        if table._tbl == old_tbl:
            style = table.style
            break

    new_table = doc.add_table(rows=len(data), cols=len(data[0]))
    new_table.style = style
    fill_table(new_table, data)
    paragraph._p.addnext(new_table._tbl)
    old_tbl.getparent().remove(old_tbl)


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

    temp = Image.new("RGB", (width, 2600), "#F8FAFC")
    draw = ImageDraw.Draw(temp)
    body_top = padding + 70
    end_y = draw_wrapped_text(draw, code, code_font, padding, body_top, width - padding * 2, "#1F2937")
    height = end_y + padding

    image = Image.new("RGB", (width, height), "#F8FAFC")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((18, 18, width - 18, height - 18), radius=24, outline="#CBD5E1", width=3, fill="#F8FAFC")
    draw.rounded_rectangle((30, 30, width - 30, 98), radius=18, fill="#E2E8F0")
    draw.text((padding, 46), title, font=title_font, fill="#0F172A")
    draw_wrapped_text(draw, code, code_font, padding, body_top, width - padding * 2, "#1F2937")

    output = ASSET_DIR / filename
    image.save(output)
    return output


def build_code_images() -> dict[str, Path]:
    ensure_asset_dir()

    login_code = """public Result login(LoginDto loginDto, HttpSession session) {
    QueryWrapper<User> queryWrapper = new QueryWrapper<>();
    queryWrapper.eq(\"username\", loginDto.getUsername());
    User user = baseMapper.selectOne(queryWrapper);
    // 先根据用户名查询用户实体

    if (user == null || !user.getPassword().equals(loginDto.getPassword())) {
        return Result.error(\"401\", \"账号或密码错误\");
        // 账号不存在或密码不匹配时直接返回
    }

    user.setLastLoginAt(LocalDateTime.now());
    updateById(user); // 更新最近登录时间
    session.setAttribute(\"userId\", user.getId());
    session.setAttribute(\"username\", user.getUsername());
    session.setAttribute(\"role\", user.getRole());
    // 把身份信息写入 HttpSession 供后续过滤器恢复认证上下文
}"""

    question_code = """@GetMapping
public Result list(Integer page, Integer pageSize, Long knowledgePointId,
        Integer difficulty, String type, String content) {
    QueryWrapper<Question> queryWrapper = new QueryWrapper<>();
    if (knowledgePointId != null) {
        queryWrapper.eq(\"knowledge_point_id\", knowledgePointId);
        // 按知识点过滤题目
    }
    if (difficulty != null) {
        queryWrapper.eq(\"difficulty\", difficulty);
        // 按难度筛选
    }
    if (StringUtils.hasText(content)) {
        queryWrapper.like(\"content\", content);
        // 支持题干关键字查询
    }
    return Result.success(questionService.page(pageInfo, queryWrapper));
}

@Transactional
public boolean deleteQuestion(Long id) {
    paperQuestionMapper.delete(new QueryWrapper<PaperQuestion>().eq(\"question_id\", id));
    answerRecordMapper.delete(new QueryWrapper<AnswerRecord>().eq(\"question_id\", id));
    wrongBookMapper.delete(new QueryWrapper<WrongBook>().eq(\"question_id\", id));
    return removeById(id); // 最后再删除题目主体
}"""

    practice_code = """public Result<Map<String, Object>> createPractice(Long userId, String mode,
        List<Long> knowledgePointIds, Boolean onlyUnmastered) {
    Practice practice = new Practice();
    practice.setUserId(userId);
    practice.setMode(mode);
    practice.setCreatedAt(LocalDateTime.now());
    save(practice); // 先写入练习头记录

    if (\"special\".equals(mode) && knowledgePointIds != null && !knowledgePointIds.isEmpty()) {
        questions = questionService.getRandomQuestionsByKnowledgePoints(10, knowledgePointIds);
        // 专项练习按知识点抽题
    } else if (\"wrong\".equals(mode)) {
        Long kpId = knowledgePointIds == null || knowledgePointIds.isEmpty() ? null : knowledgePointIds.get(0);
        questions = wrongBookService.getWrongQuestions(userId, onlyUnmastered, kpId, 10);
        // 错题练习从 wrong_book 中读取题目
    } else {
        questions = questionService.getRandomQuestions(10);
        // 随机练习直接从题库抽题
    }
}"""

    exam_code = """public Result submitExam(Long id, Long userId, Map<Long, String> answers) {
    Map<String, Object> paperDetail = paperService.getPaperDetail(exam.getPaperId());
    List<Map<String, Object>> questions = (List<Map<String, Object>>) paperDetail.get(\"questions\");
    // 学生试卷明细并不是预生成副本，而是按 paperId 动态拼装

    for (Map<String, Object> qMap : questions) {
        String type = (String) qMap.get(\"type\");
        String standardAnswer = (String) qMap.get(\"answer\");
        String userAnswer = answers.get((Long) qMap.get(\"questionId\"));
        // 逐题读取题型、标准答案和学生答案

        if (\"short\".equals(type) && !needsManual) {
            double similarity = scoringService.evaluateShortAnswer(userAnswer, standardAnswer);
            // 简答题在自动评分场景下先计算相似度
        }
        answerRecordService.save(record);
        // 每道题都落一条 answer_record 明细
    }
    examRecordService.save(examRecord); // 最后写入 exam_record 头记录
}"""

    stats_code = """List<Practice> weeklyPractices = practiceMapper.selectList(new QueryWrapper<Practice>()
        .eq(\"user_id\", userId).ge(\"created_at\", weekStart).le(\"created_at\", weekEnd)
        .isNotNull(\"finished_at\"));
// 先读取本周已完成练习

List<AnswerRecord> answers = answerRecordMapper.selectList(new QueryWrapper<AnswerRecord>()
        .in(\"record_id\", practiceIds).eq(\"record_type\", \"PRACTICE\"));
long correctCount = answers.stream()
        .filter(a -> a.getIsCorrect() != null && a.getIsCorrect() == 1)
        .count();
double accuracy = answers.isEmpty() ? 0.0 : (double) correctCount / answers.size() * 100;
// 由答题明细聚合本周练习正确率

long practiceMinutes = ChronoUnit.MINUTES.between(p.getCreatedAt(), p.getFinishedAt());
long examMinutes = ChronoUnit.MINUTES.between(e.getCreatedAt(), e.getSubmitTime());
// 学习时长来自练习与考试记录的时间差

studyDates.add(p.getFinishedAt().toLocalDate());
studyDates.add(e.getSubmitTime().toLocalDate());
// 连续学习天数来自有效学习日期集合
"""

    short_answer_code = """public double evaluateShortAnswer(String userAnswer, String standardAnswer) {
    if (userAnswer == null || standardAnswer == null) {
        return 0.0; // 输入为空时直接返回 0 分相似度
    }

    List<String> userTokens = preprocess(userAnswer);
    List<String> standardTokens = preprocess(standardAnswer);
    // preprocess 对答案执行 HanLP 分词、停用词过滤和词项规范化

    return calculateCosineSimilarity(userTokens, standardTokens);
    // 把预处理结果交给 calculateCosineSimilarity 计算余弦相似度
}

private Map<String, Integer> getTermFrequencyMap(List<String> tokens) {
    // 按词项出现次数构造词频向量，供点积和模长计算使用
}"""

    return {
        "login": create_code_image("round4_login_logic.png", "登录认证关键处理逻辑", login_code),
        "question": create_code_image("round4_question_logic.png", "题库管理关键处理逻辑", question_code),
        "practice": create_code_image("round4_practice_logic.png", "练习管理关键处理逻辑", practice_code),
        "exam": create_code_image("round4_exam_logic.png", "考试管理关键处理逻辑", exam_code),
        "stats": create_code_image("round4_stats_logic.png", "数据统计关键处理逻辑", stats_code),
        "short_answer": create_code_image("round4_short_answer_logic.png", "简答题评分关键处理逻辑", short_answer_code),
    }


def main() -> None:
    ensure_asset_dir()
    shutil.copyfile(SOURCE_DOC, OUTPUT_DOC)

    doc = Document(OUTPUT_DOC)
    images = build_code_images()

    set_paragraph_text(
        doc.paragraphs[119],
        "数据库的概念结构设计不仅要满足基础增删改查，还要支撑多角色业务与智能分析。结合本轮教师批注，论文对题库主数据结构作进一步规范：学科信息独立存放于 subject 表，知识点信息存放于 knowledge_point 表，knowledge_point.subject_id 外键关联 subject.id；题目表再通过 question.knowledge_point_id 外键关联 knowledge_point.id。这样即可用“学科—知识点—题目”的三表链式关系表达题目归属，同时避免使用学科名称、课程名称等冗余字符串字段。"
    )

    subject_data = [
        ["字段名", "类型", "是否为空", "说明"],
        ["id", "BIGINT", "否", "主键，自增"],
        ["name", "VARCHAR(64)", "否", "学科名称，如数学、英语"],
        ["code", "VARCHAR(32)", "是", "学科编码，便于唯一标识与检索"],
        ["description", "TEXT", "是", "学科描述"],
        ["created_at", "DATETIME", "是", "创建时间，默认当前时间"],
        ["updated_at", "DATETIME", "是", "更新时间，默认当前时间，更新时自动刷新"],
    ]
    replace_table_after_paragraph(doc, find_paragraph_exact(doc, "表4.5 学科表（subject）"), subject_data)

    knowledge_data = [
        ["字段名", "类型", "是否为空", "说明"],
        ["id", "BIGINT", "否", "主键，自增"],
        ["subject_id", "BIGINT", "否", "所属学科 ID，外键关联 subject.id"],
        ["name", "VARCHAR(100)", "否", "知识点名称"],
        ["description", "TEXT", "是", "知识点描述"],
        ["created_at", "DATETIME", "是", "创建时间，默认当前时间"],
        ["updated_at", "DATETIME", "是", "更新时间，默认当前时间，更新时自动刷新"],
    ]
    replace_table_after_paragraph(doc, find_paragraph_exact(doc, "表4.7 知识点表（knowledge_point）"), knowledge_data)

    question_data = [
        ["字段名", "类型", "是否为空", "说明"],
        ["id", "BIGINT", "否", "主键，自增"],
        ["content", "TEXT", "否", "题干内容"],
        ["options_json", "TEXT", "是", "题目选项，JSON 格式存储"],
        ["answer", "VARCHAR(255)", "否", "标准答案"],
        ["analysis", "TEXT", "是", "题目解析"],
        ["difficulty", "TINYINT", "否", "难度等级，业务上按 1 至 5 使用"],
        ["type", "VARCHAR(20)", "否", "题型，取值包括 single、multi、judge、short"],
        ["score", "INT", "否", "默认分值"],
        ["knowledge_point_id", "BIGINT", "否", "关联知识点 ID，外键关联 knowledge_point.id"],
        ["creator_id", "BIGINT", "是", "创建人用户 ID"],
        ["created_at", "DATETIME", "是", "创建时间，默认当前时间"],
        ["updated_at", "DATETIME", "是", "更新时间，默认当前时间，更新时自动刷新"],
    ]
    fill_table(doc.tables[7], question_data)

    set_paragraph_text(
        doc.paragraphs[137],
        "说明：subject 表保存题库的学科主数据，用于统一维护题目所属的学科范围。知识点表通过 subject_id 外键关联该表，从而保证每个知识点都能追溯到唯一学科。"
    )
    set_paragraph_text(
        doc.paragraphs[140],
        "说明：knowledge_point 表通过 subject_id 外键关联 subject.id，每个知识点只归属于一个学科。题目表再通过 knowledge_point_id 关联知识点，从而形成“学科—知识点—题目”的三表外键链路。"
    )
    set_paragraph_text(
        doc.paragraphs[143],
        "说明：question 表只保留 knowledge_point_id 作为题库主数据关联键，不再冗余保存学科名称、课程名称等字符串字段。题目所属学科可沿 question.knowledge_point_id -> knowledge_point.subject_id 继续追溯到 subject 表。"
    )

    renumber_map = {
        "（7）知识点表（knowledge_point）": "（6）知识点表（knowledge_point）",
        "表4.7 知识点表（knowledge_point）": "表4.6 知识点表（knowledge_point）",
        "（8）题目表（question）": "（7）题目表（question）",
        "表4.8 题目表（question）": "表4.7 题目表（question）",
        "（9）试卷表（paper）": "（8）试卷表（paper）",
        "表4.9 试卷表（paper）": "表4.8 试卷表（paper）",
        "（10）试卷日志表（paper_log）": "（9）试卷日志表（paper_log）",
        "表4.10 试卷日志表（paper_log）": "表4.9 试卷日志表（paper_log）",
        "（11）试卷题目关联表（paper_question）": "（10）试卷题目关联表（paper_question）",
        "表4.11 试卷题目关联表（paper_question）": "表4.10 试卷题目关联表（paper_question）",
        "（12）考试表（exam）": "（11）考试表（exam）",
        "表4.12 考试表（exam）": "表4.11 考试表（exam）",
        "（13）考试记录表（exam_record）": "（12）考试记录表（exam_record）",
        "表4.13 考试记录表（exam_record）": "表4.12 考试记录表（exam_record）",
        "（14）练习记录表（practice）": "（13）练习记录表（practice）",
        "表4.14 练习记录表（practice）": "表4.13 练习记录表（practice）",
        "（15）答题记录表（answer_record）": "（14）答题记录表（answer_record）",
        "表4.15 答题记录表（answer_record）": "表4.14 答题记录表（answer_record）",
        "（16）错题本表（wrong_book）": "（15）错题本表（wrong_book）",
        "表4.16 错题本表（wrong_book）": "表4.15 错题本表（wrong_book）",
    }
    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if text in renumber_map:
            set_paragraph_text(paragraph, renumber_map[text])

    set_paragraph_text(
        doc.paragraphs[165],
        "说明：user_id + question_id 组合唯一，确保同一用户同一道题在错题本中只保留一条记录。错题本不重复存储学科和知识点字段，而是通过 wrong_book.question_id -> question.id -> knowledge_point.id -> subject.id 追溯题目所属学科与知识点。当前系统已在练习提交链路中通过 PracticeController.submit 调用 WrongBookServiceImpl.addWrongQuestion 和 recordCorrectAnswer 更新 wrong_book；若扩展到考试场景，可在交卷或批改完成后依据 exam_record、answer_record、question、knowledge_point 和 subject 的关联结果生成错题沉淀逻辑。"
    )

    set_paragraph_text(
        doc.paragraphs[167],
        "关键流程包括按知识点组织的在线练习、在线考试与批改、错题巩固与推荐三部分，共同支撑学生学习反馈、教师教学组织和后续学情分析。"
    )
    set_paragraph_text(
        doc.paragraphs[169],
        "在线练习流程从学生选择练习模式和知识点开始。系统先根据随机练习、专项练习或错题练习构造题目集合，再在学生逐题提交答案后按题型完成判分，将结果写入答题记录，并在答错时同步更新错题本。当前版本已经实现随机、专项和错题三类练习；若进一步引入根据学生历史表现动态调整难度的机制，则属于在现有练习链路上的扩展设计。"
    )
    set_paragraph_text(
        doc.paragraphs[176],
        "错题巩固与推荐流程以练习作答记录为基础。当前实现中，学生答错后由 WrongBookServiceImpl 维护 wrong_book 的 wrong_count、last_wrong_time、status、correct_count 和 last_practice_time；学生进入错题练习时，可按知识点筛选题目，也可只抽取未掌握错题进行针对性训练。练习报告阶段，系统已实现根据近期错题涉及的知识点推荐同知识点题目；至于结合正确率、错题次数、时间衰减、掌握状态与难度适配计算推荐分值的做法，本文将其作为在现有推荐链路上的扩展设计给出。"
    )
    set_paragraph_text(
        doc.paragraphs[188],
        "其中，X 和 Y 分别对应 preprocess 预处理后得到的学生答案词项集合与标准答案词项集合在 getTermFrequencyMap 中构造出的词频向量；Σ(xi * yi) 以及两个模长由 calculateCosineSimilarity 在遍历 allTerms 时逐项累加得到；evaluateShortAnswer 再把相似度结果返回给 PracticeController.submit 或 ExamServiceImpl.submitExam 进行阈值判定。这样一来，公式中的向量、点积和模长都能与程序中的实际数据对象一一对应。"
    )

    set_paragraph_text(
        doc.paragraphs[196],
        "本章不再按页面操作顺序描述系统，而是按照“前端组件发起请求—控制器解析参数—服务层处理业务—实体表落库或聚合返回”的代码执行链路展开，重点说明题库、练习、考试、统计和智能评分等模块如何在 Vue、Spring Boot、MyBatis-Plus 与 MySQL 之间协同完成。"
    )

    set_paragraph_text(doc.paragraphs[200], "关键处理逻辑如下：")
    replace_paragraph_with_image(doc.paragraphs[201], images["login"])
    set_paragraph_text(
        doc.paragraphs[202],
        "图5.1对应的代码先完成用户名与密码校验，再把 userId、username 和 role 写入 HttpSession。后续请求进入 JwtAuthenticationFilter 时，可继续从会话中恢复认证信息并写入 SecurityContextHolder。"
    )
    set_paragraph_text(doc.paragraphs[203], "图5.1 登录认证关键处理逻辑")
    set_paragraph_text(doc.paragraphs[205], "图5.2 学生端系统页面")
    set_paragraph_text(doc.paragraphs[207], "图5.3 教师端系统页面")

    set_paragraph_text(doc.paragraphs[211], "关键处理逻辑如下：")
    replace_paragraph_with_image(doc.paragraphs[212], images["question"])
    set_paragraph_text(
        doc.paragraphs[213],
        "图5.4中的代码体现了题库管理的核心实现：查询接口按知识点、难度、题型和题干关键字构造 QueryWrapper；删除操作则先清理 paper_question、answer_record 和 wrong_book 中的关联数据，再删除题目主体。"
    )
    set_paragraph_text(doc.paragraphs[214], "图5.4 题库管理关键处理逻辑")

    set_paragraph_text(
        doc.paragraphs[216],
        "练习管理模块的代码实现由 Practice.vue、PracticeController 和 PracticeServiceImpl 组成。前端把 mode、knowledgePointIds 和 onlyUnmastered 等参数提交到 /api/practices/start；控制器读取会话中的 userId 后调用 createPractice 先写入 Practice 记录，再按随机、专项、错题三种模式分别调用 QuestionService 或 WrongBookService 生成题目集合。当前源码中已落地的练习生成方式仅包含随机练习、专项练习和错题练习。"
    )
    set_paragraph_text(
        doc.paragraphs[217],
        "答题提交集中在 PracticeController.submit。该方法读取 Question 实体后根据题型执行答案比对或简答题相似度计算，并把判分结果写入 AnswerRecord；当答题数达到阈值时再回写 Practice.finishedAt。若学生答错，WrongBookServiceImpl.addWrongQuestion 会按 user_id + question_id 维护 wrong_book；若答对，则由 recordCorrectAnswer 更新 correct_count 与 last_practice_time。/api/practices/{id}/report 最后聚合 AnswerRecord 与 Question、KnowledgePoint 数据生成知识点正确率分析，并调用 getRecommendedQuestions 返回同知识点推荐。若后续要做到根据学习情况动态组练习，可在现有链路上扩展自适应选题策略，但该部分在论文中作为设计补充给出。"
    )
    set_paragraph_text(doc.paragraphs[218], "关键处理逻辑如下：")
    replace_paragraph_with_image(doc.paragraphs[219], images["practice"])
    set_paragraph_text(
        doc.paragraphs[220],
        "图5.5展示了练习管理的关键代码链路：先保存 Practice 头记录，再按模式生成题目；提交答案后统一落 AnswerRecord，并在 wrong_book 中追加错题或更新练习状态。"
    )
    set_paragraph_text(doc.paragraphs[221], "图5.5 练习管理关键处理逻辑")

    set_paragraph_text(
        doc.paragraphs[223],
        "考试管理模块的代码实现可分为试卷生成、试卷分发和交卷批改三个环节。试卷生成由 PaperEdit.vue 提交 PaperDTO 至 PaperController，再在 PaperServiceImpl 中先保存 paper 主体，再保存 paper_question 关联明细，这一过程属于教师手动选题组卷的落地实现。考试分发则由 ExamController.save 将 paperId、targetClass、needsManualGrading 等字段写入 exam 表，系统并不为每个学生预生成独立试卷副本，而是在学生访问考试时按班级动态匹配可见考试。"
    )
    set_paragraph_text(
        doc.paragraphs[224],
        "学生进入考试详情页后，ExamServiceImpl.getExamDetail 会调用 paperService.getPaperDetail 动态拼装试卷题目明细；交卷时 submitExam 再逐题判分，统一写入 exam_record 与 answer_record。若开启人工批改，getManualGradingDetail 负责汇总待批改简答题，saveManualGrading 负责校验教师录入分数、重算总分并刷新状态。需要说明的是，智能组卷和考试错题自动归集并非当前源码中的既有实现，本论文将其作为基于现有数据结构可继续扩展的设计方案说明。"
    )
    set_paragraph_text(doc.paragraphs[225], "关键处理逻辑如下：")
    replace_paragraph_with_image(doc.paragraphs[226], images["exam"])
    set_paragraph_text(
        doc.paragraphs[227],
        "图5.6中的代码体现了考试模块的核心实现：考试记录先按 paperId 动态读取题目明细，再逐题执行自动判分或待批处理，最后分别写入 exam_record 和 answer_record 两类记录。"
    )
    set_paragraph_text(doc.paragraphs[228], "图5.6 考试管理关键处理逻辑")

    set_paragraph_text(
        doc.paragraphs[230],
        "数据统计与可视化模块的实现重点在于后端聚合逻辑。DashboardController 调用 DashboardServiceImpl.getStats 后，服务层先按周时间范围查询 Practice、ExamRecord 和 AnswerRecord，再计算首页所需的本周练习正确率、本周学习时长和连续学习天数。这里的统计结果都不是数据库中的独立字段，而是对行为记录按需聚合后的计算结果。"
    )
    set_paragraph_text(
        doc.paragraphs[231],
        "其中，本周练习正确率来自已完成 Practice 对应的 AnswerRecord.isCorrect 汇总；本周学习时长由 Practice.createdAt/finishedAt 与 ExamRecord.createdAt/submitTime 的时间差累加得到；连续学习天数来自练习完成日期与考试提交日期去重后的连续计数。教师端的成绩分布来自 ExamRecord.totalScore 分段统计，趋势图来自 ExamRecord.submitTime 与 totalScore 序列，题型对比数据则由试卷题型满分与 AnswerRecord.score 汇总后共同生成。"
    )
    set_paragraph_text(doc.paragraphs[232], "关键处理逻辑如下：")
    replace_paragraph_with_image(doc.paragraphs[233], images["stats"])
    set_paragraph_text(
        doc.paragraphs[234],
        "图5.7给出了首页统计的核心聚合过程：系统先读取本周练习与考试记录，再从 AnswerRecord 中统计正确题数，同时依据记录时间差和学习日期集合计算学习时长与连续学习天数。"
    )
    set_paragraph_text(doc.paragraphs[235], "图5.7 数据统计关键处理逻辑")
    set_paragraph_text(doc.paragraphs[237], "图5.8 学生能力雷达图")
    set_paragraph_text(doc.paragraphs[239], "图5.9 学生练习排名图")

    set_paragraph_text(
        doc.paragraphs[241],
        "系统关键算法实现聚焦简答题评分。ScoringServiceImpl.evaluateShortAnswer 先校验输入，再调用 preprocess 完成 HanLP 分词、停用词过滤和词项规范化；随后通过 getTermFrequencyMap 构建学生答案与标准答案的词频向量，再在 calculateCosineSimilarity 中计算点积、模长与最终相似度。业务层拿到相似度后，由 PracticeController.submit 或 ExamServiceImpl.submitExam 按阈值决定是否给分；若考试开启人工批改，则自动评分只保留为辅助信息，最终成绩仍以教师确认为准。"
    )
    set_paragraph_text(doc.paragraphs[242], "关键处理逻辑如下：")
    replace_paragraph_with_image(doc.paragraphs[243], images["short_answer"])
    set_paragraph_text(
        doc.paragraphs[244],
        "图5.10中的代码与前文算法说明一一对应：preprocess 负责分词预处理，getTermFrequencyMap 负责词频向量构建，calculateCosineSimilarity 负责点积与模长计算，业务层再依据 scoring.threshold.similarity 完成阈值判定，并在需要时转入人工批改流程。"
    )
    set_paragraph_text(doc.paragraphs[245], "图5.10 简答题评分关键处理逻辑")

    doc.save(OUTPUT_DOC)


if __name__ == "__main__":
    main()
