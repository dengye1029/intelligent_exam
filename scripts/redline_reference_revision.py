from __future__ import annotations

import copy
import io
import urllib.parse
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


ROOT_DIR = Path(__file__).resolve().parents[1]
SOURCE_DOCX = ROOT_DIR / "面向智慧课堂的智能题库系统设计与实现.docx"
OUTPUT_DOCX = ROOT_DIR / "面向智慧课堂的智能题库系统设计与实现_参考文献重筛红字版.docx"
CHECKLIST_PATH = ROOT_DIR / "docs" / "智能题库论文_引文核对清单.md"


PARAGRAPH_UPDATES = [
    {
        "find": "在“互联网+教育”战略深入推进的背景下",
        "new": (
            "在“互联网+教育”战略持续推进的背景下，智慧课堂正在由单一的信息化展示环境"
            "转向以学习数据和课堂交互为支撑的综合教学场景[1]。面向基础教育场景的智慧课"
            "堂建设也越来越强调资源协同、课堂互动与过程评价的一体化设计[2]。作为智慧课堂"
            "的重要组成部分，题库系统不仅是教学资源的存储库，更是连接教与学、实施精准评价"
            "的关键枢纽。"
        ),
    },
    {
        "find": "然而，当前许多学校和教育机构使用的题库系统仍停留在传统的数字化管理阶段。",
        "new": (
            "已有研究表明，移动互联条件下的智慧课堂系统已经能够把资源发布、课堂反馈和学习"
            "记录整合到同一业务链中[3]。但从现有建设情况看，不少教学系统仍停留在数字化管"
            "理阶段，对学习行为数据的持续挖掘和教学反馈支持仍显不足[4]。这种局限直接影响了"
            "题库系统在课堂场景中的实际价值。"
        ),
    },
    {
        "find": "针对上述问题，设计并实现一款面向智慧课堂的智能题库系统具有重要的现实意义。",
        "new": (
            "围绕智能题库的研究已经从静态试题存储逐步转向自适应训练与学习支持[5]。如果题"
            "库系统只完成题目录入，而缺少知识点组织、结果反馈和后续分析，就难以真正服务教"
            "学过程[6]。已有关于通用智能题库的研究也表明，组题策略与题库结构设计会直接影响"
            "系统的实用性与扩展性[7]。因此，设计并实现一款面向智慧课堂的智能题库系统具有较"
            "强的现实意义。"
        ),
    },
    {
        "find": "（3）实现题库、组卷、考试、练习、错题本、班级管理与数据分析模块。",
        "new": "（3）实现题库、组卷、考试、练习、错题本、班级管理与数据分析模块，形成从资源组织到考试反馈的完整业务链[8]。",
    },
    {
        "find": "（4）引入HanLP自然语言处理库，研究文本相似度计算算法",
        "new": (
            "（4）引入 HanLP 自然语言处理库，研究文本相似度计算算法，实现对简答题等主观题"
            "型的自动评分，并参考在线作业与考试系统中的智能处理思路给出参考解析[9]。"
        ),
    },
    {
        "find": "（5）对实现的智能题库系统进行测试",
        "new": (
            "（5）对实现的智能题库系统进行测试，包括对系统基本模块的验证、对需求功能点的核"
            "查，以及对整体性能的评估，并结合无纸化随机抽题考试场景检验课堂使用的可操作性"
            "[10]。"
        ),
    },
    {
        "find": "第六章系统测试与结果分析。介绍测试环境与测试方法",
        "new": "第六章系统测试与结果分析。介绍测试环境与测试方法，并结合接口压测思路分析系统在教学高频操作下的运行状态[11]。",
    },
    {
        "find": "Vue.js是一套用于构建用户界面的渐进式JavaScript框架。",
        "new": (
            "已有前端应用研究表明，Vue 框架在组件化组织、响应式状态维护和渐进式开发方面具"
            "有较好的工程适配性[12]。Vue.3 是 Vue.js 的最新主要版本，引入了组合式 API"
            "（Composition API）、Teleport、Fragments 等新特性，在性能和开发体验上都有显"
            "著提升。"
        ),
    },
    {
        "find": "系统包含学生、教师、管理员三类角色。",
        "new": (
            "共享题库与云考试相关研究表明，统一题库、统一考试记录和统一用户管理有助于支撑"
            "多角色协同场景[13]。系统包含学生、教师、管理员三类角色。学生侧关注练习、考"
            "试、成绩与错题；教师侧关注题库维护、试卷编制、考试组织、班级管理与统计分析；"
            "管理员侧负责用户与权限维护。系统的核心是双端协同：学生端强调学习路径，管理端"
            "强调教学组织。两者通过统一题库与行为数据完成联动。"
        ),
    },
    {
        "find": "错题巩固与推荐流程是本系统体现“智慧课堂”特征的重要设计之一。",
        "new": (
            "自适应学习研究强调，应根据学生历史作答结果持续调整后续训练内容[14]。系统在练"
            "习和考试过程中持续采集学生的作答记录，当发现某题回答错误时，会根据用户 ID 和"
            "题目 ID 在错题本表中查找是否已有对应记录；如果不存在则新建记录，并初始化答错"
            "次数、最近答错时间和掌握状态；如果记录已存在，则增加答错次数并将掌握状态重置"
            "为“未掌握”。这样可以动态反映学生对某一题目的掌握变化。"
        ),
    },
    {
        "find": "在学生进入错题练习模式时",
        "new": (
            "协同过滤类个性化推荐研究说明，历史行为数据能够为后续资源分发提供可量化依据"
            "[15]。在学生进入错题练习模式时，系统会优先从错题本中筛选题目，并支持按知识点"
            "进一步过滤，或仅抽取未掌握错题进行针对性训练。学生答对后，系统更新答对次数与"
            "最近练习时间，教师或学生还可以手动将某题标记为“已掌握”。在练习报告阶段，系"
            "统又会基于近期错题涉及的知识点，从题库中抽取相同知识点但不同题目的题目作为推"
            "荐题，帮助学生完成由“订正单题”到“巩固知识点”的迁移。这一流程使得系统不仅"
            "能够记录错误，还能够主动引导学生进行持续强化练习。"
        ),
    },
    {
        "find": "本系统的智能评分对象主要为简答题。",
        "new": (
            "自动评分研究普遍认为，课堂场景下的主观题评价应在效率、一致性和可解释性之间取"
            "得平衡[16]。考虑到本系统的部署环境和实现成本，系统采用“HanLP 分词预处理 + 词"
            "频向量构建 + 余弦相似度计算”的评分方案。与完全依赖深度学习模型的方式相比，该"
            "方案实现简单、响应速度快，适合作为课堂练习和在线考试中的实时评分组件。"
        ),
    },
    {
        "find": "算法首先接收学生答案和标准答案两个文本输入。",
        "new": (
            "早期基于贝叶斯方法的自动评分工作表明，即便在样本规模有限的条件下，基于词项特"
            "征的统计建模仍具有可用性[17]。算法首先接收学生答案和标准答案两个文本输入。若"
            "任一答案为空，则直接返回 0，相当于不给分。随后系统调用 HanLP 对文本进行分词，"
            "将连续中文语句切分为词项序列，并结合停用词词典去除“的”“了”“是”等对判分"
            "贡献较低的高频虚词。同时，系统将词项统一转为小写，并过滤标点符号和空白字符，"
            "以降低格式差异对结果的影响。经过预处理后，学生答案和标准答案被分别转化为可比"
            "较的词项集合。"
        ),
    },
    {
        "find": "在得到词项序列后，系统统计各词项在文本中出现的次数",
        "new": (
            "面向简答题的语义相似度研究指出，仅依靠表层匹配难以覆盖全部评分场景，引入词汇"
            "语义与结构信息能够提升短答案评分效果[18]。在得到词项序列后，系统统计各词项在"
            "文本中出现的次数，构建两个词频向量。随后取两个向量词汇表的并集，分别计算点积"
            "和模长，并使用余弦相似度公式衡量两段文本在向量空间中的接近程度。该相似度的取"
            "值范围为 0 到 1，数值越大表示学生答案与标准答案越接近。由于当前系统重点关注课"
            "堂中的快速判定，因此并未继续引入复杂的语法依存分析或大模型语义推理，而是优先"
            "采用稳定、可解释、易维护的相似度计算方法。"
        ),
    },
    {
        "find": "与此同时，该算法仍然存在一定局限性。",
        "new": (
            "自动短答案评分领域的综述研究认为，轻量级方法适合教学系统快速部署，但在同义改"
            "写、复杂推理和深层语义判断上仍存在局限[19]。为此，本系统在架构上保留了人工批"
            "改通道，并将后续优化方向定位为：引入关键词权重、同义词扩展、句向量表示或更高"
            "级的语义匹配模型，以进一步提升主观题评分的准确率。"
        ),
    },
    {
        "find": "第二类是错题推荐算法。",
        "new": (
            "从自动试卷生成研究来看，围绕题型约束、难度控制和题目去重进行组卷，仍然是教学"
            "系统中较实用的实现思路[20]。系统并未引入复杂推荐模型，而是从最近错题中提取知"
            "识点，再从同知识点题目中推荐尚未反复做错的其他题目。这个策略很克制，但比较适"
            "合当前项目的数据规模和教学目标。它的意义不在于“多智能”，而在于让错题数据真"
            "正参与后续练习。"
        ),
    },
    {
        "find": "本系统的压力测试采用JMeter作为测试工具",
        "new": (
            "本系统的压力测试采用 JMeter 作为测试工具，重点观察登录、练习结果查询和成绩统计"
            "等接口在中等并发场景下的表现[11]。考虑到当前项目主要服务于班级教学场景，压力"
            "测试更关注“能否稳定支撑日常使用”，而不是追求超大规模并发指标。"
        ),
    },
]


