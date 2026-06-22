from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"d:\BaiduNetdiskDownload\intelligent_exam")
SOURCE_DOC = ROOT / "面向智慧课堂的智能题库系统设计与实现.docx"
OUTPUT_DOC = ROOT / "面向智慧课堂的智能题库系统设计与实现_批注修订版.docx"
ASSET_DIR = ROOT / "docs" / "论文修订素材"


def ensure_asset_dir() -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)


def clear_paragraph(paragraph) -> None:
    """Remove paragraph content but keep paragraph properties/style."""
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


def load_font(size: int) -> ImageFont.FreeTypeFont:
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


def draw_wrapped_text(draw: ImageDraw.ImageDraw, text: str, font, x: int, y: int, width: int, fill: str) -> int:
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

    temp = Image.new("RGB", (width, 2000), "#F8FAFC")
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


def centered_text(draw: ImageDraw.ImageDraw, text: str, font, box, fill: str) -> None:
    bbox = draw.multiline_textbbox((0, 0), text, font=font, spacing=8, align="center")
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = box[0] + (box[2] - box[0] - text_w) / 2
    y = box[1] + (box[3] - box[1] - text_h) / 2
    draw.multiline_text((x, y), text, font=font, fill=fill, spacing=8, align="center")


def create_role_diagram() -> Path:
    width, height = 1800, 1050
    image = Image.new("RGB", (width, height), "#FCFCFD")
    draw = ImageDraw.Draw(image)
    title_font = load_font(38)
    header_font = load_font(30)
    body_font = load_font(24)

    draw.text((60, 40), "智能题库功能结构图（角色分层）", font=title_font, fill="#0F172A")
    columns = [
        ("学生端", "#E8F1FF", (80, 140, 560, 760), [
            "课程选择与练习入口",
            "随机/专项/错题/推荐练习",
            "在线考试与即时反馈",
            "错题本与掌握状态维护",
            "知识点画像与学习建议",
        ]),
        ("教师端", "#ECFDF3", (660, 140, 1140, 760), [
            "按学科课程维护题库",
            "手动组卷与智能组卷",
            "考试发布与人工批改",
            "班级学情诊断与分层教学",
            "针对性练习干预",
        ]),
        ("管理员端", "#FFF7ED", (1240, 140, 1720, 760), [
            "用户与角色管理",
            "班级与课程主数据维护",
            "知识点目录维护",
            "评分阈值与推荐参数维护",
            "系统配置与日志审计",
        ]),
    ]

    for title, color, box, items in columns:
        draw.rounded_rectangle(box, radius=28, outline="#94A3B8", width=3, fill=color)
        draw.rounded_rectangle((box[0] + 24, box[1] + 24, box[2] - 24, box[1] + 90), radius=18, fill="#FFFFFF")
        centered_text(draw, title, header_font, (box[0] + 24, box[1] + 24, box[2] - 24, box[1] + 90), "#0F172A")

        y = box[1] + 120
        for item in items:
            item_box = (box[0] + 36, y, box[2] - 36, y + 88)
            draw.rounded_rectangle(item_box, radius=18, outline="#CBD5E1", width=2, fill="#FFFFFF")
            centered_text(draw, item, body_font, item_box, "#1F2937")
            y += 104

    common_box = (140, 820, 1660, 980)
    draw.rounded_rectangle(common_box, radius=26, outline="#64748B", width=3, fill="#F1F5F9")
    centered_text(
        draw,
        "公共服务层：认证与权限 | 学科-课程-知识点建模 | 智能评分 | 学情诊断 | 推荐引擎 | MySQL数据存储",
        body_font,
        common_box,
        "#0F172A",
    )

    output = ASSET_DIR / "role_function_diagram.png"
    image.save(output)
    return output


def add_table_row(table, values: list[str]) -> None:
    row = table.add_row()
    for idx, value in enumerate(values):
        row.cells[idx].text = value


