import copy
import random
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "w14": "http://schemas.microsoft.com/office/word/2010/wordml",
}

for prefix, uri in NS.items():
    ET.register_namespace(prefix, uri)


def qn(prefix: str, tag: str) -> str:
    return f"{{{NS[prefix]}}}{tag}"


def para_text(p):
    return "".join(t.text or "" for t in p.findall('.//w:t', NS)).strip()


def first_child(parent, tag):
    for child in list(parent):
        if child.tag == tag:
            return child
    return None


def make_para_id() -> str:
    return f"{random.randint(0, 0xFFFFFFFF):08X}"


def clone_paragraph_skeleton(template_p):
    new_p = ET.Element(qn('w', 'p'))
    for key, value in template_p.attrib.items():
        new_p.set(key, value)
    new_p.set(qn('w14', 'paraId'), make_para_id())
    if qn('w14', 'textId') in new_p.attrib:
        new_p.set(qn('w14', 'textId'), '77777777')
    ppr = first_child(template_p, qn('w', 'pPr'))
    if ppr is not None:
        new_p.append(copy.deepcopy(ppr))
    return new_p


def make_run(text, run_template=None, *, font=None, size=None):
    run = ET.Element(qn('w', 'r'))
    if run_template is not None:
        rpr = first_child(run_template, qn('w', 'rPr'))
        if rpr is not None:
            run.append(copy.deepcopy(rpr))
    if font or size:
        rpr = first_child(run, qn('w', 'rPr'))
        if rpr is None:
            rpr = ET.Element(qn('w', 'rPr'))
            run.insert(0, rpr)
        if font:
            rfonts = first_child(rpr, qn('w', 'rFonts'))
            if rfonts is None:
                rfonts = ET.Element(qn('w', 'rFonts'))
                rpr.insert(0, rfonts)
            rfonts.set(qn('w', 'ascii'), font)
            rfonts.set(qn('w', 'hAnsi'), font)
            rfonts.set(qn('w', 'eastAsia'), font)
            rfonts.set(qn('w', 'cs'), font)
        if size:
            sz = first_child(rpr, qn('w', 'sz'))
            if sz is None:
                sz = ET.Element(qn('w', 'sz'))
                rpr.append(sz)
            sz.set(qn('w', 'val'), str(size))
            sz_cs = first_child(rpr, qn('w', 'szCs'))
            if sz_cs is None:
                sz_cs = ET.Element(qn('w', 'szCs'))
                rpr.append(sz_cs)
            sz_cs.set(qn('w', 'val'), str(size))
    text_el = ET.Element(qn('w', 't'))
    if text.startswith(' ') or text.endswith(' '):
        text_el.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    text_el.text = text
    run.append(text_el)
    return run


def build_text_paragraph(template_p, text, *, run_template=None):
    new_p = clone_paragraph_skeleton(template_p)
    if run_template is None:
        run_template = first_child(template_p, qn('w', 'r'))
    new_p.append(make_run(text, run_template))
    return new_p


def set_spacing(ppr, line_value='360'):
    spacing = first_child(ppr, qn('w', 'spacing'))
    if spacing is None:
        spacing = ET.Element(qn('w', 'spacing'))
        children = list(ppr)
        insert_at = 0
        for idx, child in enumerate(children):
            if child.tag in {qn('w', 'pStyle'), qn('w', 'numPr')}:
                insert_at = idx + 1
        ppr.insert(insert_at, spacing)
    spacing.set(qn('w', 'line'), line_value)
    spacing.set(qn('w', 'lineRule'), 'auto')


def build_code_paragraph(template_p, text):
    new_p = clone_paragraph_skeleton(template_p)
    ppr = first_child(new_p, qn('w', 'pPr'))
    if ppr is None:
        ppr = ET.Element(qn('w', 'pPr'))
        new_p.insert(0, ppr)
    set_spacing(ppr, '360')
    new_p.append(make_run(text, font='Consolas', size=21))
    return new_p


def body_children(body):
    return list(body)


