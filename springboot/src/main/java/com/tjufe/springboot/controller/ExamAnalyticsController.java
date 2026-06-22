package com.tjufe.springboot.controller;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.entity.*;
import com.tjufe.springboot.service.*;
import jakarta.servlet.http.HttpSession;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDateTime;
import java.util.*;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api/exam")
public class ExamAnalyticsController {

    @Autowired
    private ExamRecordService examRecordService;

    @Autowired
    private ExamService examService;

    @Autowired
    private PaperService paperService;

    @Autowired
    private AnswerRecordService answerRecordService;

    @GetMapping("/recent")
    public Result recent(HttpSession session,
            @RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer pageSize) {
        Object userId = session.getAttribute("userId");
        Object roleObj = session.getAttribute("role");
        if (userId == null) {
            return Result.error("401", "未登录");
        }
        String role = (String) roleObj;
        if (!"student".equals(role)) {
            return Result.error("403", "仅学生可访问");
        }

        User user = userService.getById(((Number) userId).longValue());
        if (user == null || user.getClassId() == null) {
            return Result.success(Collections.emptyMap());
        }

        // 1. Get all relevant exams for the student's class
        QueryWrapper<Exam> examWrapper = new QueryWrapper<>();
        examWrapper.eq("target_class", user.getClassId()); // Assuming target_class stores class NAME, need to check.
                                                           // Wait, Exam entity targetClass is String (name).
                                                           // Need to find exams by class name.
        // Let's get class name first
        ClassInfo classInfo = classService.getById(user.getClassId());
        if (classInfo == null) {
            return Result.success(Collections.emptyMap());
        }
        examWrapper = new QueryWrapper<>();
        examWrapper.eq("target_class", classInfo.getName());
        List<Exam> allExams = examService.list(examWrapper);

        // 2. Get student's exam records to check completion status
        QueryWrapper<ExamRecord> recordWrapper = new QueryWrapper<>();
        recordWrapper.eq("user_id", user.getId());
        List<ExamRecord> myRecords = examRecordService.list(recordWrapper);
        Map<Long, ExamRecord> recordMap = myRecords.stream()
                .collect(Collectors.toMap(ExamRecord::getExamId, r -> r));

        // 3. Build list with status and sort
        List<Map<String, Object>> list = new ArrayList<>();
        LocalDateTime now = LocalDateTime.now();

        for (Exam e : allExams) {
            Map<String, Object> item = new HashMap<>();
            item.put("examId", e.getId());
            item.put("examName", e.getName());
            item.put("startTime", e.getStartTime());
            item.put("endTime", e.getEndTime());

            ExamRecord r = recordMap.get(e.getId());
            // Determine status
            // Priority:
            // 1. Finished (has record with status=2 or status=1) -> "已完成" (or "已提交")
            // 2. Ongoing (now between start and end) -> "进行中"
            // 3. Not Started (now < start) -> "未开始"
            // 4. Missed/Ended (now > end and no record) -> "已结束" (or "缺考")

            String status;
            int sortOrder; // 1: Ongoing, 2: Not Started, 3: Ended/Finished
            LocalDateTime sortTime;

            if (r != null) {
                // Has record
                item.put("score", r.getTotalScore());
                status = "已完成"; // Or "已提交" if not graded yet
                sortOrder = 3;
                sortTime = r.getSubmitTime();
            } else {
                item.put("score", null);
                if (now.isBefore(e.getStartTime())) {
                    status = "未开始";
                    sortOrder = 2;
                    sortTime = e.getStartTime(); // Sort by start time desc? or asc? Requirement: "Not Started desc"
                } else if (now.isAfter(e.getEndTime())) {
                    status = "已结束";
                    sortOrder = 3;
                    sortTime = e.getEndTime();
                } else {
                    status = "进行中";
                    sortOrder = 1;
                    sortTime = e.getStartTime();
                }
            }
            item.put("status", status);
            item.put("_sortOrder", sortOrder);
            item.put("_sortTime", sortTime);

            list.add(item);
        }

        // 4. Sort
        // Priority 1: Ongoing (sortOrder=1), desc by startTime (newer first)
        // Priority 2: Not Started (sortOrder=2), desc by startTime (newer first) ->
        // Requirement says "desc by creation time", but we use start time as proxy for
        // "newness"
        // Priority 3: History (sortOrder=3), desc by finish/end time
        list.sort((a, b) -> {
            int o1 = (int) a.get("_sortOrder");
            int o2 = (int) b.get("_sortOrder");
            if (o1 != o2) {
                return Integer.compare(o1, o2);
            }
            LocalDateTime t1 = (LocalDateTime) a.get("_sortTime");
            LocalDateTime t2 = (LocalDateTime) b.get("_sortTime");
            if (t1 == null)
                return 1;
            if (t2 == null)
                return -1;
            return t2.compareTo(t1); // Descending
        });

        // 5. Pagination
        int total = list.size();
        int fromIndex = (page - 1) * pageSize;
        if (fromIndex >= total) {
            return Result.success(Map.of("records", Collections.emptyList(), "total", total));
        }
        int toIndex = Math.min(fromIndex + pageSize, total);
        List<Map<String, Object>> pageList = list.subList(fromIndex, toIndex);

        // Remove internal sort keys
        pageList.forEach(m -> {
            m.remove("_sortOrder");
            m.remove("_sortTime");
        });

        return Result.success(Map.of("records", pageList, "total", total));
    }

