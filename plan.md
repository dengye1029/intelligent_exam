# 错题练习功能模块开发计划

## 1. 数据库变更
- 修改 `wrong_book` 表，新增以下字段：
  - `status` TINYINT DEFAULT 0 COMMENT '状态：0未掌握 1已掌握'
  - `correct_count` INT DEFAULT 0 COMMENT '答对次数'
  - `last_practice_time` DATETIME COMMENT '最后练习时间'

## 2. 后端开发 (SpringBoot)
### 2.1 实体类更新
- 更新 `WrongBook.java` 实体类，添加新字段。

### 2.2 Service 层逻辑
- **WrongBookService**:
  - `addWrongQuestion(Long userId, Long questionId)`: 
    - 如果记录不存在，创建新记录（wrong_count=1, status=0）。
    - 如果存在，wrong_count+1, status=0 (重置为未掌握), 更新 last_wrong_time。
  - `recordCorrectAnswer(Long userId, Long questionId)`:
    - 如果记录存在，correct_count+1, 更新 last_practice_time。
    - 可选：如果连续答对N次，自动标记为已掌握（本次暂只实现手动标记）。
  - `getWrongQuestions(Long userId, Boolean onlyUnmastered, Long knowledgePointId)`:
    - 支持按掌握状态、知识点筛选错题。
  - `getSimilarQuestions(Long questionId)`:
    - 基于题目所属知识点，随机推荐其他题目。

- **PracticeService**:
  - 更新 `createPractice` 方法：
    - 支持 `mode="wrong"`。
    - 接收筛选参数（是否只练未掌握、特定知识点）。
    - 调用 `WrongBookService` 获取题目列表。

### 2.3 Controller 层接口
- **PracticeController**:
  - `/start`: 支持 `wrong` 模式及筛选参数。
  - `/submit`: 调用 `WrongBookService` 更新错题数据（答错调用 add，答对调用 recordCorrect）。
  - `/report`: 在练习报告中增加“推荐练习”数据（基于本次练习的错题推荐相似题）。
- **WrongBookController** (新增):
  - `/api/wrong-book/list`: 分页获取错题列表。
  - `/api/wrong-book/{id}/master`: 标记/取消标记掌握。
  - `/api/wrong-book/{id}`: 删除错题。

## 3. 前端开发 (Vue3)
### 3.1 练习中心 (Practice.vue)
- 修改“错题练习”卡片点击事件。
- 新增“错题练习配置”对话框：
  - 选项：全部错题 / 仅未掌握。
  - 选项：按知识点筛选（下拉选择）。
  - 按钮：开始练习。

### 3.2 练习详情 (PracticeDetail.vue)
- 在答题结果区域（或解析区域）增加“标记为已掌握”按钮（仅在错题模式或查看错题时显示）。
- 练习结束报告页：
  - 展示“本次巩固错题数”、“掌握度提升”等指标。
  - 展示“推荐练习”列表，点击可直接开始新练习。

### 3.3 错题本管理 (WrongBook.vue - 新增)
- 路径 `/wrong-book`。
- 功能：
  - 错题列表展示（题目、错误次数、正确率、掌握状态）。
  - 筛选栏（知识点、状态）。
  - 操作列（查看解析、标记掌握、移除）。
  - “一键练习”按钮（练习当前筛选结果）。

## 4. 测试与验证
- 编写单元测试覆盖 `WrongBookService` 的核心逻辑。
- 集成测试：模拟完整流程（做错 -> 进错题本 -> 错题练习 -> 答对 -> 标记掌握 -> 移出未掌握列表）。
