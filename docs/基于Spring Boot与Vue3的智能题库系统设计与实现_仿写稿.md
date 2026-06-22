# 基于Spring Boot与Vue3的智能题库系统设计与实现

## 内容摘要

伴随教育数字化持续推进，题库管理、在线练习和过程性评价越来越依赖信息系统支撑。传统题库平台通常把题目维护、组卷、考试和结果分析拆成几段分散流程，教师在多个页面之间来回切换，学生端又缺少稳定的错题沉淀和学习反馈。时间一长，系统里虽然积累了不少数据，但真正能够转化为教学帮助的信息并不多。

围绕这一现实问题，本文结合当前项目的真实实现，设计并完成了一套基于Spring Boot与Vue3的智能题库系统。系统采用前后端分离的B/S架构。前端以Vue3、Element Plus和ECharts完成页面交互与数据展示，后端以Spring Boot3、MyBatis-Plus和MySQL承载认证、题库、练习、试卷、考试和统计分析等核心业务，简答题评分则结合HanLP分词和余弦相似度实现自动判分。系统覆盖题目维护、知识点管理、专项练习、错题重做、手动组卷、在线考试、人工批改与成绩统计等完整链路。

从运行逻辑看，这个系统的重点不在于堆砌复杂功能，而在于把教师出题、学生练习、考试提交和结果分析接成一条连续的数据链。教师可以更顺手地维护题目与试卷，学生也能在练习后及时看到解析、错题归档和知识点反馈。实践表明，面向教学场景的题库平台不必一开始就追求很重的算法设计，先把流程理顺、把数据打通，系统就已经能够产生相当直接的价值。

关键词：智能题库；在线练习；在线考试；Spring Boot；Vue3

[[PAGE_BREAK]]

## Abstract

With the continuous advancement of educational informatization, question bank management, online practice, and process-based evaluation increasingly rely on information systems. Many traditional platforms still separate question maintenance, paper assembly, examination delivery, and result analysis into disconnected workflows. Teachers have to switch between multiple interfaces, while students often receive limited feedback after practice. As a result, a large amount of data may be stored, but only a small part of it can be turned into effective teaching support.

To address this problem, this paper designs and implements an intelligent question bank system based on Spring Boot and Vue3 according to the actual structure of the current project. The system adopts a front-end and back-end separated B/S architecture. Vue3, Element Plus, and ECharts are used on the front end to support interaction and visual presentation. Spring Boot3, MyBatis-Plus, and MySQL are used on the back end to support authentication, question management, practice, paper management, examination, and statistical analysis. For short-answer scoring, HanLP word segmentation and cosine similarity are combined to provide automatic evaluation.

The main value of the system lies in connecting question editing, student practice, exam submission, manual grading, and learning analytics into a unified data flow. Teachers can manage questions and papers more efficiently, and students can obtain answer analysis, wrong-question accumulation, and knowledge-point feedback in time. The implementation shows that, for a teaching-oriented platform, a clear process and consistent data organization are often more important than an overly complex technical stack.

Key words: Intelligent question bank; Online practice; Online examination; Spring Boot; Vue3

[[PAGE_BREAK]]

## 目 录

[[TOC]]

[[PAGE_BREAK]]

# 一、 绪论

## （一） 研究背景

近几年，学校教学活动正在从单一的课堂讲授逐步转向“课堂学习、课后练习、阶段测试、数据反馈”并行推进的模式。这个变化不算突然，却很扎实。教师需要越来越频繁地维护题目、组织练习、安排考试和查看学生成绩，学生则希望在完成答题后立刻获得解析、错因提示以及阶段性学习反馈。教学场景本身已经变了，题库系统如果还停留在简单的“录题”和“查分”层面，就很难支撑日常使用[1]。

从现有产品形态来看，传统题库平台普遍存在几个共性问题。其一，题目管理和练习管理之间衔接不紧，教师录入的知识点、难度和题型信息，到了练习和考试阶段没有被充分利用。其二，学生练习结束以后虽然能看到结果，但错题沉淀、推荐复习和后续统计往往是分散的。其三，系统有时更像一个静态数据仓库，数据存进去了，却没有真正参与教学过程。

当前项目正是在这样的背景下展开设计与实现。系统以智能题库为核心，将题目维护、专项练习、错题本、试卷编辑、在线考试、人工批改和成绩统计放在同一套业务链中处理。换句话说，题库不再只是一个“放题目的地方”，而成为练习、考试和分析的统一数据入口。

## （二） 研究意义

本研究首先具有比较直接的应用价值。对于教师而言，系统把题库管理、组卷、考试发布和批改工作串联起来，减少了重复录入和重复维护。对于学生而言，系统提供了更稳定的练习入口，也保留了错题重做、成绩查询和学习趋势查看等功能。很多时候，教学系统是否好用，看的不是单个模块有多复杂，而是常见操作是不是顺手，结果是不是能及时反馈回来。

从技术实现角度看，本文也具有一定的参考意义。系统采用Vue3与Spring Boot3构建前后端分离架构，结合MyBatis-Plus完成数据访问，并将HanLP用于简答题自动评分，将ECharts用于学习统计展示。技术本身并不追求花哨，但它们在当前项目中形成了较清楚的职责分工。这种实现方式对中小规模教学平台具有一定借鉴价值[2]。

# 二、 系统关键技术介绍

## （一） MVVM