REFERENCES = [
    "[1] 韦林涛. 面向智慧课堂的智能题库系统设计与实现[D]. 西安: 西安电子科技大学, 2022.",
    "[2] 张敏. 面向中小学的交互式智慧课堂系统的设计与实现[D]. 济南: 山东大学, 2017.",
    "[3] 赵权. 基于移动互联网的智慧课堂系统设计与实现[D]. 北京: 北京工业大学, 2017.",
    "[4] 刘春祥. 智慧教室教学系统的设计与实现[D]. 哈尔滨: 哈尔滨工业大学, 2017.",
    "[5] 牟建明. 自适应学习的高中数学智能题库系统[D]. 成都: 电子科技大学, 2019.",
    "[6] 郝彦. 基于题库信息的智能试题库系统的设计与实现[D]. 武汉: 华中科技大学, 2006.",
    "[7] 白莉莉. 随机组题算法的研究与通用智能题库系统的设计[D]. 沈阳: 东北大学, 2007.",
    "[8] 强劼. 智能组卷在线考试系统的设计与实现[D]. 苏州: 苏州大学, 2012.",
    "[9] 董晓璇. 基于智能组卷策略在线作业和考试系统的设计与实现[D]. 上海: 东华大学, 2017.",
    "[10] 全先铮. 无纸化随机抽题考试系统的设计与实现[D]. 青岛: 青岛理工大学, 2018.",
    "[11] 黄鹏, 高雅濛, 程小贤. 基于JMeter的接口拨测系统设计[J]. 机电信息, 2024(07):26-29.",
    "[12] 朱二华. 基于Vue.js的Web前端应用研究[J]. 科技与创新, 2017(20):119-121.",
    "[13] 王伊, 黄韵欣, 刘晋泽, 李骁, 王韶红. 基于共享题库的云考试系统设计与实现[J]. 电脑与信息技术, 2021, 29(04):38-41.",
    "[14] 周希禹. 自适应学习系统中推荐方法的研究与应用[D]. 呼和浩特: 内蒙古大学, 2022.",
    "[15] 王强. 基于协同过滤的个性化推荐算法研究及系统实现[D]. 成都: 西南交通大学, 2017.",
    "[16] Dikli S. An overview of automated scoring of essays[J]. Journal of Technology, Learning, and Assessment, 2006, 5(1).",
    "[17] Rudner L M, Liang T. Automated essay scoring using Bayes' theorem[J]. Journal of Technology, Learning, and Assessment, 2002, 1(2).",
    "[18] Mohler M, Bunescu R, Mihalcea R. Learning to grade short answer questions using semantic similarity measures and dependency graph alignments[C]//Proceedings of the 49th Annual Meeting of the Association for Computational Linguistics: Human Language Technologies. Portland: Association for Computational Linguistics, 2011:752-762.",
    "[19] Burrows S, Gurevych I, Stein B. The eras and trends of automatic short answer grading[J]. International Journal of Artificial Intelligence in Education, 2015, 25(1):60-117.",
    "[20] El-Rahman S A, Zolait A H. Automated test paper generation using utility based agent and shuffling algorithm[J]. International Journal of Web-Based Learning and Teaching Technologies, 2019, 14(1):69-83.",
]