    @Autowired
    private UserService userService;

    @Autowired
    private ClassService classService;

    @GetMapping("/records")
    public Result records(@RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer pageSize,
            HttpSession session) {
        Object userId = session.getAttribute("userId");
        Object roleObj = session.getAttribute("role");
        if (userId == null) {
            return Result.error("401", "未登录");
        }
        String role = (String) roleObj;
        if (!"student".equals(role)) {
            return Result.error("403", "仅学生可访问");
        }

        Page<ExamRecord> pageInfo = new Page<>(page, pageSize);
        QueryWrapper<ExamRecord> wrapper = new QueryWrapper<>();
        wrapper.eq("user_id", ((Number) userId).longValue()).orderByDesc("submit_time");
        Page<ExamRecord> recordPage = examRecordService.page(pageInfo, wrapper);

        List<Map<String, Object>> items = new ArrayList<>();
        for (ExamRecord r : recordPage.getRecords()) {
            Exam exam = examService.getById(r.getExamId());
            Paper paper = null;
            if (exam != null && exam.getPaperId() != null) {
                paper = paperService.getById(exam.getPaperId());
            }

            QueryWrapper<AnswerRecord> ansWrapper = new QueryWrapper<>();
            ansWrapper.eq("record_id", r.getId()).eq("record_type", "EXAM");
            List<AnswerRecord> answers = answerRecordService.list(ansWrapper);
            int totalQuestions = answers.size();
            int correctCount = 0;
            for (AnswerRecord ar : answers) {
                if (ar.getIsCorrect() != null && ar.getIsCorrect() == 1) {
                    correctCount++;
                }
            }
            int wrongCount = Math.max(0, totalQuestions - correctCount);
            double accuracy = totalQuestions == 0 ? 0 : (double) correctCount / totalQuestions * 100;

            Map<String, Object> item = new HashMap<>();
            item.put("examId", r.getExamId());
            item.put("examName", exam == null ? "-" : exam.getName());
            item.put("startTime", exam == null ? null : exam.getStartTime());
            item.put("endTime", exam == null ? null : exam.getEndTime());
            item.put("submitTime", r.getSubmitTime());
            item.put("totalScore", paper == null ? null : paper.getTotalScore());
            item.put("score", r.getTotalScore());
            item.put("accuracy", accuracy);
            item.put("wrongCount", wrongCount);
            items.add(item);
        }

        Map<String, Object> result = new HashMap<>();
        result.put("records", items);
        result.put("total", recordPage.getTotal());
        result.put("current", recordPage.getCurrent());
        result.put("size", recordPage.getSize());
        return Result.success(result);
    }