MVVM是当前前端系统中较常见的一种组织方式。它把界面展示、状态变化和业务逻辑拆分为相对独立的部分，从而降低视图层与数据层之间的直接耦合。在教学类系统中，这种分层尤其有用，因为页面状态变化频繁，表单、列表、图表和弹窗之间联动较多，如果没有清晰的组织方式，代码很快就会变得难以维护。

在本系统中，MVVM的价值主要体现在题目编辑、试卷维护、考试详情和统计分析等页面。页面负责展示数据，响应式状态负责承接用户输入和接口返回结果，方法逻辑再把这些状态转成接口请求或视图变化。这样一来，前端代码的层次会更清楚，后续扩展也更稳。

## （二） Vue3前端框架

Vue3是本系统前端实现的核心框架。它保留了易上手、渐进式增强和组件化开发的优点，同时在响应式能力、逻辑复用和工程组织方面更成熟。对于题库系统这类交互较密集的应用来说，Vue3能够较好地支撑页面拆分、状态维护和组件复用[3]。

### 1. 组合式API（Composition API）

组合式API使前端逻辑可以围绕业务语义组织，而不必被动地分散到 `data`、`methods` 和 `computed` 等固定区域。像题目编辑页、考试统计页和首页仪表盘这类页面，往往同时包含列表加载、筛选条件、图表渲染和弹窗控制。采用组合式API之后，相关状态与行为可以放在一起，阅读成本明显下降。

### 2. Vue Router路由组织

本系统包含登录、首页、题库管理、练习、试卷、考试、批改和统计等多个页面，业务跨度较大。Vue Router负责把这些功能入口组织成可维护的路由结构，并结合路由守卫完成登录状态校验。页面刷新之后，系统会优先读取本地缓存；若缓存不存在，再调用 `/auth/me` 回查会话状态，这样能够保证单页应用在刷新场景下仍保持基本可用。

### 3. Element Plus组件化界面

Element Plus为系统提供了表单、表格、分页、弹窗、评分组件和消息反馈等基础能力。题目编辑页中的多题型动态表单、考试统计页中的下拉切换、练习页中的对话框配置，都是在组件体系基础上完成的。这样做的好处很实际：页面开发速度更快，样式也更统一。

## （三） Spring Boot3

Spring Boot3承担了系统后端的主要业务组织工作。它简化了工程初始化、配置管理、接口开发和服务启动流程，使开发者能够把更多精力放在认证、题库、练习和考试这些业务逻辑上[4]。对于当前项目这种功能点较多、模块边界相对明确的系统来说，Spring Boot3既能保持工程结构清晰，也便于后续调试和部署。

## （四） MyBatis-Plus持久层框架

MyBatis-Plus是在MyBatis基础上进行增强的持久层框架。它保留了SQL可控的特点，同时又减少了样板式增删改查代码。当前项目中的用户、题目、试卷、考试记录和错题记录等实体，都通过MyBatis-Plus完成数据库读写。这样既保证了开发效率，也为复杂查询留出了空间[5]。

## （五） MySQL数据库

MySQL用于保存系统中的核心业务数据，包括用户信息、题目数据、知识点、练习记录、试卷、考试记录和答题明细等。题库系统的数据结构既包含基础信息，也包含明显的关联关系，因此关系型数据库依然是较稳妥的选择。通过合理划分表结构和索引字段，MySQL能够满足当前项目在查询、统计和事务处理方面的基本需求[6]。

## （六） Spring Security

系统的接口保护依赖Spring Security完成。当前实现没有采用完全无状态的Token认证，而是使用会话与安全上下文结合的方式处理登录状态。用户登录成功后，后端会把 `userId`、`username` 和 `role` 写入 `HttpSession`，随后由过滤器把会话信息转换成Spring Security可识别的认证对象。这个方案相对直接，适合当前阶段的项目规模。

## （七） HanLP与ECharts

HanLP主要用于简答题自动评分中的中文分词与预处理。系统不会简单地把学生答案与标准答案做整句字符串对比，而是先进行分词、停用词过滤，再以词频向量的形式计算余弦相似度。这样处理以后，简答题评分的容错性会更好，也更符合教学场景的实际需要。

ECharts则主要服务于统计分析页面。成绩分布直方图、成绩趋势折线图和班级对比雷达图都依赖ECharts完成渲染。对教师来说，统计图的意义不只是“好看”，更重要的是把原本分散在记录表里的数据整理成一眼能看懂的结构。

# 三、 系统需求分析

## （一） 系统概述

本系统面向学生、教师和管理员三类用户，目标是构建一套围绕题库展开的在线练习与考试平台。学生侧重使用练习、考试、成绩和错题相关功能；教师侧重管理题目、试卷、考试和批改流程；管理员则负责用户、班级和基础信息维护。不同角色的操作入口不完全相同，但底层数据保持统一。

从业务链路上看，系统的核心流程可以概括为三条。第一条是“题目录入与知识点维护”链路，决定题库数据质量。第二条是“练习、判分与错题沉淀”链路，直接对应学生日常学习使用。第三条是“组卷、考试、批改与统计反馈”链路，它更贴近教师的教学管理场景。这三条链路互相依赖，没有哪一条是孤立存在的。

## （二） 系统功能性需求

### 1. 学生端功能需求