CITATION_CHECKLIST = [
    {
        "index": 1,
        "section": "一、绪论 / 研究背景",
        "excerpt": "智慧课堂正在由单一的信息化展示环境转向以学习数据和课堂交互为支撑的综合教学场景[1]。",
        "reference": REFERENCES[0],
        "query": "面向智慧课堂的智能题库系统设计与实现",
        "note": "中文学位论文，按题名在 CNKI 学位库检索。",
    },
    {
        "index": 2,
        "section": "一、绪论 / 研究背景",
        "excerpt": "面向基础教育场景的智慧课堂建设也越来越强调资源协同、课堂互动与过程评价的一体化设计[2]。",
        "reference": REFERENCES[1],
        "query": "面向中小学的交互式智慧课堂系统的设计与实现",
        "note": "中文学位论文，按题名在 CNKI 学位库检索。",
    },
    {
        "index": 3,
        "section": "一、绪论 / 研究背景",
        "excerpt": "移动互联条件下的智慧课堂系统已经能够把资源发布、课堂反馈和学习记录整合到同一业务链中[3]。",
        "reference": REFERENCES[2],
        "query": "基于移动互联网的智慧课堂系统设计与实现",
        "note": "中文学位论文，按题名在 CNKI 学位库检索。",
    },
    {
        "index": 4,
        "section": "一、绪论 / 研究背景",
        "excerpt": "不少教学系统仍停留在数字化管理阶段，对学习行为数据的持续挖掘和教学反馈支持仍显不足[4]。",
        "reference": REFERENCES[3],
        "query": "智慧教室教学系统的设计与实现",
        "note": "中文学位论文，按题名在 CNKI 学位库检索。",
    },
    {
        "index": 5,
        "section": "一、绪论 / 研究背景",
        "excerpt": "围绕智能题库的研究已经从静态试题存储逐步转向自适应训练与学习支持[5]。",
        "reference": REFERENCES[4],
        "query": "自适应学习的高中数学智能题库系统",
        "note": "网络检索可见百度学术结果，来源指向 kns.cnki.net。",
    },
    {
        "index": 6,
        "section": "一、绪论 / 研究背景",
        "excerpt": "如果题库系统只完成题目录入，而缺少知识点组织、结果反馈和后续分析，就难以真正服务教学过程[6]。",
        "reference": REFERENCES[5],
        "query": "基于题库信息的智能试题库系统的设计与实现",
        "note": "中文学位论文，按题名在 CNKI 学位库检索。",
    },
    {
        "index": 7,
        "section": "一、绪论 / 研究背景",
        "excerpt": "组题策略与题库结构设计会直接影响系统的实用性与扩展性[7]。",
        "reference": REFERENCES[6],
        "query": "随机组题算法的研究与通用智能题库系统的设计",
        "note": "中文学位论文，按题名在 CNKI 学位库检索。",
    },
    {
        "index": 8,
        "section": "一、绪论 / 研究目标与内容",
        "excerpt": "实现题库、组卷、考试、练习、错题本、班级管理与数据分析模块，形成从资源组织到考试反馈的完整业务链[8]。",
        "reference": REFERENCES[7],
        "query": "智能组卷在线考试系统的设计与实现",
        "note": "网络检索可见苏州大学学位论文题名与摘要信息。",
    },
    {
        "index": 9,
        "section": "一、绪论 / 研究目标与内容",
        "excerpt": "引入 HanLP 自然语言处理库，研究文本相似度计算算法，并参考在线作业与考试系统中的智能处理思路给出参考解析[9]。",
        "reference": REFERENCES[8],
        "query": "基于智能组卷策略在线作业和考试系统的设计与实现",
        "note": "中文学位论文，按题名在 CNKI 学位库检索。",
    },
    {
        "index": 10,
        "section": "一、绪论 / 研究目标与内容",
        "excerpt": "结合无纸化随机抽题考试场景检验课堂使用的可操作性[10]。",
        "reference": REFERENCES[9],
        "query": "无纸化随机抽题考试系统的设计与实现",
        "note": "中文学位论文，按题名在 CNKI 学位库检索。",
    },
    {
        "index": 11,
        "section": "一、绪论 / 论文结构；六、系统测试 / 压力测试",
        "excerpt": "结合接口压测思路分析系统在教学高频操作下的运行状态[11]；压力测试采用 JMeter 作为测试工具[11]。",
        "reference": REFERENCES[10],
        "query": "基于JMeter的接口拨测系统设计",
        "note": "网络检索可见期刊条目信息。",
    },
    {
        "index": 12,
        "section": "二、相关技术与理念 / Vue.3 框架",
        "excerpt": "Vue 框架在组件化组织、响应式状态维护和渐进式开发方面具有较好的工程适配性[12]。",
        "reference": REFERENCES[11],
        "query": "基于Vue.js的Web前端应用研究",
        "note": "中文期刊论文，按题名在 CNKI 期刊库检索。",
    },
    {
        "index": 13,
        "section": "三、需求分析 / 角色与业务场景",
        "excerpt": "统一题库、统一考试记录和统一用户管理有助于支撑多角色协同场景[13]。",
        "reference": REFERENCES[12],
        "query": "基于共享题库的云考试系统设计与实现",
        "note": "网络检索可见期刊信息与 DOI。",
    },
    {
        "index": 14,
        "section": "四、系统总体设计 / 错题巩固与推荐流程设计",
        "excerpt": "应根据学生历史作答结果持续调整后续训练内容[14]。",
        "reference": REFERENCES[13],
        "query": "自适应学习系统中推荐方法的研究与应用",
        "note": "中文学位论文，按题名在 CNKI 学位库检索。",
    },
    {
        "index": 15,
        "section": "四、系统总体设计 / 错题巩固与推荐流程设计",
        "excerpt": "历史行为数据能够为后续资源分发提供可量化依据[15]。",
        "reference": REFERENCES[14],
        "query": "基于协同过滤的个性化推荐算法研究及系统实现",
        "note": "中文学位论文，按题名在 CNKI 学位库检索。",
    },
    {
        "index": 16,
        "section": "四、系统总体设计 / 智能评分算法设计",
        "excerpt": "课堂场景下的主观题评价应在效率、一致性和可解释性之间取得平衡[16]。",
        "reference": REFERENCES[15],
        "query": "An overview of automated scoring of essays",
        "note": "英文文献，建议在 CNKI 外文库按原题名检索。",
    },
    {
        "index": 17,
        "section": "四、系统总体设计 / 智能评分算法设计",
        "excerpt": "基于词项特征的统计建模仍具有可用性[17]。",
        "reference": REFERENCES[16],
        "query": "Automated essay scoring using Bayes' theorem",
        "note": "英文文献，建议在 CNKI 外文库按原题名检索。",
    },
    {
        "index": 18,
        "section": "四、系统总体设计 / 智能评分算法设计",
        "excerpt": "引入词汇语义与结构信息能够提升短答案评分效果[18]。",
        "reference": REFERENCES[17],
        "query": "Learning to grade short answer questions using semantic similarity measures and dependency graph alignments",
        "note": "英文会议论文，建议在 CNKI 外文库按原题名检索。",
    },
    {
        "index": 19,
        "section": "四、系统总体设计 / 智能评分算法设计",
        "excerpt": "轻量级方法适合教学系统快速部署，但在深层语义判断上仍存在局限[19]。",
        "reference": REFERENCES[18],
        "query": "The eras and trends of automatic short answer grading",
        "note": "英文期刊论文，建议在 CNKI 外文库按原题名检索。",
    },
    {
        "index": 20,
        "section": "五、系统详细实现 / 系统关键算法实现",
        "excerpt": "围绕题型约束、难度控制和题目去重进行组卷，仍然是教学系统中较实用的实现思路[20]。",
        "reference": REFERENCES[19],
        "query": "Automated test paper generation using utility based agent and shuffling algorithm",
        "note": "英文期刊论文，建议在 CNKI 外文库按原题名检索。",
    },
]


