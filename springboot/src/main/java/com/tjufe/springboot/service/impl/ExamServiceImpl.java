package com.tjufe.springboot.service.impl;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.UpdateWrapper;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.entity.*;
import com.tjufe.springboot.mapper.ExamMapper;
import com.tjufe.springboot.service.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.io.Serializable;
import java.time.LocalDateTime;
import java.util.*;
import java.util.stream.Collectors;

@Service
public class ExamServiceImpl extends ServiceImpl<ExamMapper, Exam> implements ExamService {

    @Autowired
    private PaperService paperService;

    @Autowired
    private ExamRecordService examRecordService;

    @Autowired
    private AnswerRecordService answerRecordService;

    @Autowired
    private QuestionService questionService;

    @Autowired
    private ScoringService scoringService;

    @Autowired
    private UserService userService;

    @Override
    public Map<String, Object> getExamDetail(Long id) {
        Exam exam = getById(id);
        if (exam == null)
            return null;

        Map<String, Object> paperDetail = paperService.getPaperDetail(exam.getPaperId());
        if (paperDetail == null)
            return null;

        List<Map<String, Object>> questions = (List<Map<String, Object>>) paperDetail.get("questions");

        Map<String, Object> result = new HashMap<>();
        result.put("exam", exam);
        result.put("paper", paperDetail.get("paper"));
        result.put("questions", questions);

        return result;
    }

    @Override
    public Map<String, Object> getStudentExamStatus(Long userId) {
        QueryWrapper<ExamRecord> queryWrapper = new QueryWrapper<>();
        queryWrapper.eq("user_id", userId);
        List<ExamRecord> records = examRecordService.list(queryWrapper);

        Map<String, Object> statusMap = new HashMap<>();
        for (ExamRecord r : records) {
            statusMap.put(r.getExamId().toString(), r.getStatus());
        }
        return statusMap;
    }