学生端是系统使用频率最高的一部分，其功能设计强调简洁和连贯。用户登录后需要能够快速开始练习，或者进入已发布的考试。练习模块支持随机练习、专项练习和错题练习三种模式。随机练习适合日常巩固，专项练习更适合针对知识点查漏补缺，错题练习则用于回看历史薄弱题目。

除了答题本身，学生端还应提供结果反馈。练习提交后，系统需要展示正确答案、题目解析以及本次练习的正确率和知识点分析；考试完成后，学生需要能够查看成绩、排名和题型得分情况。若系统只负责“收答案”，却不给出清晰反馈，它对学生的帮助就会大打折扣。

学生端还应具备一定的学习追踪能力。首页需要展示本周练习正确率、本周学习时长和连续学习天数等指标，帮助学生形成阶段性认识。错题本则需要支持未掌握题目筛选、已掌握标记和推荐练习，保证练习行为能够延续到后续复习。

### 2. 教师与管理端功能需求

教师与管理端的功能设计更强调流程管理。题库管理模块需要支持题目新增、编辑、删除、搜索和分页查询，并允许按知识点、难度和题型组织题目。知识点维护不能缺位，因为后续的专项练习、错题推荐和统计分析都依赖这一层分类信息。

在试卷与考试方面，系统应支持手动组卷、试卷复制、试卷发布、考试创建、考试取消、考试状态刷新和人工批改等功能。教师创建考试后，系统需要能够根据班级范围限制参与对象，并在学生交卷后完成客观题判分与简答题待批改处理。

管理端还需要提供统计与可视化能力。单次考试结束后，教师不仅要知道谁考了多少分，更希望看到成绩分布、趋势变化以及个人与班级平均水平之间的差异。统计模块的价值就在这里，它把原始记录转换成可直接用于教学分析的结果。

## （三） 系统非功能性需求

### 1. 性能需求

系统主要服务于中小规模教学场景，因此性能目标不以极端高并发为主，而以日常稳定为先。常见列表查询和表单提交应保持较快响应，学生提交练习和考试时不能出现明显卡顿，统计页面在中等数据量下也应保证可接受的图表渲染速度。

### 2. 安全性要求

安全性主要体现在账户管理和接口访问控制上。系统需要保证未登录用户不能访问受限页面，登录后的角色信息也应在后续请求中得到校验。除此之外，成绩、答题记录和用户资料都属于较敏感的数据，接口设计需要尽量避免越权访问。

### 3. 易用性要求

题库系统是高频使用工具，界面是否顺手很重要。学生端页面应尽量减少不必要的跳转，让练习开始、答题提交和结果查看保持连贯；教师端则需要在题目维护、组卷和批改操作中减少重复输入，避免流程过长。

### 4. 可维护性要求

随着课程内容和题目数量增加，系统会持续迭代。代码结构是否清晰、模块边界是否明确、数据库表设计是否便于扩展，都会直接影响后续维护成本。当前项目采用前后端分离与分层组织方式，正是为了给后续调整预留空间。

## （四） 系统功能结构图

[此处插入图3.1 智能题库系统功能结构图]

系统功能结构图可以按“学生端”“教师端”“公共服务”三层组织。学生端包含练习、考试、错题本和成绩查看；教师端包含题库管理、试卷管理、考试管理、人工批改和统计分析；公共服务层则包含认证、会话校验、数据存储和日志处理等基础能力。这样划分后，各模块之间的责任边界会比较清楚。

# 四、 系统设计

## （一） 系统架构设计

本系统整体采用前后端分离的B/S架构，按照职责可以划分为表现层、业务逻辑层和数据存储层。表现层由Vue3单页应用承担，负责题目展示、表单交互、考试页面、结果反馈和图表统计。业务逻辑层基于Spring Boot3构建，负责认证、题库、练习、试卷、考试和统计服务。数据存储层使用MySQL保存核心业务数据，并通过MyBatis-Plus完成访问。

从请求链路看，前端统一通过Axios访问 `/api` 接口，并在请求阶段开启 `withCredentials`，把会话状态带到服务端。用户登录成功后，后端会把用户身份写入 `HttpSession`，随后由过滤器将会话数据转换为Spring Security可识别的认证对象。前端刷新页面时，路由守卫会优先检查缓存，必要时调用 `/auth/me` 回查登录状态。这条链路虽然不复杂，但比较稳。

[此处插入图4.1 智能题库系统架构图]

系统架构的关键不在于层数多，而在于接口边界清楚。题目、试卷、考试、练习和统计虽然业务不同，但都通过统一的接口风格与相近的数据结构组织。这样一来，前端复用和后端扩展都会更顺手。

## （二） 数据库设计

### 1. 数据库设计

数据库设计围绕“用户、题目、试卷、考试、作答记录、错题记录、知识点”七类核心对象展开。用户表负责保存账户与角色信息，题目表承载题干、答案、解析、难度和知识点，试卷表与试卷题目关联表用于组织考试题目，练习表与考试记录表用于记录过程数据，答题记录表则负责保存每道题的作答结果。

从业务需求出发，当前系统的数据关系有两个特点。第一，题库数据是基础。无论练习还是考试，最终都要回到题目与知识点。第二，过程数据是闭环核心。若没有练习记录、考试记录和答题记录，后续统计分析就只能停留在静态展示层面。

### 2. ER图

[此处插入图4.2 智能题库系统ER图]