def body_paragraphs(body):
    return [child for child in body_children(body) if child.tag == qn('w', 'p')]


def find_paragraph(body, predicate):
    for child in body_paragraphs(body):
        if predicate(child):
            return child
    raise ValueError('Target paragraph not found')


def paragraph_after(body, paragraph):
    children = body_children(body)
    idx = children.index(paragraph)
    for child in children[idx + 1:]:
        if child.tag == qn('w', 'p'):
            return child
    raise ValueError('Next paragraph not found')


def replace_paragraph(body, old_p, new_paras):
    children = body_children(body)
    idx = children.index(old_p)
    body.remove(old_p)
    for offset, new_p in enumerate(new_paras):
        body.insert(idx + offset, new_p)


def insert_after(body, anchor_p, new_paras):
    children = body_children(body)
    idx = children.index(anchor_p)
    for offset, new_p in enumerate(new_paras, start=1):
        body.insert(idx + offset, new_p)


def remove_between(body, start_p, end_p):
    children = body_children(body)
    start_idx = children.index(start_p)
    end_idx = children.index(end_p)
    for child in children[start_idx + 1:end_idx]:
        body.remove(child)


def main():
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python scripts/update_thesis_docx.py <docx-path>')

    docx_path = Path(sys.argv[1])
    temp_path = docx_path.with_name(docx_path.stem + '_tmp.docx')

    with zipfile.ZipFile(docx_path, 'r') as zin:
        xml_bytes = zin.read('word/document.xml')
        root = ET.fromstring(xml_bytes)
        body = root.find('w:body', NS)
        if body is None:
            raise RuntimeError('word/document.xml missing body')

        chinese_abstract = find_paragraph(body, lambda p: para_text(p).startswith('本文围绕“面向智慧课堂的智能题库系统设计与实现”展开研究与实践'))
        english_abstract = find_paragraph(body, lambda p: para_text(p).startswith('This thesis presents the design and implementation of an intelligent question bank system for smart classrooms.'))
        intro_background = find_paragraph(body, lambda p: para_text(p).startswith('针对上述问题，设计并实现一款面向智慧课堂的智能题库系统具有重要的现实意义。'))
        chapter4_body_template = find_paragraph(body, lambda p: para_text(p).startswith('结合本系统的功能模块，关键流程主要包括在线练习流程、在线考试与批改流程、错题巩固与推荐流程三部分。'))
        image_para_template = find_paragraph(body, lambda p: para_text(p) == '' and first_child(p, qn('w', 'pPr')) is not None and first_child(first_child(p, qn('w', 'pPr')), qn('w', 'jc')) is not None)
        caption_template = find_paragraph(body, lambda p: para_text(p) == '图4.1 智能题库系统架构图')
        code_template = find_paragraph(body, lambda p: para_text(p) == '@Override')
        paragraph_template = chapter4_body_template
        paragraph_run_template = first_child(paragraph_template, qn('w', 'r'))

        chinese_abstract_texts = [
            '在智慧课堂教学不断推进的背景下，题库系统逐渐从单纯的题目存储工具转向支撑课堂练习、在线考试和学习反馈的教学平台。传统题库系统虽然能够完成题目录入和组卷等基础工作，但在主观题自动批改、练习结果反馈和学情分析方面仍存在不足，难以满足课堂场景下对效率与针对性的要求。',
            '本文设计并实现了一款面向智慧课堂的智能题库系统。系统采用前后端分离架构，后端基于 Spring Boot、MyBatis-Plus 与 MySQL，前端基于 Vue3、Element Plus、Pinia 与 Vue Router，围绕题库管理、试卷管理、在线考试、在线练习、错题本、班级管理和成绩统计等功能展开，并结合 HanLP 分词与余弦相似度实现简答题自动评分，结合错题记录生成后续推荐题目。',
            '最后，本文对系统进行了功能测试与性能测试，并对全文的设计与实现工作进行了总结。',
        ]
        replace_paragraph(body, chinese_abstract, [build_text_paragraph(chinese_abstract, text) for text in chinese_abstract_texts])

        english_abstract_texts = [
            'With the development of smart classroom teaching, question bank systems are expected to support classroom practice, online examinations, and learning feedback rather than only storing questions. Traditional systems can handle question entry and paper generation, but they are still limited in short-answer grading, practice feedback, and learning analysis, which makes them less suitable for daily classroom use.',
            'This thesis designs and implements an intelligent question bank system for smart classrooms. The system adopts a front-end and back-end separated architecture. The back end is built with Spring Boot, MyBatis-Plus, and MySQL, while the front end is built with Vue3, Element Plus, Pinia, and Vue Router. It covers question management, paper management, online examinations, online practice, wrong-question review, class management, and score statistics, and introduces HanLP word segmentation with cosine similarity for short-answer scoring and wrong-question based recommendation.',
            'Finally, functional tests and performance tests are conducted for the system, and the thesis summarizes the design and implementation work.',
        ]
        replace_paragraph(body, english_abstract, [build_text_paragraph(english_abstract, text) for text in english_abstract_texts])

        replace_paragraph(body, intro_background, [build_text_paragraph(intro_background, '针对上述问题，本文设计并实现一款面向智慧课堂的智能题库系统。系统围绕课堂教学中的题目管理、练习组织和结果反馈展开，一方面通过引入自然语言处理方法实现简答题自动评分，以缓解主观题批改压力；另一方面通过保存学生练习与考试记录、维护错题本并生成推荐题目，支持学生开展针对性巩固训练；同时结合成绩统计与图表分析，为教师提供班级成绩分布、答题情况和题型表现等可视化信息。上述设计既支撑了日常教学活动，也为后续教学分析提供了基础数据。')])

        key_flow_heading = find_paragraph(body, lambda p: para_text(p) == '（四）关键流程设计')
        key_flow_summary = paragraph_after(body, key_flow_heading)
        replace_paragraph(body, key_flow_summary, [build_text_paragraph(key_flow_summary, '关键流程包括在线练习、在线考试与批改、错题巩固与推荐三部分，共同支撑学生学习反馈、教师教学组织和后续学情分析。')])

        def insert_placeholder(after_heading_text, next_heading_text, concise_text, placeholder_text, caption_text):
            heading = find_paragraph(body, lambda p: para_text(p) == after_heading_text)
            next_heading = find_paragraph(body, lambda p: para_text(p) == next_heading_text)
            remove_between(body, heading, next_heading)
            concise_para = build_text_paragraph(paragraph_template, concise_text)
            placeholder_para = build_text_paragraph(image_para_template, placeholder_text, run_template=paragraph_run_template)
            caption_para = build_text_paragraph(caption_template, caption_text)
            insert_after(body, heading, [concise_para, placeholder_para, caption_para])

        insert_placeholder(
            '1. 在线练习流程设计',
            '2. 在线考试与批改流程设计',
            '在线练习流程从学生选择练习模式开始，系统根据随机练习、专项练习或错题练习的配置创建练习记录并生成题目集合。学生逐题提交答案后，后端按题型完成判分，将结果写入答题记录，并在答错时同步更新错题本。练习结束后，系统生成练习报告，统计正确率和知识点表现，并根据错题知识点推荐后续巩固题目，形成“练习-反馈-再练习”的闭环。',
            '【此处插入在线练习答题界面截图】',
            '图4.4 在线练习答题界面',
        )
        insert_placeholder(
            '2. 在线考试与批改流程设计',
            '3. 错题巩固与推荐流程设计',
            '在线考试与批改流程由教师发布考试开始，学生在规定时间内进入考试页面作答并提交答卷。系统在收卷后读取试卷明细，对客观题直接判分，对简答题根据考试配置执行自动评分或暂存为待批改状态，并统一保存考试记录与答题明细。若开启人工批改，教师在批改界面对简答题补录分数，系统据此更新总分和答卷状态，完成考试结果汇总。',
            '【此处插入在线考试批改界面截图】',
            '图4.5 在线考试批改界面',
        )
        insert_placeholder(
            '3. 错题巩固与推荐流程设计',
            '（五）智能评分算法设计',
            '错题巩固与推荐流程以作答结果沉淀为基础，系统在练习和考试过程中把答错题目写入错题本，并记录答错次数、最近答错时间和掌握状态。学生进入错题练习时，可按知识点筛选题目，也可只抽取未掌握错题进行针对性训练；答对后系统同步更新练习时间和掌握情况。生成练习报告时，系统再根据近期错题涉及的知识点推荐同类题目，实现由“订正单题”向“巩固知识点”的过渡。',
            '【此处插入错题推荐练习报告界面截图】',
            '图4.6 错题推荐练习报告界面',
        )

        section_specs = [
            {
                'heading': '（一）登录认证模块实现',
                'next_heading': '（二）题库管理模块实现',
                'paras': [
                    '登录认证模块负责处理用户身份校验与会话建立。系统以前端登录页为入口，用户提交账号和密码后，由 AuthController 接收请求，再调用 UserServiceImpl.login 完成用户查询、密码校验和最近登录时间更新。',
                    '登录成功后，系统将 userId、username 和 role 写入 HttpSession。后续请求经过 JwtAuthenticationFilter 时，会先从会话中恢复用户信息并写入 SecurityContextHolder；当前端刷新页面时，再通过 /auth/me 接口回查登录状态，从而保持受限页面的连续访问能力。',
                ],
                'code_label': '核心代码如下：',
                'code_lines': [
                    '@Override',
                    'public Result login(LoginDto loginDto, HttpSession session) {',
                    '    QueryWrapper<User> queryWrapper = new QueryWrapper<>();',
                    '    queryWrapper.eq("username", loginDto.getUsername());',
                    '    User user = baseMapper.selectOne(queryWrapper);',
                    '    if (user == null) {',
                    '        return Result.error("401", "用户不存在");',
                    '    }',
                    '    if (!user.getPassword().equals(loginDto.getPassword())) {',
                    '        return Result.error("401", "密码错误");',
                    '    }',
                    '    session.setAttribute("userId", user.getId());',
                    '}',
                ],
            },
            {
                'heading': '（二）题库管理模块实现',
                'next_heading': '（三）练习管理模块实现',
                'paras': [
                    '题库管理模块承担题目录入、查询和维护功能，是练习、组卷和考试的数据基础。前端在 Question.vue 中根据题型动态切换表单项，对单选题、多选题和简答题分别组织题干、选项、答案和解析字段。',
                    '后端以 QuestionController 提供分页查询接口，根据知识点、难度、题型和题干关键字组合筛选条件，并返回结构化题目数据。通过这一设计，题库数据在录入阶段就完成了分类与关联，为后续专项练习、试卷组装和成绩统计提供统一数据源。',
                ],
                'code_label': '核心代码如下：',
                'code_lines': [
                    'Page<Question> pageInfo = new Page<>(page, pageSize);',
                    'QueryWrapper<Question> queryWrapper = new QueryWrapper<>();',
                    'if (knowledgePointId != null) {',
                    '    queryWrapper.eq("knowledge_point_id", knowledgePointId);',
                    '}',
                    'if (difficulty != null) {',
                    '    queryWrapper.eq("difficulty", difficulty);',
                    '}',
                    'if (StringUtils.hasText(type)) {',
                    '    queryWrapper.eq("type", type);',
                    '}',
                    'if (StringUtils.hasText(content)) {',
                    '    queryWrapper.like("content", content);',
                    '}',
                ],
            },
            {
                'heading': '（三）练习管理模块实现',
                'next_heading': '（四）考试管理模块实现',
                'paras': [
                    '练习管理模块围绕“发起练习、提交答案、生成反馈”展开。学生在练习中心选择随机练习、专项练习或错题练习后，系统先创建练习记录，再按知识点或错题范围组织题目集合，并将题目返回到答题页面。',
                    '学生提交答案后，PracticeController 根据题型执行不同的判分策略，并把结果写入答题记录。若作答错误，系统调用错题本服务增加错题次数；若作答正确，则更新对应题目的练习情况，后续练习报告再基于这些记录生成知识点分析和推荐题目。',
                ],
                'code_label': '核心代码如下：',
                'code_lines': [
                    'Question question = questionService.getById(dto.questionId());',
                    'boolean isCorrect = false;',
                    'double score = 0.0;',
                    'if ("short".equals(question.getType())) {',
                    '    double similarity = scoringService.evaluateShortAnswer(dto.answer(), question.getAnswer());',
                    '    if (similarity >= similarityThreshold) {',
                    '        isCorrect = true;',
                    '        score = question.getScore();',
                    '    }',
                    '}',
                    'record.setIsCorrect(isCorrect ? 1 : 0);',
                    'answerRecordService.save(record);',
                    'if (!isCorrect) {',
                    '    wrongBookService.addWrongQuestion((Long) userId, dto.questionId());',
                    '}',
                ],
            },
            {
                'heading': '（四）考试管理模块实现',
                'next_heading': '（五）数据统计与可视化模块实现',
                'paras': [
                    '考试管理模块把题库题目组织为正式测评流程。教师先在试卷编辑页完成试卷配置，再在考试管理模块设置考试时间、目标班级和是否开启人工批改，系统据此向学生端发布考试。',
                    '学生交卷后，ExamServiceImpl.submitExam 统一读取试卷明细并逐题判分。客观题直接按标准答案计分，简答题根据考试配置选择自动评分或待教师复核；随后系统保存考试记录与答题记录，若开启人工批改，则教师在批改页补录分数并完成总分更新。',
                ],
                'code_label': '核心代码如下：',
                'code_lines': [
                    'if ("short".equals(type)) {',
                    '    if (needsManual) {',
                    '        earnedScore = 0;',
                    '        isCorrect = false;',
                    '    } else {',
                    '        double similarity = scoringService.evaluateShortAnswer(userAnswer, standardAnswer);',
                    '        if (similarity >= 0.6) {',
                    '            isCorrect = true;',
                    '            earnedScore = score;',
                    '        }',
                    '    }',
                    '}',
                ],
            },
            {
                'heading': '（五）数据统计与可视化模块实现',
                'next_heading': '（六）系统关键算法实现',
                'paras': [
                    '数据统计与可视化模块建立在练习记录、考试记录和答题明细之上。首页仪表盘汇总本周练习正确率、学习时长和连续学习天数，学生进入首页后即可查看近期学习概况。',
                    '教师端统计页则根据考试成绩数据生成分布直方图、提交趋势折线图和班级对比雷达图。系统先在后端聚合答题记录，再将结果传递给前端图表组件渲染，从而把原始作答数据转化为可直接用于教学分析的可视化结果。',
                ],
                'code_label': '核心代码如下：',
                'code_lines': [
                    'List<Practice> weeklyPractices = practiceMapper.selectList(new QueryWrapper<Practice>()',
                    '    .eq("user_id", userId)',
                    '    .ge("created_at", weekStart)',
                    '    .le("created_at", weekEnd)',
                    '    .isNotNull("finished_at"));',
                    'List<AnswerRecord> answers = answerRecordMapper.selectList(new QueryWrapper<AnswerRecord>()',
                    '    .in("record_id", practiceIds)',
                    '    .eq("record_type", "PRACTICE"));',
                    'long correctCount = answers.stream()',
                    '    .filter(a -> a.getIsCorrect() != null && a.getIsCorrect() == 1)',
                    '    .count();',
                    'accuracy = (double) correctCount / answers.size() * 100;',
                ],
            },
            {
                'heading': '（六）系统关键算法实现',
                'next_heading': '六、系统测试',
                'paras': [
                    '简答题评分算法的输入为学生答案和标准答案。系统先对两段文本进行分词、去停用词和规范化处理，再构建词频向量并计算余弦相似度，输出相似度结果供练习或考试判分使用。',
                    '简答题评分核心代码如下：',
                ],
                'code_label': None,
                'code_lines': [
                    'public double evaluateShortAnswer(String userAnswer, String standardAnswer) {',
                    '    if (userAnswer == null || standardAnswer == null) {',
                    '        return 0.0;',
                    '    }',
                    '    List<String> userTokens = preprocess(userAnswer);',
                    '    List<String> standardTokens = preprocess(standardAnswer);',
                    '    return calculateCosineSimilarity(userTokens, standardTokens);',
                    '}',
                ],
                'tail_paras': [
                    '错题推荐算法的输入为用户近期错题记录。系统先提取最近错题对应的题目和知识点，再从同知识点题库中排除已做错题目后随机推荐结果，用于练习报告阶段的后续巩固。',
                    '错题推荐核心代码如下：',
                ],
                'tail_code_lines': [
                    'QueryWrapper<WrongBook> wbWrapper = new QueryWrapper<>();',
                    'wbWrapper.eq("user_id", userId).orderByDesc("last_wrong_time").last("LIMIT 20");',
                    'List<WrongBook> recentWrongs = list(wbWrapper);',
                    'List<Long> qIds = recentWrongs.stream().map(WrongBook::getQuestionId).collect(Collectors.toList());',
                    'QueryWrapper<Question> recommendWrapper = new QueryWrapper<>();',
                    'recommendWrapper.in("knowledge_point_id", kpIds)',
                    '        .notIn("id", qIds)',
                    '        .last("ORDER BY RAND() LIMIT " + count);',
                    'return questionMapper.selectList(recommendWrapper);',
                ],
            },
        ]

        for spec in section_specs:
            heading = find_paragraph(body, lambda p, text=spec['heading']: para_text(p) == text)
            next_heading = find_paragraph(body, lambda p, text=spec['next_heading']: para_text(p) == text)
            remove_between(body, heading, next_heading)
            new_paras = [build_text_paragraph(paragraph_template, text) for text in spec['paras']]
            if spec.get('code_label'):
                new_paras.append(build_text_paragraph(paragraph_template, spec['code_label']))
            new_paras.extend(build_code_paragraph(code_template, line) for line in spec['code_lines'])
            if spec.get('tail_paras'):
                new_paras.extend(build_text_paragraph(paragraph_template, text) for text in spec['tail_paras'])
            if spec.get('tail_code_lines'):
                new_paras.extend(build_code_paragraph(code_template, line) for line in spec['tail_code_lines'])
            insert_after(body, heading, new_paras)

        new_xml = ET.tostring(root, encoding='utf-8', xml_declaration=True).decode('utf-8')
        if 'xmlns:w15=' not in new_xml:
            new_xml = new_xml.replace(
                'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml"',
                'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml" '
                'xmlns:w15="http://schemas.microsoft.com/office/word/2012/wordml" '
                'xmlns:w16cex="http://schemas.microsoft.com/office/word/2018/wordml/cex" '
                'xmlns:w16cid="http://schemas.microsoft.com/office/word/2016/wordml/cid" '
                'xmlns:w16="http://schemas.microsoft.com/office/word/2018/wordml" '
                'xmlns:w16du="http://schemas.microsoft.com/office/word/2023/wordml/word16du" '
                'xmlns:w16sdtdh="http://schemas.microsoft.com/office/word/2020/wordml/sdtdatahash" '
                'xmlns:w16sdtfl="http://schemas.microsoft.com/office/word/2024/wordml/sdtformatlock" '
                'xmlns:w16se="http://schemas.microsoft.com/office/word/2015/wordml/symex" '
                'xmlns:wp14="http://schemas.microsoft.com/office/word/2010/wordprocessingDrawing"',
                1,
            )
        new_xml = new_xml.encode('utf-8')

        with zipfile.ZipFile(temp_path, 'w') as zout:
            for info in zin.infolist():
                data = new_xml if info.filename == 'word/document.xml' else zin.read(info.filename)
                zout.writestr(info, data)

    temp_path.replace(docx_path)
    print(f'Updated {docx_path}')


if __name__ == '__main__':
    main()