def collect_namespaces(xml_bytes: bytes) -> dict[str, str]:
    namespaces: dict[str, str] = {}
    for _, value in ET.iterparse(io.BytesIO(xml_bytes), events=("start-ns",)):
        prefix, uri = value
        if prefix not in namespaces:
            namespaces[prefix] = uri
    for prefix, uri in namespaces.items():
        ET.register_namespace(prefix, uri)
    return namespaces


def qn(namespaces: dict[str, str], tag: str) -> str:
    prefix, local = tag.split(":")
    return f"{{{namespaces[prefix]}}}{local}"


def paragraph_text(paragraph: ET.Element, namespaces: dict[str, str]) -> str:
    text_parts = []
    for node in paragraph.findall(".//w:t", namespaces):
        text_parts.append(node.text or "")
    return "".join(text_parts).strip()


def ensure_run(paragraph: ET.Element, namespaces: dict[str, str], text: str, color: str = "FF0000") -> None:
    run = ET.Element(qn(namespaces, "w:r"))
    run_properties = ET.SubElement(run, qn(namespaces, "w:rPr"))
    color_node = ET.SubElement(run_properties, qn(namespaces, "w:color"))
    color_node.set(qn(namespaces, "w:val"), color)
    text_node = ET.SubElement(run, qn(namespaces, "w:t"))
    if text[:1].isspace() or text[-1:].isspace():
        text_node.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    text_node.text = text
    paragraph.append(run)