ER图应重点体现用户与练习、用户与考试记录、试卷与题目、题目与知识点、用户与错题本之间的关联关系。对本系统来说，ER图不只是论文中的示意图，它直接影响后端服务和统计分析的实现方式。

### 3. 数据库核心表结构设计

表4.1给出了当前系统的核心表结构概要。

| 表名 | 关键字段 | 主要作用 |
| --- | --- | --- |
| `user` | `username`、`password`、`role`、`class_name` | 保存学生、教师与管理员账户信息 |
| `question` | `content`、`type`、`answer`、`difficulty`、`knowledge_point_id` | 保存题目主体信息、题型和知识点归属 |
| `knowledge_point` | `name`、`description` | 维护知识点分类，为专项练习与统计分析提供基础 |
| `practice` | `user_id`、`mode`、`created_at`、`finished_at` | 保存学生发起练习的记录 |
| `wrong_book` | `user_id`、`question_id`、`wrong_count`、`status` | 保存错题、掌握状态和复习轨迹 |
| `paper` | `name`、`course`、`total_score`、`duration_minutes` | 保存试卷基础信息 |
| `paper_question` | `paper_id`、`question_id`、`display_order`、`score` | 保存试卷与题目的关联关系 |
| `exam` | `paper_id`、`target_class`、`start_time`、`end_time` | 保存考试计划与时间范围 |
| `exam_record` | `exam_id`、`user_id`、`total_score`、`status` | 保存学生考试提交与批改状态 |
| `answer_record` | `record_id`、`record_type`、`question_id`、`user_answer`、`score` | 保存练习与考试中每道题的作答明细 |

上述表结构能够覆盖当前项目的主要业务需求。题库数据、过程数据和统计数据之间的关系比较清晰，这也是后续练习分析、考试统计和错题推荐能够顺利实现的基础。

# 五、 系统配置与实现

## （一） 开发环境与配置

### 1. 后端开发环境

后端部分基于Spring Boot工程构建，当前项目的主要开发环境如表5.1所示。

| 项目 | 配置 |
| --- | --- |
| 操作系统 | Windows 11 |
| JDK版本 | JDK 17 |
| 核心框架 | Spring Boot 3.2.1 |
| 持久层框架 | MyBatis-Plus 3.5.5 |
| 构建工具 | Maven 3.9 |
| 数据库 | MySQL 8.0 |

### 2. 前端开发环境

前端部分采用Vue3单页应用方案，依赖Vite完成开发与构建。主要环境见表5.2。

| 项目 | 配置 |
| --- | --- |
| Node.js版本 | v24.12.0 |
| 前端框架 | Vue 3.5.26 |
| UI组件库 | Element Plus 2.13.0 |
| 图表组件 | ECharts 5.5.0 |
| 构建工具 | Vite 7.3.0 |
| 开发工具 | VS Code |

### 3. 数据分析与运行环境

除常规前后端环境外，系统还使用HanLP完成简答题文本预处理与相似度评分，并在前端通过ECharts展示成绩统计结果。相关运行配置见表5.3。

| 项目 | 配置 |
| --- | --- |
| 中文分词组件 | HanLP portable-1.8.4 |
| 会话方式 | `HttpSession` + Spring Security |
| 接口基础路径 | `http://localhost:8080/api` |
| 前端请求策略 | Axios + `withCredentials` |
| 简答题阈值 | `scoring.threshold.similarity = 0.6` |

## （二） 核心系统页面展示

### 1. 学生端页面展示

学生端首页承担了较强的导航作用。页面会展示快捷入口、最近练习或测试记录，以及本周练习正确率、学习时长和连续学习天数等指标。这样的布局不花哨，但很实用。学生进入系统后，不需要先理解复杂菜单，就能直接开始一次练习，或者继续未完成的学习任务。

练习页面侧重作答效率。系统支持随机练习、专项练习和错题练习三种模式，学生进入后可按题型完成作答并即时获得结果反馈。若题目答错，系统会自动将其写入错题本；若答对，也会累计正确次数。考试页面则增加了剩余时间展示、交卷入口和考试状态判断，使页面更贴近正式测试场景。

[此处插入图5.1 学生端首页与快捷入口页面截图]

[此处插入图5.2 学生端练习答题与结果反馈页面截图]

### 2. 教师端页面展示

教师端的核心页面包括题库管理、试卷编辑、考试列表、人工批改和成绩统计。题库管理页支持题目搜索、分页、按题型区分和动态编辑表单；试卷编辑页则允许教师选择题目、设置顺序和分值，并保存为可继续维护的试卷。考试列表页用于发布考试、查看状态和进入批改流程。

成绩统计页更偏向分析使用。页面会展示成绩分布直方图、提交时间趋势折线图，以及个人与班级平均水平的雷达对比图。教师不需要逐行查看记录表，就能够快速识别班级总体表现和学生差异。

[此处插入图5.3 教师端题库管理与试卷编辑页面截图]

[此处插入图5.4 教师端人工批改与成绩统计页面截图]

## （三） 核心系统代码实现

### 1. 登录认证模块核心代码

登录认证模块负责处理用户登录、会话保持和受限接口访问。系统采用 `AuthController` 作为认证入口，在用户提交账号密码后，后端由 `UserServiceImpl.login` 完成账号查询、密码校验、最近登录时间更新以及会话写入。这里的实现并不复杂，但路径很清楚：能否登录、登录后身份如何保存、后续请求如何恢复认证信息，这三步都在代码中给出了明确答案。