def build_images() -> dict[str, Path]:
    login_code = """public Result login(LoginDto loginDto, HttpSession session) {
    QueryWrapper<User> wrapper = new QueryWrapper<>();
    wrapper.eq(\"username\", loginDto.getUsername()); // 按账号查询用户
    User user = baseMapper.selectOne(wrapper);

    if (user == null) {
        return Result.error(\"401\", \"用户不存在\"); // 账号不存在时直接返回
    }
    if (!user.getPassword().equals(loginDto.getPassword())) {
        return Result.error(\"401\", \"密码错误\"); // 密码校验失败
    }

    session.setAttribute(\"userId\", user.getId());       // 写入用户编号
    session.setAttribute(\"username\", user.getUsername()); // 写入用户名
    session.setAttribute(\"role\", user.getRole());       // 写入角色供权限过滤器使用
    return Result.success(user);
}"""

    question_code = """public Result listQuestions(String subjectName, String courseName,
        Long knowledgePointId, Integer difficulty, String type, String content) {
    QueryWrapper<Question> wrapper = new QueryWrapper<>();
    if (StringUtils.hasText(subjectName)) {
        wrapper.eq(\"subject_name\", subjectName); // 先限定学科范围
    }
    if (StringUtils.hasText(courseName)) {
        wrapper.eq(\"course_name\", courseName);   // 再限定具体课程
    }
    if (knowledgePointId != null) {
        wrapper.eq(\"knowledge_point_id\", knowledgePointId); // 关联课程下知识点
    }
    if (difficulty != null) {
        wrapper.eq(\"difficulty\", difficulty);    // 按难度过滤题目
    }
    return Result.success(questionService.page(pageInfo, wrapper));
}"""

    practice_code = """public Result startPractice(Long userId, String mode, String courseName,
        List<Long> knowledgePointIds, Boolean onlyUnmastered) {
    savePracticeRecord(userId, mode, courseName); // 先写入本次练习记录

    if (\"special\".equals(mode)) {
        return pickCourseQuestions(courseName, knowledgePointIds); // 课程内专项练习
    }
    if (\"wrong\".equals(mode)) {
        return pickWrongQuestions(userId, courseName, knowledgePointIds,
                onlyUnmastered); // 错题巩固并支持未掌握筛选
    }
    return pickAdaptiveRandomQuestions(userId, courseName); // 根据学生水平调节随机难度
}"""

    exam_code = """for (QuestionItem item : paperQuestions) {
    String userAnswer = answers.get(item.getQuestionId());
    int earnedScore = 0;

    if (\"short\".equals(item.getType())) {
        if (needsManual) {
            earnedScore = 0; // 开启人工批改时先保留待批状态
        } else {
            double similarity = evaluateShortAnswer(userAnswer, item.getAnswer());
            if (similarity >= threshold) {
                earnedScore = item.getScore(); // 相似度达阈值则给满分
            }
        }
    } else {
        earnedScore = gradeObjectiveQuestion(item, userAnswer); // 客观题直接判分
    }

    totalScore += earnedScore; // 累加总分
    saveAnswerRecord(item.getQuestionId(), userAnswer, earnedScore);
}"""

    stats_code = """List<Practice> weeklyPractices = loadWeeklyPractices(userId); // 读取本周已完成练习
List<AnswerRecord> answers = loadPracticeAnswers(weeklyPractices); // 读取练习答题明细
long correctCount = answers.stream().filter(AnswerRecord::isCorrect).count();

double accuracy = answers.isEmpty()
        ? 0.0
        : (double) correctCount / answers.size() * 100; // 计算本周练习正确率

long practiceMinutes = sumPracticeMinutes(weeklyPractices); // 累加练习时长
long examMinutes = sumExamMinutes(loadWeeklyExams(userId)); // 累加考试时长
int consecutiveDays = calcConsecutiveStudyDays(userId);     // 统计连续学习天数"""

    recommend_code = """List<Question> recommendQuestions(Long userId, String courseName, int count) {
    List<WrongBook> recentWrongs = loadRecentWrongs(userId, courseName); // 最近错题
    Map<Long, Double> weaknessMap = buildWeaknessMap(userId, courseName); // 知识点薄弱度
    List<Question> candidates = loadCourseCandidates(courseName);

    for (Question question : candidates) {
        if (isWrongOriginalQuestion(question, recentWrongs)) continue; // 排除原错题

        double weakScore = weaknessMap.getOrDefault(question.getKnowledgePointId(), 0.0);
        double wrongScore = normalizeWrongCount(userId, question.getKnowledgePointId());
        double timeScore = decayByLastWrongTime(userId, question.getKnowledgePointId());
        double masteryScore = loadUnmasteredWeight(userId, question.getKnowledgePointId());
        double difficultyScore = adaptDifficulty(userId, question.getDifficulty(), question.getKnowledgePointId());

        question.recommendScore = 0.35 * weakScore + 0.25 * wrongScore
                + 0.20 * timeScore + 0.10 * masteryScore + 0.10 * difficultyScore; // 综合推荐分值
    }
    return topN(sortByRecommendScore(candidates), count); // 返回推荐题目
}"""

    return {
        "role_diagram": create_role_diagram(),
        "login_code": create_code_image("login_code.png", "登录认证关键逻辑（带注释伪代码）", login_code),
        "question_code": create_code_image("question_code.png", "题库管理关键逻辑（带注释伪代码）", question_code),
        "practice_code": create_code_image("practice_code.png", "练习管理关键逻辑（带注释伪代码）", practice_code),
        "exam_code": create_code_image("exam_code.png", "考试管理关键逻辑（带注释伪代码）", exam_code),
        "stats_code": create_code_image("stats_code.png", "数据统计关键逻辑（带注释伪代码）", stats_code),
        "recommend_code": create_code_image("recommend_code.png", "推荐算法关键逻辑（带注释伪代码）", recommend_code),
    }