def replace_paragraph_text(paragraph: ET.Element, namespaces: dict[str, str], text: str) -> None:
    paragraph_properties = paragraph.find("w:pPr", namespaces)
    for child in list(paragraph):
        if paragraph_properties is None or child is not paragraph_properties:
            paragraph.remove(child)
    ensure_run(paragraph, namespaces, text)


def find_direct_body_paragraphs(body: ET.Element, namespaces: dict[str, str]) -> list[ET.Element]:
    return [child for child in list(body) if child.tag == qn(namespaces, "w:p")]


def find_paragraph_by_prefix(paragraphs: list[ET.Element], namespaces: dict[str, str], prefix: str) -> ET.Element:
    matches = [paragraph for paragraph in paragraphs if paragraph_text(paragraph, namespaces).startswith(prefix)]
    if len(matches) != 1:
        raise RuntimeError(f"Expected exactly one paragraph for prefix {prefix!r}, found {len(matches)}")
    return matches[0]


def insert_references(body: ET.Element, paragraphs: list[ET.Element], namespaces: dict[str, str]) -> None:
    heading = find_paragraph_by_prefix(paragraphs, namespaces, "参考文献")
    thanks = find_paragraph_by_prefix(paragraphs, namespaces, "致谢")

    body_children = list(body)
    heading_index = body_children.index(heading)
    thanks_index = body_children.index(thanks)
    if thanks_index <= heading_index:
        raise RuntimeError("Reference heading appears after 致谢 or could not determine insertion range.")

    reference_paragraphs = [
        child
        for child in body_children[heading_index + 1 : thanks_index]
        if child.tag == qn(namespaces, "w:p") and paragraph_text(child, namespaces)
    ]
    if not reference_paragraphs:
        raise RuntimeError("Could not find existing reference paragraph templates.")

    template = copy.deepcopy(reference_paragraphs[0])

    for paragraph in reference_paragraphs:
        body.remove(paragraph)

    insert_at = list(body).index(thanks)
    for reference in REFERENCES:
        new_paragraph = copy.deepcopy(template)
        replace_paragraph_text(new_paragraph, namespaces, reference)
        body.insert(insert_at, new_paragraph)
        insert_at += 1