登录成功后，系统并没有直接把结果返回给前端就结束，而是继续把会话状态送入安全链路中。`JwtAuthenticationFilter` 会在请求阶段读取 `HttpSession` 中的用户名和角色信息，并封装成 `UsernamePasswordAuthenticationToken` 写入 `SecurityContextHolder`。前端路由刷新时，再通过 `/auth/me` 回查当前登录状态，这样可以避免用户在页面刷新后被动退出。

核心代码如下：

```java
@Override
public Result login(LoginDto loginDto, HttpSession session) {
    QueryWrapper<User> queryWrapper = new QueryWrapper<>();
    queryWrapper.eq("username", loginDto.getUsername());
    User user = baseMapper.selectOne(queryWrapper);

    if (user == null) {
        return Result.error("401", "用户不存在");
    }
    if (!user.getPassword().equals(loginDto.getPassword())) {
        return Result.error("401", "密码错误");
    }

    user.setLastLoginAt(LocalDateTime.now());
    updateById(user);

    session.setAttribute("userId", user.getId());
    session.setAttribute("username", user.getUsername());
    session.setAttribute("role", user.getRole());

    user.setPassword(null);
    return Result.success(user);
}
```

```java
var session = request.getSession(false);
if (session != null && SecurityContextHolder.getContext().getAuthentication() == null) {
    Object username = session.getAttribute("username");
    Object role = session.getAttribute("role");
    if (username instanceof String u) {
        List<SimpleGrantedAuthority> authorities = role instanceof String r
                ? List.of(new SimpleGrantedAuthority("ROLE_" + r.toUpperCase()))
                : List.of();
        UsernamePasswordAuthenticationToken authentication =
                new UsernamePasswordAuthenticationToken(u, null, authorities);
        SecurityContextHolder.getContext().setAuthentication(authentication);
    }
}
```

### 2. 题库管理与知识点维护模块核心代码

题库管理模块是整个系统的数据起点。教师在管理端可以搜索题目、分页查看、编辑题干、设置题型、填写答案与解析，并为题目绑定知识点和难度等级。前端页面 `Question.vue` 根据题型动态切换表单内容，例如单选题和多选题需要显示四个选项输入框，而简答题只保留参考答案文本区域。这个页面看似普通，实际上承担了较多前端状态组织工作。

后端的 `QuestionController` 负责接收筛选条件和分页参数，并根据知识点、难度、题型和题干关键字查询题目。由于练习、试卷和考试都直接依赖题库数据，所以这里的接口设计必须尽量稳定，不能轻易改动字段含义。

核心代码如下：

```java
@GetMapping
public Result list(@RequestParam(defaultValue = "1") Integer page,
        @RequestParam(defaultValue = "10") Integer pageSize,
        @RequestParam(required = false) Long knowledgePointId,
        @RequestParam(required = false) Integer difficulty,
        @RequestParam(required = false) String type,
        @RequestParam(required = false) String content) {
    Page<Question> pageInfo = new Page<>(page, pageSize);
    QueryWrapper<Question> queryWrapper = new QueryWrapper<>();

    if (knowledgePointId != null) {
        queryWrapper.eq("knowledge_point_id", knowledgePointId);
    }
    if (difficulty != null) {
        queryWrapper.eq("difficulty", difficulty);
    }
    if (StringUtils.hasText(type)) {
        queryWrapper.eq("type", type);
    }
    if (StringUtils.hasText(content)) {
        queryWrapper.like("content", content);
    }

    return Result.success(questionService.page(pageInfo, queryWrapper));
}
```

```javascript
if (form.type === 'single' || form.type === 'multi') {
  const opts = [form.optionA, form.optionB, form.optionC, form.optionD]
  form.optionsJson = JSON.stringify(opts)
} else {
  form.optionsJson = null
}

if (form.type === 'multi') {
  form.answer = JSON.stringify(form.answerArr)
}

const method = form.id ? 'put' : 'post'
request[method]('/questions', form).then(res => {
  if (res.code === '200') {
    ElMessage.success('操作成功')
    dialogVisible.value = false
    load()
  }
})
```

通过这种实现方式，题目数据在录入阶段就已经完成了题型、选项、答案和知识点的基础整理，后续专项练习和考试统计才能真正利用这些结构化信息。

### 3. 练习与错题闭环模块核心代码

练习模块围绕“发起练习、提交答案、即时反馈、错题沉淀”这条主线展开。学生在 `Practice.vue` 中选择随机练习、专项练习或错题练习后，前端会把模式、知识点和是否只看未掌握题目等参数发送到 `/api/practices/start`。练习真正体现系统闭环能力的地方，落在答题提交之后。

`PracticeController.submit` 会先读取题目实体，再根据题型进入不同的判分分支：单选题和判断题采用直接比对，多选题转为集合后比较，简答题则调用 `ScoringServiceImpl` 计算相似度。判分完成后，系统还会同步写入 `AnswerRecord`，并把答错题目写入错题本；如果答对，则更新对应错题的正确次数。这样处理以后，练习结果不会停留在当前页面，而是继续参与后续复习。

核心代码如下：