    @GetMapping("/record-ranks")
    public Result recordRanks(HttpSession session) {
        Object userId = session.getAttribute("userId");
        Object roleObj = session.getAttribute("role");
        if (userId == null) {
            return Result.error("401", "未登录");
        }
        String role = (String) roleObj;
        if (!"student".equals(role)) {
            return Result.error("403", "仅学生可访问");
        }

        User user = userService.getById(((Number) userId).longValue());
        if (user == null || user.getClassId() == null) {
            return Result.success(Collections.emptyList());
        }

        QueryWrapper<ExamRecord> myRecordWrapper = new QueryWrapper<>();
        myRecordWrapper.eq("user_id", ((Number) userId).longValue()).eq("status", 2);
        List<ExamRecord> myRecords = examRecordService.list(myRecordWrapper);
        if (myRecords.isEmpty()) {
            return Result.success(Collections.emptyList());
        }

        QueryWrapper<User> studentWrapper = new QueryWrapper<>();
        studentWrapper.eq("role", "student").eq("class_id", user.getClassId());
        List<User> classStudents = userService.list(studentWrapper);
        if (classStudents.isEmpty()) {
            return Result.success(Collections.emptyList());
        }
        List<Long> classStudentIds = classStudents.stream().map(User::getId).filter(Objects::nonNull).toList();

        List<Map<String, Object>> items = new ArrayList<>();
        for (ExamRecord myRecord : myRecords) {
            if (myRecord.getExamId() == null || myRecord.getTotalScore() == null) {
                continue;
            }
            QueryWrapper<ExamRecord> rankWrapper = new QueryWrapper<>();
            rankWrapper.eq("exam_id", myRecord.getExamId())
                    .eq("status", 2)
                    .in("user_id", classStudentIds)
                    .gt("total_score", myRecord.getTotalScore());
            long rank = examRecordService.count(rankWrapper) + 1;

            Map<String, Object> item = new HashMap<>();
            item.put("examId", myRecord.getExamId());
            item.put("rank", rank);
            items.add(item);
        }
        return Result.success(items);
    }

    @GetMapping("/trend")
    public Result trend(HttpSession session) {
        Object userId = session.getAttribute("userId");
        Object roleObj = session.getAttribute("role");
        if (userId == null) {
            return Result.error("401", "未登录");
        }
        String role = (String) roleObj;
        if (!"student".equals(role)) {
            return Result.error("403", "仅学生可访问");
        }

        User user = userService.getById(((Number) userId).longValue());
        if (user == null || user.getClassId() == null) {
            return Result.success(Collections.emptyList());
        }

        QueryWrapper<User> studentWrapper = new QueryWrapper<>();
        studentWrapper.eq("role", "student").eq("class_id", user.getClassId());
        List<User> students = userService.list(studentWrapper);
        if (students.isEmpty()) {
            return Result.success(Collections.emptyList());
        }

        List<Long> studentIds = students.stream().map(User::getId).toList();
        QueryWrapper<ExamRecord> recordWrapper = new QueryWrapper<>();
        recordWrapper.in("user_id", studentIds).eq("status", 2);
        List<ExamRecord> records = examRecordService.list(recordWrapper);
        if (records.isEmpty()) {
            return Result.success(Collections.emptyList());
        }

        Set<Long> examIds = records.stream().map(ExamRecord::getExamId).filter(Objects::nonNull)
                .collect(Collectors.toSet());
        Map<Long, Exam> examMap = new HashMap<>();
        if (!examIds.isEmpty()) {
            List<Exam> exams = examService.listByIds(examIds);
            for (Exam e : exams) {
                examMap.put(e.getId(), e);
            }
        }

        Map<Long, List<ExamRecord>> byExamId = records.stream().collect(Collectors.groupingBy(ExamRecord::getExamId));
        List<Map<String, Object>> items = new ArrayList<>();
        for (Map.Entry<Long, List<ExamRecord>> entry : byExamId.entrySet()) {
            Long examId = entry.getKey();
            List<ExamRecord> rs = entry.getValue();
            double avg = rs.stream().mapToInt(r -> r.getTotalScore() == null ? 0 : r.getTotalScore()).average()
                    .orElse(0);
            ExamRecord my = rs.stream().filter(r -> Objects.equals(r.getUserId(), ((Number) userId).longValue()))
                    .findFirst().orElse(null);
            Exam exam = examMap.get(examId);

            Map<String, Object> item = new HashMap<>();
            item.put("examId", examId);
            item.put("examName", exam == null ? "-" : exam.getName());
            item.put("examTime", exam == null ? null : exam.getEndTime());
            item.put("myScore", my == null ? null : my.getTotalScore());
            item.put("avgScore", avg);
            items.add(item);
        }

        items.sort((a, b) -> {
            LocalDateTime at = (LocalDateTime) a.get("examTime");
            LocalDateTime bt = (LocalDateTime) b.get("examTime");
            if (at == null && bt == null)
                return 0;
            if (at == null)
                return 1;
            if (bt == null)
                return -1;
            return bt.compareTo(at);
        });

        return Result.success(items);
    }