def build_checklist() -> str:
    lines = [
        "# 智能题库论文引文核对清单",
        "",
        "本清单对应 `面向智慧课堂的智能题库系统设计与实现_参考文献重筛红字版.docx`。",
        "所有条目均采用题名检索思路整理，中文文献建议在 CNKI 学位库或期刊库检索，英文文献建议在 CNKI 外文库按原题名检索。",
        "",
        "| 编号 | 首次落点 | 语句摘录 | 文献 | CNKI检索关键词 | 备注 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]

    for item in CITATION_CHECKLIST:
        query_url = f"https://kns.cnki.net/kns8s/defaultresult/index?kw={urllib.parse.quote(item['query'])}"
        lines.append(
            "| {index} | {section} | {excerpt} | {reference} | "
            "[{query}]({query_url}) | {note} |".format(
                index=item["index"],
                section=item["section"],
                excerpt=item["excerpt"],
                reference=item["reference"].replace("|", "\\|"),
                query=item["query"],
                query_url=query_url,
                note=item["note"],
            )
        )

    lines.extend(
        [
            "",
            "## 统计核对",
            "",
            "- 中文文献：15 篇",
            "- 英文文献：5 篇",
            f"- 参考文献总数：{len(REFERENCES)} 篇",
            "",
            "## 使用说明",
            "",
            "- 文中所有红色段落、红色引文编号和红色参考文献条目均为本次修订内容。",
            "- 本次修订遵循“一个被引用句对应一篇文献”的规则；若同一段落出现多条文献，均通过拆句处理。",
            "- 若知网页面需要登录，直接使用题名检索即可定位到对应文献。",
        ]
    )
    return "\n".join(lines) + "\n"


def rebuild_docx() -> None:
    if not SOURCE_DOCX.exists():
        raise FileNotFoundError(f"Source document not found: {SOURCE_DOCX}")

    with zipfile.ZipFile(SOURCE_DOCX, "r") as source_zip:
        document_xml = source_zip.read("word/document.xml")
        namespaces = collect_namespaces(document_xml)
        root = ET.fromstring(document_xml)
        body = root.find("w:body", namespaces)
        if body is None:
            raise RuntimeError("Could not locate document body in source DOCX.")

        paragraphs = find_direct_body_paragraphs(body, namespaces)

        for update in PARAGRAPH_UPDATES:
            paragraph = find_paragraph_by_prefix(paragraphs, namespaces, update["find"])
            replace_paragraph_text(paragraph, namespaces, update["new"])

        insert_references(body, paragraphs, namespaces)

        new_document_xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)

        with zipfile.ZipFile(OUTPUT_DOCX, "w") as output_zip:
            for item in source_zip.infolist():
                data = source_zip.read(item.filename)
                if item.filename == "word/document.xml":
                    data = new_document_xml
                output_zip.writestr(item, data)

    CHECKLIST_PATH.write_text(build_checklist(), encoding="utf-8")


if __name__ == "__main__":
    rebuild_docx()
    print(f"Generated: {OUTPUT_DOCX}")
    print(f"Generated: {CHECKLIST_PATH}")