```java
Question question = questionService.getById(dto.questionId());
boolean isCorrect = false;
double score = 0.0;

if ("short".equals(question.getType())) {
    double similarity = scoringService.evaluateShortAnswer(dto.answer(), question.getAnswer());
    if (similarity >= similarityThreshold) {
        isCorrect = true;
        score = question.getScore();
    }
} else if ("multi".equals(question.getType())) {
    if (checkMultiChoiceAnswer(question.getAnswer(), dto.answer())) {
        isCorrect = true;
        score = question.getScore();
    }
} else {
    if (Objects.equals(question.getAnswer(), dto.answer())) {
        isCorrect = true;
        score = question.getScore();
    }
}

AnswerRecord record = new AnswerRecord();
record.setRecordId(id);
record.setRecordType("PRACTICE");
record.setQuestionId(dto.questionId());
record.setUserAnswer(dto.answer());
record.setIsCorrect(isCorrect ? 1 : 0);
record.setScore((int) score);
answerRecordService.save(record);
```

```java
if (!isCorrect) {
    wrongBookService.addWrongQuestion((Long) userId, dto.questionId());
} else {
    wrongBookService.recordCorrectAnswer((Long) userId, dto.questionId());
}
```

错题本服务又把这条链路往后延伸了一步。系统保存错题次数、最近答错时间、最近练习时间和掌握状态，学生可以手动把题目标记为已掌握，也可以继续从未掌握题目中抽题练习。对学习系统而言，这样的闭环比单纯显示“对”或“错”更有意义。

### 4. 组卷、考试与人工批改模块核心代码

试卷与考试模块负责把题库数据组织为正式测评流程。教师在试卷编辑页中选择题目、设置顺序与分值，后端再通过 `PaperServiceImpl` 保存试卷主体信息和题目关联信息。这里采用“试卷主体 + 关联表”的设计，而不是把题目直接塞进试卷主表中，后续维护会更灵活。

考试发布以后，学生进入考试详情页完成作答。`ExamServiceImpl.submitExam` 在交卷时会统一读取试卷明细，逐题完成判分，并将答题结果写入 `AnswerRecord`。若考试开启人工批改，简答题先标记为待批改状态，由教师在批改页补充得分；若不开启人工批改，则由系统直接给出分数。这个处理过程把自动判分和人工批改放在了一套统一记录结构中，后续统计和排名也能直接复用。

核心代码如下：

```java
@Transactional(rollbackFor = Exception.class)
public Result createPaper(Paper paper, List<PaperQuestion> questions) {
    paper.setStatus(0);
    paper.setVersion(1);
    paper.setCreatedAt(LocalDateTime.now());
    paper.setUpdatedAt(LocalDateTime.now());
    save(paper);

    savePaperQuestions(paper.getId(), questions);
    return Result.success(paper);
}

private void savePaperQuestions(Long paperId, List<PaperQuestion> questions) {
    if (questions != null && !questions.isEmpty()) {
        for (int i = 0; i < questions.size(); i++) {
            PaperQuestion pq = questions.get(i);
            pq.setPaperId(paperId);
            pq.setDisplayOrder(i + 1);
            paperQuestionMapper.insert(pq);
        }
    }
}
```

```java
for (Map<String, Object> qMap : questions) {
    Long questionId = (Long) qMap.get("questionId");
    String type = (String) qMap.get("type");
    Integer score = (Integer) qMap.get("score");
    String standardAnswer = (String) qMap.get("answer");
    String userAnswer = answers.get(questionId);

    boolean isCorrect = false;
    int earnedScore = 0;

    if (userAnswer != null) {
        if ("short".equals(type)) {
            if (needsManual) {
                earnedScore = 0;
                isCorrect = false;
            } else {
                double similarity = scoringService.evaluateShortAnswer(userAnswer, standardAnswer);
                if (similarity >= 0.6) {
                    isCorrect = true;
                    earnedScore = score;
                }
            }
        } else if ("multi".equals(type)) {
            if (checkMultiChoice(standardAnswer, userAnswer)) {
                isCorrect = true;
                earnedScore = score;
            }
        } else {
            if (standardAnswer.equals(userAnswer)) {
                isCorrect = true;
                earnedScore = score;
            }
        }
    }

    totalScore += earnedScore;
}
```

```java
for (AnswerRecord answer : answers) {
    Integer currentScore = answer.getScore() == null ? 0 : answer.getScore();
    Integer maxScore = shortQuestionMaxScores.get(answer.getQuestionId());
    if (maxScore != null) {
        if (shortQuestionScores == null || !shortQuestionScores.containsKey(answer.getQuestionId())) {
            return Result.error("400", "请完成所有简答题评分");
        }
        Integer manualScore = shortQuestionScores.get(answer.getQuestionId());
        if (manualScore == null || manualScore < 0 || manualScore > maxScore) {
            return Result.error("400", "简答题分数不合法");
        }
        answer.setScore(manualScore);
        answer.setIsCorrect(Objects.equals(manualScore, maxScore) ? 1 : 0);
        answerRecordService.updateById(answer);
        currentScore = manualScore;
    }
    totalScore += currentScore;
}
```

### 5. 数据统计与可视化模块核心代码

统计模块建立在练习记录、考试记录和答题明细之上。首页仪表盘通过 `DashboardServiceImpl` 计算本周练习正确率、本周学习时长和连续学习天数。这个计算过程不长，但它把练习记录、考试记录和答题记录真正串了起来。学生打开首页后看到的数字，不是静态写死的展示，而是由最近一段时间的学习行为实时汇总得到。