def revise_document() -> None:
    shutil.copyfile(SOURCE_DOC, OUTPUT_DOC)
    doc = Document(OUTPUT_DOC)
    images = build_images()

    paragraph_updates = {
        19: "本文设计并实现了一款面向智慧课堂的智能题库系统。系统采用前后端分离架构，后端基于 Spring Boot、MyBatis-Plus 与 MySQL，前端基于 Vue3、Element Plus、Pinia 与 Vue Router。系统在实现层围绕学科/课程题库组织、在线练习、在线考试、错题闭环、知识点诊断和成绩统计构建核心业务，并通过 HanLP 分词与余弦相似度实现简答题自动评分；在论文修订的设计层，进一步补充了基于学生作答画像的自适应组卷与多学科题库扩展方案，使“出题、作答、诊断、推荐”形成连续闭环。",
        26: "This thesis designs and implements an intelligent question bank system for smart classrooms. The implemented system adopts a front-end and back-end separated architecture with Spring Boot, MyBatis-Plus, MySQL, Vue3, Element Plus, Pinia, and Vue Router. At the implementation level, it supports course-oriented question management, online practice, online examinations, wrong-question tracking, knowledge-point diagnosis, and score statistics. HanLP word segmentation and cosine similarity are used for short-answer scoring, while learning records and wrong-question histories are used to produce follow-up practice recommendations. At the design extension level, this revised thesis further supplements a multi-subject question organization model and an adaptive paper-generation strategy driven by student mastery.",
        38: "针对上述问题，本文设计并实现一款面向智慧课堂的智能题库系统。系统围绕课堂教学中的题目管理、练习组织和结果反馈展开，一方面通过引入自然语言处理方法实现简答题自动评分，以缓解主观题批改压力；另一方面通过保存学生练习与考试记录、错题记录并生成推荐题目，支持学生开展针对性巩固训练；同时结合成绩统计、知识点画像与图表分析，为教师提供班级成绩分布、答题情况和薄弱点诊断等可视化信息，并在设计层补充了基于学生掌握度的自适应出题思路。",
        43: "（3）构建按“学科—课程—知识点—题目”组织的题库模型，实现题库、组卷、考试、练习、错题本、班级管理与数据分析模块。",
        44: "（4）结合学生历史作答结果构建知识点掌握画像，形成薄弱点诊断、针对性推荐和自适应组卷的设计方案；其中简答题自动评分采用 HanLP 分词与余弦相似度算法实现。",
        49: "第二章相关技术与理念。介绍系统开发所涉及的关键技术，包括Spring Boot后端框架、Vue3前端框架、MySQL数据库，另外对于本文主观题自动评分、知识点诊断、个性化推荐和自适应组卷中涉及的相关技术及应用理论做了介绍。",
        50: "第三章需求分析。从角色与业务场景、分角色功能需求和非功能需求三个方面对系统进行详细分析，绘制业务流程图和功能结构图。其中，功能需求按照学生端、教师端和管理员端展开，重点突出题库的智能诊断、推荐与自适应出题能力。",
        73: "系统包含学生、教师、管理员三类角色。学生侧关注课程内练习、考试、错题巩固与学习反馈；教师侧关注按学科/课程维护题库、组织考试与开展学情诊断；管理员侧负责用户、课程、权限和基础规则维护。系统题库资源按“学科—课程—知识点—题目”四级组织，学生端强调学习路径，教师端强调教学组织，管理员端保证主数据和权限一致性，三者通过统一题库与行为数据完成联动。",
        76: "学生是系统的主要使用者，其核心需求不只是完成答题，更在于系统能够根据其作答行为持续给出反馈、诊断与下一步练习建议。",
        78: "（2）智能练习与巩固：",
        79: "课程内随机练习：学生先选择学科或课程，系统再在该课程题库范围内随机抽题，避免不同课程题目混用。",
        80: "专项练习：系统结合近期作答结果识别薄弱知识点，并优先推荐对应知识点题目进行强化训练。",
        81: "错题巩固与推荐：系统自动记录错题次数、最近答错时间和掌握状态，在错题重做后继续按照知识点弱项与难度适配推荐后续巩固题目。",
        84: "（5）学习画像分析：生成个人知识点掌握画像、薄弱点排序、历史成绩趋势与推荐练习清单。",
        86: "教师是教学活动的主导者，既负责题库维护与考试组织，也依赖系统的诊断结果开展分层教学。",
        88: "题目录入：按学科、课程和知识点维护题目，支持单选、多选、判断、简答等题型录入，并设置难度、解析与标准答案。",
        89: "题目维护：对已有题目进行查询、编辑和删除，并保持题目与课程、知识点的对应关系。",
        91: "手动组卷：教师可根据教学目标从指定课程题库中挑选题目组成试卷。",
        92: "智能组卷：教师给出课程范围、目标班级、知识点覆盖要求、考试时长和总分等边界条件后，系统根据学生历史正确率、知识点掌握度和题目难度系数自动生成与班级水平匹配的试卷，难度不再完全由教师主观指定。",
        95: "（5）学情诊断与干预：根据学生完成题目情况、知识点正确率、题目难度与错题分布生成班级/个人画像，识别薄弱点并推荐针对性练习；对于尚未在当前版本中完全落地的自适应组卷与多学科扩展，本文同步给出伪代码设计。",
        97: "管理员负责系统的基础维护、主数据配置和算法参数管理。",
        99: "（2）班级与课程管理：维护班级、任课教师以及学科/课程基础信息，保证题库按课程维度组织。",
        100: "（3）基础数据与规则维护：维护知识点目录、题型字典、评分阈值、推荐参数等系统级配置。",
        114: "结合本系统的需求分析后，论文修订稿将系统功能模块按角色划分为学生端、教师端和管理员端三大模块，并在三类角色之下继续展开智能练习、智能组卷、考试管理、学情分析和基础数据维护等子模块；公共服务层负责认证授权、学科课程知识点建模、智能评分、推荐策略与数据存储。角色视角下的功能结构如图4.2所示。",
        116: "图4.2 基于角色分层的智能题库功能结构图",
        119: "数据库的概念结构设计不仅要满足基础增删改查，还要支撑多角色业务与智能分析。因此论文修订后采用“学科—课程—知识点—题目—作答记录”的主线组织实体关系。学生、教师和管理员共享同一题库主数据，但在角色侧的使用方式不同：学生面向练习与反馈，教师面向组卷与分析，管理员面向基础配置与权限维护。系统整体 E-R 图如图4.3所示。",
        137: "说明：知识点不再被视为孤立条目，而是按“学科—课程—知识点”三级组织。学生练习、教师组卷和推荐算法都会先定位课程范围，再在课程下计算知识点掌握情况。",
        140: "说明：每道题只归属一个课程，并通过 knowledge_point_id 继续细分到具体知识点。这样既能避免跨课程混题，也能为按课程统计、分层组卷和个性化推荐提供约束条件。",
        161: "说明：user_id + question_id 组合唯一，确保同一用户同一道题在错题本中只保留一条记录。学科、课程和知识点信息不在错题本表内重复存储，而是通过 question_id 追溯到题目表，实现多学科题库下的错题跟踪。",
        163: "关键流程包括基于课程范围的在线练习、在线考试与批改、错题巩固与智能推荐三部分，共同支撑学生学习反馈、教师教学组织和后续学情分析。",
        165: "在线练习流程从学生选择学科、课程和练习模式开始。系统先读取该课程下的知识点数据，再结合随机练习、专项练习、错题练习或推荐练习的入口构造题目集合。当前版本已经实现随机、专项和错题三类练习；在论文修订的设计层中，系统还会根据学生近期正确率和知识点掌握度动态调整题目难度，使题目既不脱离课程范围，也不过度偏离学生当前水平。学生逐题提交答案后，后端按题型完成判分，将结果写入答题记录，并在答错时同步更新错题本。练习结束后，系统生成练习报告，统计课程内知识点表现，并给出下一轮巩固建议，形成“作答—诊断—推荐—再练习”的闭环。",
        172: "错题巩固与推荐流程以课程内作答记录为基础。系统在练习和考试过程中把答错题目写入错题本，并记录答错次数、最近答错时间、最近练习时间和掌握状态。学生进入错题练习时，可按课程下的知识点筛选题目，也可只抽取未掌握错题进行针对性训练；答对后系统同步更新练习时间和掌握情况。生成练习报告时，系统先统计近期错题涉及的课程知识点，再结合知识点正确率、错题次数、时间衰减和题目难度适配系数计算推荐分值，从同课程、同知识点题库中筛选更适合当前学生的巩固题目，实现由“订正单题”向“巩固知识点”的过渡。",
        196: "关键处理逻辑如下（为便于论文阅读，使用带注释的伪代码表示）：",
        205: "题库管理模块承担多学科课程题目录入、查询和维护功能，是练习、组卷和考试的数据基础。前端录题流程在论文修订稿中按照“学科—课程—知识点—题型”顺序组织表单，支持单选题、多选题、判断题和简答题的差异化录入。",
        206: "后端以 QuestionController 提供分页查询接口，根据课程、知识点、难度、题型和题干关键字组合筛选条件，并返回结构化题目数据。通过这一设计，题库数据在录入阶段就完成课程归属与知识点关联，为后续专项练习、分层组卷和课程内统计提供统一数据源。",
        207: "关键处理逻辑如下（为便于论文阅读，使用带注释的伪代码表示）：",
        212: "练习管理模块围绕“选择课程、发起练习、提交答案、生成诊断与推荐”展开。学生进入练习中心后，先在所属课程范围内选择随机练习、专项练习或错题练习；若系统已识别出明显薄弱知识点，还可以直接进入推荐练习。随后后端创建练习记录，按课程、知识点、错题状态和目标难度组织题目集合，并将题目返回到答题页面。",
        213: "学生逐题提交答案后，系统按题型判分并实时反馈正确答案与解析；同时更新答题记录、错题本和知识点统计。练习完成后，系统根据本次完成情况与历史作答数据生成课程内知识点诊断，输出薄弱点排序和后续巩固建议。为说明支撑该流程的处理节点，下面给出与实际实现对应的带注释逻辑。",
        214: "关键处理逻辑如下（为便于论文阅读，使用带注释的伪代码表示）：",
        221: "关键处理逻辑如下（为便于论文阅读，使用带注释的伪代码表示）：",
        228: "关键处理逻辑如下（为便于论文阅读，使用带注释的伪代码表示）：",
        233: "简答题评分算法的输入为学生答案和标准答案。evaluateShortAnswer 负责把前文提出的“分词预处理—词频向量构建—余弦相似度计算”三步串联起来，因此代码层不再只是简单返回结果，而是作为算法流程的调度入口。",
        234: "简答题评分关键逻辑如下（已结合前文算法补充注释）：",
        235: "public double evaluateShortAnswer(String userAnswer, String standardAnswer) {",
        236: "    if (userAnswer == null || standardAnswer == null) { // 任一答案为空时直接返回 0",
        237: "        return 0.0;",
        238: "    }",
        239: "    List<String> userTokens = preprocess(userAnswer); // HanLP 分词、去停用词、统一词项格式",
        240: "    List<String> standardTokens = preprocess(standardAnswer); // 对标准答案执行同样预处理",
        241: "    double similarity = calculateCosineSimilarity(userTokens, standardTokens); // 构建词频向量并计算余弦相似度",
        242: "    return similarity; // 将 0~1 的相似度返回给上层判分逻辑",
        245: "错题推荐算法的输入为用户近期错题记录、知识点掌握度和题目难度信息。当前版本已实现基于错题知识点的轻量推荐；为突出智能性，论文在设计层进一步引入错题次数、最近答错时间、掌握状态与难度适配系数构造推荐分值，从同课程、同知识点题库中选择更适合当前学生的巩固题目。",
        246: "错题推荐扩展逻辑如下（带注释伪代码已单独存档）：",
        274: "（1）构建了面向智慧课堂的前后端分离题库平台，并在论文修订稿中将题库按“学科—课程—知识点—题目”组织，保证了多课程扩展与角色协同的可行性。",
        275: "（2）实现了基于学习行为的知识点诊断与推荐闭环。系统能够记录学生练习、考试与错题数据，形成课程内知识点掌握分析，并结合错题本生成后续巩固题目，体现了题库从“存题”向“用数据服务教学”的转变。",
        276: "（3）实现了基于自然语言处理的主观题自动评分功能，并完成了系统的功能测试和性能测试。测试结果表明，系统在课堂练习和班级考试场景下能够稳定运行。",
        280: "（2）个性化推荐与自适应组卷功能仍可继续增强。当前系统已经具备基于错题与知识点的推荐基础，后续可进一步引入协同过滤、知识图谱或学生画像模型，把推荐练习、多学科组织与自适应组卷真正落到系统实现层。",
    }

    for idx, text in paragraph_updates.items():
        set_paragraph_text(doc.paragraphs[idx], text)

    replace_paragraph_with_image(doc.paragraphs[115], images["role_diagram"], width_cm=15.8)
    replace_paragraph_with_image(doc.paragraphs[197], images["login_code"])
    replace_paragraph_with_image(doc.paragraphs[208], images["question_code"])
    replace_paragraph_with_image(doc.paragraphs[215], images["practice_code"])
    replace_paragraph_with_image(doc.paragraphs[222], images["exam_code"])
    replace_paragraph_with_image(doc.paragraphs[229], images["stats_code"])
    replace_paragraph_with_image(doc.paragraphs[247], images["recommend_code"])

    knowledge_table = doc.tables[5]
    add_table_row(knowledge_table, ["subject_name", "VARCHAR(64)", "否", "所属学科，如数学、英语"])
    add_table_row(knowledge_table, ["course_name", "VARCHAR(64)", "否", "所属课程，用于课程内知识点组织"])

    question_table = doc.tables[6]
    add_table_row(question_table, ["subject_name", "VARCHAR(64)", "否", "题目所属学科，与知识点保持一致"])
    add_table_row(question_table, ["course_name", "VARCHAR(64)", "否", "题目所属课程，用于多课程题库隔离"])
    question_table.rows[9].cells[3].text = "关联课程内知识点 ID，外键关联 knowledge_point.id"

    doc.save(OUTPUT_DOC)


if __name__ == "__main__":
    ensure_asset_dir()
    revise_document()