    @GetMapping("/radar")
    public Result radar(HttpSession session) {
        Object userId = session.getAttribute("userId");
        Object roleObj = session.getAttribute("role");
        if (userId == null) {
            return Result.error("401", "未登录");
        }
        String role = (String) roleObj;
        if (!"student".equals(role)) {
            return Result.error("403", "仅学生可访问");
        }

        User user = userService.getById(((Number) userId).longValue());
        if (user == null || user.getClassId() == null) {
            return Result.success(defaultRadar());
        }

        QueryWrapper<User> studentWrapper = new QueryWrapper<>();
        studentWrapper.eq("role", "student").eq("class_id", user.getClassId());
        List<User> students = userService.list(studentWrapper);
        if (students.isEmpty()) {
            return Result.success(defaultRadar());
        }

        List<Long> studentIds = students.stream().map(User::getId).toList();
        QueryWrapper<ExamRecord> recordWrapper = new QueryWrapper<>();
        recordWrapper.in("user_id", studentIds).eq("status", 2);
        List<ExamRecord> records = examRecordService.list(recordWrapper);
        if (records.isEmpty()) {
            return Result.success(defaultRadar());
        }

        Map<Long, List<ExamRecord>> byExamId = records.stream().collect(Collectors.groupingBy(ExamRecord::getExamId));

        Map<String, Double> myEarned = initDoubleMap();
        Map<String, Double> myMax = initDoubleMap();
        Map<String, Double> classEarned = initDoubleMap();
        Map<String, Double> classMax = initDoubleMap();

        for (Map.Entry<Long, List<ExamRecord>> entry : byExamId.entrySet()) {
            Long examId = entry.getKey();
            List<ExamRecord> rs = entry.getValue();
            Exam exam = examService.getById(examId);
            if (exam == null || exam.getPaperId() == null) {
                continue;
            }

            Map<String, Object> paperDetail = paperService.getPaperDetail(exam.getPaperId());
            List<Map<String, Object>> questions = (List<Map<String, Object>>) paperDetail.get("questions");
            Map<Long, String> qTypeMap = new HashMap<>();
            Map<Long, Integer> qScoreMap = new HashMap<>();
            for (Map<String, Object> q : questions) {
                Long qId = (Long) q.get("questionId");
                String type = (String) q.get("type");
                Integer score = (Integer) q.get("score");
                if (qId != null && type != null) {
                    qTypeMap.put(qId, type);
                }
                if (qId != null && score != null) {
                    qScoreMap.put(qId, score);
                }
            }

            Map<String, Integer> maxPerType = new HashMap<>();
            for (Map.Entry<Long, Integer> q : qScoreMap.entrySet()) {
                String type = qTypeMap.get(q.getKey());
                if (type != null) {
                    maxPerType.merge(type, q.getValue(), Integer::sum);
                }
            }

            List<Long> recordIds = rs.stream().map(ExamRecord::getId).filter(Objects::nonNull).toList();
            if (recordIds.isEmpty()) {
                continue;
            }

            QueryWrapper<AnswerRecord> ansWrapper = new QueryWrapper<>();
            ansWrapper.in("record_id", recordIds).eq("record_type", "EXAM");
            List<AnswerRecord> allAnswers = answerRecordService.list(ansWrapper);
            Map<Long, List<AnswerRecord>> byRecordId = allAnswers.stream()
                    .collect(Collectors.groupingBy(AnswerRecord::getRecordId));

            for (ExamRecord r : rs) {
                List<AnswerRecord> ars = byRecordId.getOrDefault(r.getId(), Collections.emptyList());
                Map<String, Integer> earnedPerType = new HashMap<>();
                for (AnswerRecord ar : ars) {
                    String type = qTypeMap.get(ar.getQuestionId());
                    if (type != null) {
                        earnedPerType.merge(type, ar.getScore() == null ? 0 : ar.getScore(), Integer::sum);
                    }
                }

                for (String t : List.of("single", "multi", "judge", "short")) {
                    double earned = earnedPerType.getOrDefault(t, 0);
                    double max = maxPerType.getOrDefault(t, 0);
                    if (max <= 0)
                        continue;
                    classEarned.merge(t, earned, Double::sum);
                    classMax.merge(t, max, Double::sum);
                    if (Objects.equals(r.getUserId(), ((Number) userId).longValue())) {
                        myEarned.merge(t, earned, Double::sum);
                        myMax.merge(t, max, Double::sum);
                    }
                }
            }
        }

        double myTotalEarned = myEarned.values().stream().mapToDouble(v -> v).sum();
        double myTotalMax = myMax.values().stream().mapToDouble(v -> v).sum();
        double classTotalEarned = classEarned.values().stream().mapToDouble(v -> v).sum();
        double classTotalMax = classMax.values().stream().mapToDouble(v -> v).sum();

        Map<String, Object> result = new HashMap<>();
        result.put("dimensions", List.of("单选", "多选", "判断", "简答", "综合"));
        result.put("myRates",
                List.of(rate(myEarned, myMax, "single"), rate(myEarned, myMax, "multi"), rate(myEarned, myMax, "judge"),
                        rate(myEarned, myMax, "short"), myTotalMax == 0 ? 0 : myTotalEarned / myTotalMax * 100));
        result.put("classRates", List.of(rate(classEarned, classMax, "single"), rate(classEarned, classMax, "multi"),
                rate(classEarned, classMax, "judge"),
                rate(classEarned, classMax, "short"), classTotalMax == 0 ? 0 : classTotalEarned / classTotalMax * 100));
        return Result.success(result);
    }

    private Map<String, Object> defaultRadar() {
        Map<String, Object> result = new HashMap<>();
        result.put("dimensions", List.of("单选", "多选", "判断", "简答", "综合"));
        result.put("myRates", List.of(0, 0, 0, 0, 0));
        result.put("classRates", List.of(0, 0, 0, 0, 0));
        return result;
    }

    private Map<String, Double> initDoubleMap() {
        Map<String, Double> map = new HashMap<>();
        map.put("single", 0.0);
        map.put("multi", 0.0);
        map.put("judge", 0.0);
        map.put("short", 0.0);
        return map;
    }

    private double rate(Map<String, Double> earned, Map<String, Double> max, String type) {
        double m = max.getOrDefault(type, 0.0);
        if (m == 0)
            return 0;
        return earned.getOrDefault(type, 0.0) / m * 100;
    }
}