教师端统计页则更强调图表分析。`Stats.vue` 页面会根据考试成绩数据绘制成绩分布直方图、提交趋势折线图和班级对比雷达图。对于教师来说，这部分价值很直观：是否存在明显低分段、学生成绩是否呈现时间趋势、某位学生在哪类题型上明显偏弱，页面都会给出较清楚的答案。

核心代码如下：

```java
List<Practice> weeklyPractices = practiceMapper.selectList(new QueryWrapper<Practice>()
        .eq("user_id", userId)
        .ge("created_at", weekStart)
        .le("created_at", weekEnd)
        .isNotNull("finished_at"));

double accuracy = 0.0;
if (!weeklyPractices.isEmpty()) {
    List<Long> practiceIds = weeklyPractices.stream().map(Practice::getId).collect(Collectors.toList());
    if (!practiceIds.isEmpty()) {
        List<AnswerRecord> answers = answerRecordMapper.selectList(new QueryWrapper<AnswerRecord>()
                .in("record_id", practiceIds)
                .eq("record_type", "PRACTICE"));
        if (!answers.isEmpty()) {
            long correctCount = answers.stream()
                    .filter(a -> a.getIsCorrect() != null && a.getIsCorrect() == 1)
                    .count();
            accuracy = (double) correctCount / answers.size() * 100;
        }
    }
}
```

```javascript
const renderRadarChart = () => {
  if (!radarChart.value) return

  const types = orderedTypes.value
  const indicators = types.map(t => ({
    name: typeNameMap[t] || t,
    max: Math.max(typeMaxScores.value?.[t] || 0, 1)
  }))

  const classAvg = calcClassAverageTypeScores()
  const selected = students.value.find(s => s.userId === selectedUserId.value) || {}
  const selectedScores = selected.typeScores || {}

  const classValues = types.map(t => classAvg[t] || 0)
  const studentValues = types.map(t => selectedScores[t] || 0)

  radarChart.value.setOption({
    tooltip: {},
    legend: { data: ['班级平均', selected.name || '个人'] },
    radar: { indicator: indicators },
    series: [{ type: 'radar', data: [
      { value: classValues, name: '班级平均' },
      { value: studentValues, name: selected.name || '个人' }
    ] }]
  })
}
```

### 6. 系统关键算法设计

当前系统中的“智能”部分主要体现在两类算法上。第一类是简答题自动评分算法。系统先对学生答案和标准答案进行中文分词，去除停用词和标点，再构建词频向量并计算余弦相似度。这个方法不追求复杂模型，但在教学场景里足够直观，也便于解释评分结果。其核心公式可写为：

`Similarity = Dot(V_user, V_standard) / (||V_user|| * ||V_standard||)`

核心实现如下：

```java
public double evaluateShortAnswer(String userAnswer, String standardAnswer) {
    if (userAnswer == null || standardAnswer == null) {
        return 0.0;
    }

    List<String> userTokens = preprocess(userAnswer);
    List<String> standardTokens = preprocess(standardAnswer);
    return calculateCosineSimilarity(userTokens, standardTokens);
}

private List<String> preprocess(String text) {
    List<Term> termList = HanLP.segment(text);
    return termList.stream()
            .filter(term -> !CoreStopWordDictionary.contains(term.word))
            .map(term -> term.word.trim().toLowerCase())
            .filter(word -> !word.isEmpty() && !isPunctuation(word))
            .collect(Collectors.toList());
}
```

第二类是错题推荐算法。系统并未引入复杂推荐模型，而是从最近错题中提取知识点，再从同知识点题目中推荐尚未反复做错的其他题目。这个策略很克制，但比较适合当前项目的数据规模和教学目标。它的意义不在于“多智能”，而在于让错题数据真正参与后续练习。

可将该算法概括为：

`RecommendSet = Questions(knowledgePoint ∈ RecentWrongKpSet) - RecentWrongQuestions`

核心实现如下：

```java
QueryWrapper<WrongBook> wbWrapper = new QueryWrapper<>();
wbWrapper.eq("user_id", userId).orderByDesc("last_wrong_time").last("LIMIT 20");
List<WrongBook> recentWrongs = list(wbWrapper);

List<Long> qIds = recentWrongs.stream().map(WrongBook::getQuestionId).collect(Collectors.toList());
List<Question> wrongQuestions = questionMapper.selectBatchIds(qIds);

List<Long> kpIds = wrongQuestions.stream()
        .map(Question::getKnowledgePointId)
        .filter(id -> id != null)
        .distinct()
        .collect(Collectors.toList());

QueryWrapper<Question> recommendWrapper = new QueryWrapper<>();
recommendWrapper.in("knowledge_point_id", kpIds)
        .notIn("id", qIds)
        .last("ORDER BY RAND() LIMIT " + count);
```

从当前项目阶段看，这两类算法都属于“轻量而够用”的实现。一套系统是否真正有帮助，往往不在于算法名词有多新，而在于它能否在真实流程里稳定发挥作用。

# 六、 系统测试

系统测试部分主要围绕功能正确性和运行稳定性展开。功能测试强调流程是否闭环，压力测试强调教学场景下的可用边界。由于当前系统以日常练习和班级考试为主要使用背景，测试重点不放在极端高并发，而放在常见业务是否稳定、响应是否可接受。

## （一） 功能测试

### 1. 后端测试用例表

表6.1给出了后端核心接口测试用例设计。