    @Override
    public Map<String, Object> getExamResult(Long examId, Long userId) {
        QueryWrapper<ExamRecord> queryWrapper = new QueryWrapper<>();
        queryWrapper.eq("exam_id", examId).eq("user_id", userId);
        ExamRecord record = examRecordService.getOne(queryWrapper);

        if (record == null)
            return null;

        Map<String, Object> result = new HashMap<>();
        result.put("record", record);

        // Only return details if graded (status=2)
        if (record.getStatus() == 2) {
            // Calculate Rank
            QueryWrapper<ExamRecord> rankWrapper = new QueryWrapper<>();
            rankWrapper.eq("exam_id", examId).eq("status", 2).gt("total_score", record.getTotalScore());
            long rank = examRecordService.count(rankWrapper) + 1;
            result.put("rank", rank);

            // Get Answer details
            QueryWrapper<AnswerRecord> ansWrapper = new QueryWrapper<>();
            ansWrapper.eq("record_id", record.getId()).eq("record_type", "EXAM");
            List<AnswerRecord> answers = answerRecordService.list(ansWrapper);
            result.put("answers", answers);

            // Get Question details
            Exam exam = getById(examId);
            Map<String, Object> paperDetail = paperService.getPaperDetail(exam.getPaperId());
            result.put("questions", paperDetail.get("questions"));
            result.put("paper", paperDetail.get("paper"));

            // Type scores
            Map<String, Integer> typeScores = new HashMap<>();
            List<Map<String, Object>> questions = (List<Map<String, Object>>) paperDetail.get("questions");
            Map<Long, String> qTypeMap = new HashMap<>();
            for (Map<String, Object> q : questions) {
                qTypeMap.put((Long) q.get("questionId"), (String) q.get("type"));
            }

            for (AnswerRecord ar : answers) {
                String type = qTypeMap.get(ar.getQuestionId());
                if (type != null) {
                    typeScores.merge(type, ar.getScore(), Integer::sum);
                }
            }
            result.put("typeScores", typeScores);
        }

        return result;
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Result submitExam(Long id, Long userId, Map<Long, String> answers) {
        Exam exam = getById(id);
        if (exam == null)
            return Result.error("404", "考试不存在");

        // Check if already submitted
        QueryWrapper<ExamRecord> queryWrapper = new QueryWrapper<>();
        queryWrapper.eq("exam_id", id).eq("user_id", userId);
        if (examRecordService.count(queryWrapper) > 0) {
            return Result.error("400", "您已提交过该考试");
        }

        Map<String, Object> paperDetail = paperService.getPaperDetail(exam.getPaperId());
        List<Map<String, Object>> questions = (List<Map<String, Object>>) paperDetail.get("questions");

        int totalScore = 0;
        boolean needsManual = exam.getNeedsManualGrading() != null && exam.getNeedsManualGrading() == 1;
        List<AnswerRecord> answerRecords = new ArrayList<>();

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
                    // Short answer handling
                    if (needsManual) {
                        // If manual grading needed, store answer but score is pending (0 for now)
                        // Or we can auto-grade as a suggestion
                        double similarity = scoringService.evaluateShortAnswer(userAnswer, standardAnswer);
                        if (similarity >= 0.6) {
                            // Suggest full score but mark as needing review?
                            // For simplicity, let's just give 0 and let teacher grade.
                            // Or better: auto-grade but don't count towards final score until confirmed?
                            // Let's stick to user request: "Wait for teacher to grade".
                            // So score = 0, isCorrect = false (or null logic, but DB is 0/1)
                            earnedScore = 0;
                            isCorrect = false;
                        }
                    } else {
                        // Auto grading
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

            AnswerRecord record = new AnswerRecord();
            record.setRecordType("EXAM");
            record.setQuestionId(questionId);
            record.setUserAnswer(userAnswer);
            record.setIsCorrect(isCorrect ? 1 : 0);
            record.setScore(earnedScore);
            answerRecords.add(record);
        }

        // Save ExamRecord
        ExamRecord examRecord = new ExamRecord();
        examRecord.setExamId(id);
        examRecord.setUserId(userId);
        examRecord.setTotalScore(totalScore);
        examRecord.setSubmitTime(LocalDateTime.now());
        // Status: 1 = Submitted/Pending, 2 = Graded/Completed
        examRecord.setStatus(needsManual ? 1 : 2);
        examRecord.setCreatedAt(LocalDateTime.now());
        examRecordService.save(examRecord);

        // Save AnswerRecords
        for (AnswerRecord ar : answerRecords) {
            ar.setRecordId(examRecord.getId());
            answerRecordService.save(ar);
        }

        autoEndExamIfReady(id);
        return Result.success(examRecord);
    }

    private boolean checkMultiChoice(String standard, String user) {
        try {
            ObjectMapper mapper = new ObjectMapper();
            List<String> stdList = mapper.readValue(standard, new TypeReference<List<String>>() {
            });
            List<String> userList = mapper.readValue(user, new TypeReference<List<String>>() {
            });
            Set<String> stdSet = new HashSet<>(stdList);
            Set<String> userSet = new HashSet<>(userList);
            return stdSet.equals(userSet);
        } catch (Exception e) {
            return standard.equals(user);
        }
    }

    @Override
    public Map<String, Object> getExamStats(Long id) {
        QueryWrapper<ExamRecord> queryWrapper = new QueryWrapper<>();
        queryWrapper.eq("exam_id", id).eq("status", 2); // Only count graded exams
        List<ExamRecord> records = examRecordService.list(queryWrapper);

        if (records.isEmpty()) {
            return Map.of("count", 0, "avg", 0, "max", 0, "min", 0);
        }

        IntSummaryStatistics stats = records.stream()
                .mapToInt(ExamRecord::getTotalScore)
                .summaryStatistics();

        Map<String, Object> result = new HashMap<>();
        result.put("count", stats.getCount());
        result.put("avg", stats.getAverage());
        result.put("max", stats.getMax());
        result.put("min", stats.getMin());

        // Score distribution
        Map<String, Integer> distribution = new HashMap<>();
        distribution.put("90-100", 0);
        distribution.put("80-89", 0);
        distribution.put("70-79", 0);
        distribution.put("60-69", 0);
        distribution.put("0-59", 0);

        for (ExamRecord r : records) {
            int s = r.getTotalScore();
            if (s >= 90)
                distribution.merge("90-100", 1, Integer::sum);
            else if (s >= 80)
                distribution.merge("80-89", 1, Integer::sum);
            else if (s >= 70)
                distribution.merge("70-79", 1, Integer::sum);
            else if (s >= 60)
                distribution.merge("60-69", 1, Integer::sum);
            else
                distribution.merge("0-59", 1, Integer::sum);
        }
        result.put("distribution", distribution);

        return result;
    }

    @Override
    public Map<String, Object> getExamScoreData(Long id) {
        Exam exam = getById(id);
        if (exam == null) {
            return null;
        }

        Map<String, Object> paperDetail = paperService.getPaperDetail(exam.getPaperId());
        List<Map<String, Object>> questions = (List<Map<String, Object>>) paperDetail.get("questions");

        Map<Long, String> qTypeMap = new HashMap<>();
        Map<String, Integer> typeMaxScores = new HashMap<>();
        for (Map<String, Object> q : questions) {
            Long questionId = (Long) q.get("questionId");
            String type = (String) q.get("type");
            Integer score = (Integer) q.get("score");
            if (questionId != null && type != null) {
                qTypeMap.put(questionId, type);
            }
            if (type != null && score != null) {
                typeMaxScores.merge(type, score, Integer::sum);
            }
        }

        QueryWrapper<ExamRecord> recordWrapper = new QueryWrapper<>();
        recordWrapper.eq("exam_id", id).eq("status", 2);
        List<ExamRecord> records = examRecordService.list(recordWrapper);
        records.sort(Comparator.comparing(r -> r.getSubmitTime() == null ? LocalDateTime.MIN : r.getSubmitTime()));

        List<Long> recordIds = records.stream().map(ExamRecord::getId).filter(Objects::nonNull)
                .collect(Collectors.toList());
        Map<Long, List<AnswerRecord>> answersByRecordId = new HashMap<>();
        if (!recordIds.isEmpty()) {
            QueryWrapper<AnswerRecord> ansWrapper = new QueryWrapper<>();
            ansWrapper.in("record_id", recordIds).eq("record_type", "EXAM");
            List<AnswerRecord> allAnswers = answerRecordService.list(ansWrapper);
            answersByRecordId = allAnswers.stream().collect(Collectors.groupingBy(AnswerRecord::getRecordId));
        }

        Set<Long> userIds = records.stream().map(ExamRecord::getUserId).filter(Objects::nonNull)
                .collect(Collectors.toSet());
        Map<Long, User> userMap = new HashMap<>();
        if (!userIds.isEmpty()) {
            List<User> users = userService.listByIds(userIds);
            for (User u : users) {
                userMap.put(u.getId(), u);
            }
        }

        List<Map<String, Object>> students = new ArrayList<>();
        Map<String, Integer> distribution = initDefaultDistribution();

        for (ExamRecord r : records) {
            Map<String, Integer> typeScores = initDefaultTypeScores(typeMaxScores.keySet());
            List<AnswerRecord> ars = answersByRecordId.getOrDefault(r.getId(), Collections.emptyList());
            for (AnswerRecord ar : ars) {
                String type = qTypeMap.get(ar.getQuestionId());
                if (type != null) {
                    typeScores.merge(type, ar.getScore() == null ? 0 : ar.getScore(), Integer::sum);
                }
            }

            User u = userMap.get(r.getUserId());
            String displayName = u == null ? String.valueOf(r.getUserId())
                    : (u.getName() != null && !u.getName().isBlank() ? u.getName()
                            : (u.getNickname() != null && !u.getNickname().isBlank() ? u.getNickname()
                                    : u.getUsername()));

            Map<String, Object> item = new HashMap<>();
            item.put("userId", r.getUserId());
            item.put("name", displayName);
            item.put("totalScore", r.getTotalScore());
            item.put("submitTime", r.getSubmitTime());
            item.put("typeScores", typeScores);
            students.add(item);

            updateDistribution(distribution, r.getTotalScore() == null ? 0 : r.getTotalScore());
        }

        Map<String, Object> result = new HashMap<>();
        result.put("exam", exam);
        result.put("students", students);
        result.put("distribution", distribution);
        result.put("typeMaxScores", typeMaxScores);
        return result;
    }

    private Map<String, Integer> initDefaultDistribution() {
        Map<String, Integer> distribution = new HashMap<>();
        distribution.put("90-100", 0);
        distribution.put("80-89", 0);
        distribution.put("70-79", 0);
        distribution.put("60-69", 0);
        distribution.put("0-59", 0);
        return distribution;
    }

    private void updateDistribution(Map<String, Integer> distribution, int score) {
        if (score >= 90) {
            distribution.merge("90-100", 1, Integer::sum);
        } else if (score >= 80) {
            distribution.merge("80-89", 1, Integer::sum);
        } else if (score >= 70) {
            distribution.merge("70-79", 1, Integer::sum);
        } else if (score >= 60) {
            distribution.merge("60-69", 1, Integer::sum);
        } else {
            distribution.merge("0-59", 1, Integer::sum);
        }
    }

    private Map<String, Integer> initDefaultTypeScores(Set<String> types) {
        Map<String, Integer> typeScores = new HashMap<>();
        for (String t : types) {
            typeScores.put(t, 0);
        }
        return typeScores;
    }

    @Override
    public Result cancelExam(Long id, Long userId, String userRole) {
        Exam exam = getById(id);
        if (exam == null) {
            return Result.error("404", "考试不存在");
        }

        if (exam.getStatus() != 1) {
            return Result.error("400", "只有进行中的考试可以取消");
        }

        // Check permissions
        if (!"admin".equals(userRole) && !exam.getCreatorId().equals(userId)) {
            return Result.error("403", "无权取消该考试");
        }

        exam.setStatus(3); // Cancelled
        updateById(exam);

        // Note: Students will be notified via polling or websocket (frontend
        // implementation)
        return Result.success();
    }

    @Override
    public Result getManualGradingRecords(Long examId, Long teacherId) {
        Exam exam = getById(examId);
        if (exam == null) {
            return Result.error("404", "考试不存在");
        }
        if (!Objects.equals(exam.getCreatorId(), teacherId)) {
            return Result.error("403", "无权批改该考试");
        }
        if (exam.getNeedsManualGrading() == null || exam.getNeedsManualGrading() != 1) {
            return Result.error("400", "该考试未开启人工批改");
        }

        QueryWrapper<ExamRecord> wrapper = new QueryWrapper<>();
        wrapper.eq("exam_id", examId).eq("status", 1).orderByAsc("submit_time");
        List<ExamRecord> records = examRecordService.list(wrapper);
        if (records.isEmpty()) {
            return Result.success(Collections.emptyList());
        }

        Set<Long> userIds = records.stream().map(ExamRecord::getUserId).filter(Objects::nonNull).collect(Collectors.toSet());
        Map<Long, User> userMap = new HashMap<>();
        if (!userIds.isEmpty()) {
            List<User> users = userService.listByIds(userIds);
            for (User user : users) {
                userMap.put(user.getId(), user);
            }
        }

        List<Map<String, Object>> result = new ArrayList<>();
        for (ExamRecord record : records) {
            User user = userMap.get(record.getUserId());
            Map<String, Object> item = new HashMap<>();
            item.put("recordId", record.getId());
            item.put("userId", record.getUserId());
            item.put("studentName", buildDisplayName(user, record.getUserId()));
            item.put("submitTime", record.getSubmitTime());
            item.put("status", record.getStatus());
            result.add(item);
        }
        return Result.success(result);
    }

    @Override
    public Result getManualGradingDetail(Long examId, Long recordId, Long teacherId) {
        Exam exam = getById(examId);
        if (exam == null) {
            return Result.error("404", "考试不存在");
        }
        if (!Objects.equals(exam.getCreatorId(), teacherId)) {
            return Result.error("403", "无权批改该考试");
        }
        if (exam.getNeedsManualGrading() == null || exam.getNeedsManualGrading() != 1) {
            return Result.error("400", "该考试未开启人工批改");
        }

        ExamRecord record = examRecordService.getById(recordId);
        if (record == null || !Objects.equals(record.getExamId(), examId)) {
            return Result.error("404", "答卷不存在");
        }
        if (record.getStatus() == null || record.getStatus() != 1) {
            return Result.error("400", "该答卷已批改完成");
        }

        Map<String, Object> paperDetail = paperService.getPaperDetail(exam.getPaperId());
        if (paperDetail == null) {
            return Result.error("404", "试卷不存在");
        }
        List<Map<String, Object>> questions = (List<Map<String, Object>>) paperDetail.get("questions");

        QueryWrapper<AnswerRecord> ansWrapper = new QueryWrapper<>();
        ansWrapper.eq("record_id", recordId).eq("record_type", "EXAM");
        List<AnswerRecord> answers = answerRecordService.list(ansWrapper);
        Map<Long, AnswerRecord> answerMap = answers.stream().collect(Collectors.toMap(AnswerRecord::getQuestionId, a -> a, (a, b) -> a));

        List<Map<String, Object>> shortQuestions = new ArrayList<>();
        int objectiveScore = 0;
        int shortTotalScore = 0;
        for (Map<String, Object> question : questions) {
            Long questionId = (Long) question.get("questionId");
            String type = (String) question.get("type");
            Integer score = (Integer) question.get("score");
            AnswerRecord answer = answerMap.get(questionId);
            if ("short".equals(type)) {
                Map<String, Object> shortItem = new HashMap<>();
                shortItem.put("questionId", questionId);
                shortItem.put("content", question.get("content"));
                shortItem.put("analysis", question.get("analysis"));
                shortItem.put("answer", question.get("answer"));
                shortItem.put("score", score == null ? 0 : score);
                shortItem.put("userAnswer", answer == null ? "" : answer.getUserAnswer());
                shortItem.put("currentScore", answer == null ? 0 : (answer.getScore() == null ? 0 : answer.getScore()));
                shortQuestions.add(shortItem);
                shortTotalScore += (score == null ? 0 : score);
            } else {
                if (answer != null && answer.getScore() != null) {
                    objectiveScore += answer.getScore();
                }
            }
        }

        User student = userService.getById(record.getUserId());
        Map<String, Object> detail = new HashMap<>();
        detail.put("exam", exam);
        detail.put("record", record);
        detail.put("studentName", buildDisplayName(student, record.getUserId()));
        detail.put("objectiveScore", objectiveScore);
        detail.put("shortTotalScore", shortTotalScore);
        detail.put("shortQuestions", shortQuestions);
        return Result.success(detail);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Result saveManualGrading(Long examId, Long recordId, Long teacherId, Map<Long, Integer> shortQuestionScores) {
        Exam exam = getById(examId);
        if (exam == null) {
            return Result.error("404", "考试不存在");
        }
        if (!Objects.equals(exam.getCreatorId(), teacherId)) {
            return Result.error("403", "无权批改该考试");
        }
        if (exam.getNeedsManualGrading() == null || exam.getNeedsManualGrading() != 1) {
            return Result.error("400", "该考试未开启人工批改");
        }

        ExamRecord record = examRecordService.getById(recordId);
        if (record == null || !Objects.equals(record.getExamId(), examId)) {
            return Result.error("404", "答卷不存在");
        }
        if (record.getStatus() == null || record.getStatus() != 1) {
            return Result.error("400", "该答卷已批改完成");
        }

        Map<String, Object> paperDetail = paperService.getPaperDetail(exam.getPaperId());
        List<Map<String, Object>> questions = (List<Map<String, Object>>) paperDetail.get("questions");
        Map<Long, Integer> shortQuestionMaxScores = new HashMap<>();
        for (Map<String, Object> question : questions) {
            if ("short".equals(question.get("type"))) {
                shortQuestionMaxScores.put((Long) question.get("questionId"), (Integer) question.get("score"));
            }
        }

        QueryWrapper<AnswerRecord> ansWrapper = new QueryWrapper<>();
        ansWrapper.eq("record_id", recordId).eq("record_type", "EXAM");
        List<AnswerRecord> answers = answerRecordService.list(ansWrapper);

        int totalScore = 0;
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

        record.setTotalScore(totalScore);
        record.setStatus(2);
        examRecordService.updateById(record);
        autoEndExamIfReady(examId);
        return Result.success(record);
    }

    private String buildDisplayName(User user, Long userId) {
        if (user == null) {
            return String.valueOf(userId);
        }
        if (user.getName() != null && !user.getName().isBlank()) {
            return user.getName();
        }
        if (user.getNickname() != null && !user.getNickname().isBlank()) {
            return user.getNickname();
        }
        return user.getUsername();
    }

    @Override
    public boolean autoEndExamIfReady(Long examId) {
        Exam exam = getById(examId);
        if (exam == null) {
            return false;
        }
        return autoEndExamIfReady(exam);
    }

    @Override
    public void refreshExamStatusForActiveExams() {
        LocalDateTime now = LocalDateTime.now();

        QueryWrapper<Exam> queryWrapper = new QueryWrapper<>();
        queryWrapper.eq("status", 1);
        List<Exam> activeExams = list(queryWrapper);
        if (activeExams.isEmpty()) {
            return;
        }

        for (Exam exam : activeExams) {
            if (exam.getEndTime() != null && !now.isBefore(exam.getEndTime())) {
                UpdateWrapper<Exam> endByTimeWrapper = new UpdateWrapper<>();
                endByTimeWrapper.eq("id", exam.getId()).eq("status", 1);
                endByTimeWrapper.set("status", 2);
                update(endByTimeWrapper);
                continue;
            }
            autoEndExamIfReady(exam);
        }
    }

    private boolean autoEndExamIfReady(Exam exam) {
        if (exam.getStatus() == null || exam.getStatus() != 1) {
            return false;
        }

        List<String> targetClasses = parseTargetClasses(exam.getTargetClass());
        if (targetClasses.isEmpty()) {
            return false;
        }

        QueryWrapper<User> studentWrapper = new QueryWrapper<>();
        studentWrapper.eq("role", "student").in("class_name", targetClasses);
        long studentCount = userService.count(studentWrapper);
        if (studentCount <= 0) {
            return false;
        }

        QueryWrapper<ExamRecord> submittedWrapper = new QueryWrapper<>();
        submittedWrapper.eq("exam_id", exam.getId());
        long submittedCount = examRecordService.count(submittedWrapper);

        if (submittedCount != studentCount) {
            return false;
        }

        QueryWrapper<ExamRecord> gradedWrapper = new QueryWrapper<>();
        gradedWrapper.eq("exam_id", exam.getId()).eq("status", 2);
        long gradedCount = examRecordService.count(gradedWrapper);

        if (gradedCount != studentCount) {
            return false;
        }

        LocalDateTime now = LocalDateTime.now();
        UpdateWrapper<Exam> updateWrapper = new UpdateWrapper<>();
        updateWrapper.eq("id", exam.getId()).eq("status", 1);
        updateWrapper.set("status", 2);
        if (exam.getEndTime() != null && now.isBefore(exam.getEndTime())) {
            updateWrapper.set("end_time", now);
        }
        return update(updateWrapper);
    }

    private List<String> parseTargetClasses(String targetClass) {
        if (targetClass == null || targetClass.trim().isEmpty()) {
            return Collections.emptyList();
        }
        return Arrays.stream(targetClass.split(","))
                .map(String::trim)
                .filter(s -> !s.isEmpty())
                .distinct()
                .collect(Collectors.toList());
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public boolean removeById(Serializable id) {
        // 1. Find all exam records
        QueryWrapper<ExamRecord> recordWrapper = new QueryWrapper<>();
        recordWrapper.eq("exam_id", id);
        List<ExamRecord> records = examRecordService.list(recordWrapper);

        if (!records.isEmpty()) {
            List<Long> recordIds = records.stream().map(ExamRecord::getId).collect(Collectors.toList());

            // 2. Delete all answer records associated with these exam records
            QueryWrapper<AnswerRecord> answerWrapper = new QueryWrapper<>();
            answerWrapper.in("record_id", recordIds).eq("record_type", "EXAM");
            answerRecordService.remove(answerWrapper);

            // 3. Delete exam records
            examRecordService.remove(recordWrapper);
        }

        // 4. Delete the exam itself
        return super.removeById(id);
    }
}