| 编号 | 测试对象 | 测试操作 | 预期结果 |
| --- | --- | --- | --- |
| 1 | 登录接口 `/api/auth/login` | 输入正确账号与密码提交 | 返回用户信息，写入会话，状态码为成功 |
| 2 | 练习提交接口 `/api/practices/{id}/submit` | 提交单选题、多选题、简答题答案 | 正确返回对错结果、解析信息并写入答题记录 |
| 3 | 考试交卷接口 `/api/exams/{id}/submit` | 提交整份考试答案 | 生成考试记录与答题明细，客观题自动计分 |
| 4 | 人工批改接口 `/api/exams/{id}/grading/records/{recordId}` | 对简答题录入合法分数 | 更新答卷总分，答卷状态变为已批改 |
| 5 | 成绩统计接口 `/api/exams/{id}/score-data` | 查询指定考试统计数据 | 返回成绩分布、学生列表和题型得分信息 |

后端测试重点关注两类问题。第一类是接口本身是否可用，参数是否合法，数据是否能够正常落库；第二类是业务状态是否一致，例如考试是否重复提交、简答题是否存在漏批、统计接口是否只统计已完成成绩等。

### 2. 学生端测试用例表

表6.2给出了学生端核心页面测试设计。

| 编号 | 测试页面 | 测试操作 | 预期结果 |
| --- | --- | --- | --- |
| 1 | 登录页 | 输入账号密码后登录 | 成功进入首页，刷新后仍可通过会话恢复状态 |
| 2 | 练习配置页 | 选择随机练习、专项练习、错题练习 | 正确进入对应练习流程并加载题目 |
| 3 | 练习详情页 | 作答并提交当前题目 | 页面即时显示正确答案与解析，错题自动归档 |
| 4 | 考试详情页 | 在有效时间内提交试卷 | 系统正确保存考试记录并跳转结果页 |
| 5 | 学习首页 | 打开首页查看仪表盘 | 正确显示连续学习天数、本周正确率和学习时长 |

学生端测试更关注页面连续性。操作能不能一气呵成，错误提示是否明确，数据是否与后端返回保持一致，这些细节会直接影响实际使用体验。

### 3. 教师端测试用例表

表6.3给出了教师端核心流程测试设计。

| 编号 | 测试页面 | 测试操作 | 预期结果 |
| --- | --- | --- | --- |
| 1 | 题库管理页 | 新增、编辑、删除题目 | 题目列表及时刷新，数据更新正确 |
| 2 | 试卷编辑页 | 选题并保存试卷 | 试卷主体与题目关联信息一并保存 |
| 3 | 考试管理页 | 创建考试并指定班级 | 考试按时间和班级范围正确发布 |
| 4 | 人工批改页 | 对简答题逐题打分 | 非法分数被拦截，全部评分后总分正确更新 |
| 5 | 成绩统计页 | 切换学生查看雷达图对比 | 图表切换正常，个人得分与班级平均对比正确 |

教师端测试强调业务闭环是否完整。题目能否顺利变成试卷，试卷能否顺利进入考试，考试结果能否顺利进入统计分析，这才是系统真正的主流程。

## （二） 压力测试

本系统的压力测试采用JMeter作为测试工具，重点观察登录、练习结果查询和成绩统计等接口在中等并发场景下的表现[7]。考虑到当前项目主要服务于班级教学场景，压力测试更关注“能否稳定支撑日常使用”，而不是追求超大规模并发指标。

表6.4给出了本次压力测试的场景设置与判定阈值。

| 测试场景 | 并发用户数 | 主要观察指标 | 判定阈值 |
| --- | --- | --- | --- |
| 登录认证接口 | 100 | 平均响应时间、错误率 | 平均响应时间不高于300ms，错误率为0 |
| 练习结果查询接口 | 300 | 平均响应时间、吞吐稳定性 | 平均响应时间不高于500ms，错误率低于1% |
| 成绩统计接口 | 500 | 图表数据返回时间、服务可用性 | 平均响应时间不高于800ms，无服务异常退出 |

从教学系统的实际使用方式来看，这样的压力测试口径已经能够反映系统在日常课堂和课后练习中的稳定性水平。当前版本更偏向“把流程走通、把数据接稳”，后续如果面对更大规模用户，再进一步引入缓存和更细粒度的SQL优化会更合适。

# 参考文献

[1] 牟建明. 自适应学习的高中数学智能题库系统[D]. 电子科技大学, 2019.

[2] 白莉莉. 随机组题算法的研究与通用智能题库系统的设计[D]. 东北大学, 2007.

[3] 朱二华. 基于Vue.js的Web前端应用研究[J]. 科技与创新, 2017(20):119-121.

[4] 崔靖茹, 文华, 刘宏磊, 等. 基于Vue和Spring Boot框架的高校信息化项目管理系统的设计与实现[J]. 现代信息科技, 2025, 9(22):77-81.

[5] 霍福华. “Vue+Spring Boot+MyBatis”技术应用探讨[J]. 企业科技与发展, 2025(10):76-81.

[6] 刘雪梅. MySQL数据库复杂多表联合查询的优化策略及性能分析[J]. 软件, 2025, 46(10):138-140.

[7] 黄鹏, 高雅濛, 程小贤. 基于JMeter的接口拨测系统设计[J]. 机电信息, 2024(07):26-29.

[8] 全先铮. 无纸化随机抽题考试系统的设计与实现[D]. 青岛理工大学, 2018.
