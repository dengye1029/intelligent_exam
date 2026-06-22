package com.tjufe.springboot.controller;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.entity.AnswerRecord;
import com.tjufe.springboot.entity.KnowledgePoint;
import com.tjufe.springboot.entity.Practice;
import com.tjufe.springboot.entity.Question;
import com.tjufe.springboot.entity.WrongBook;
import com.tjufe.springboot.service.AnswerRecordService;
import com.tjufe.springboot.service.KnowledgePointService;
import com.tjufe.springboot.service.PracticeService;
import com.tjufe.springboot.service.QuestionService;
import com.tjufe.springboot.service.ScoringService;
import com.tjufe.springboot.service.WrongBookService;
import jakarta.servlet.http.HttpSession;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.*;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api/practices")
public class PracticeController {

    @Autowired
    private PracticeService practiceService;

    @Autowired
    private WrongBookService wrongBookService;

    @Autowired
    private AnswerRecordService answerRecordService;

    @Autowired
    private QuestionService questionService;

    @Autowired
    private ScoringService scoringService;

    @Autowired
    private KnowledgePointService knowledgePointService;

    @Value("${scoring.threshold.similarity:0.6}")
    private double similarityThreshold;

    @PostMapping("/start")
    public Result start(@RequestBody Map<String, Object> payload, HttpSession session) {
        Object userId = session.getAttribute("userId");
        if (userId == null) {
            return Result.error("401", "未登录");
        }
        String mode = (String) payload.getOrDefault("mode", "random");
        List<Long> knowledgePointIds = null;
        if (payload.containsKey("knowledgePointIds")) {
            Object ids = payload.get("knowledgePointIds");
            if (ids instanceof List) {
                knowledgePointIds = ((List<?>) ids).stream()
                        .map(id -> Long.valueOf(id.toString()))
                        .toList();
            }
        }
        Boolean onlyUnmastered = (Boolean) payload.getOrDefault("onlyUnmastered", false);
        return practiceService.createPractice((Long) userId, mode, knowledgePointIds, onlyUnmastered);
    }

    @PostMapping("/{id}/submit")
    public Result submit(@PathVariable Long id, @RequestBody SubmitDto dto, HttpSession session) {
        Object userId = session.getAttribute("userId");
        if (userId == null) {
            return Result.error("401", "未登录");
        }

        // 1. Check answer
        Question question = questionService.getById(dto.questionId());
        if (question == null) {
            return Result.error("404", "题目不存在");
        }

        boolean isCorrect = false;
        double score = 0.0;

        if ("short".equals(question.getType())) {
            // NLP scoring for short answers
            double similarity = scoringService.evaluateShortAnswer(dto.answer(), question.getAnswer());
            // Threshold from config
            if (similarity >= similarityThreshold) {
                isCorrect = true;
                score = question.getScore(); // Full marks if above threshold, or similarity * totalScore?
                                             // Let's give full marks for now if correct.
            }
        } else if ("multi".equals(question.getType())) {
            if (checkMultiChoiceAnswer(question.getAnswer(), dto.answer())) {
                isCorrect = true;
                score = question.getScore();
            }
        } else {
            // Simple comparison for others
            if (Objects.equals(question.getAnswer(), dto.answer())) {
                isCorrect = true;
                score = question.getScore();
            }
        }

        // 2. Save AnswerRecord
        AnswerRecord record = new AnswerRecord();
        record.setRecordId(id);
        record.setRecordType("PRACTICE");
        record.setQuestionId(dto.questionId());
        record.setUserAnswer(dto.answer());
        record.setIsCorrect(isCorrect ? 1 : 0);
        record.setScore((int) score);
        answerRecordService.save(record);

        // 2.1 Mark finishedAt when reaching 10 answers (default practice length)
        Practice practice = practiceService.getById(id);
        if (practice != null && practice.getFinishedAt() == null) {
            QueryWrapper<AnswerRecord> cntWrapper = new QueryWrapper<>();
            cntWrapper.eq("record_id", id).eq("record_type", "PRACTICE");
            long answered = answerRecordService.count(cntWrapper);
            if (answered >= 10) {
                practice.setFinishedAt(java.time.LocalDateTime.now());
                practiceService.updateById(practice);
            }
        }

        // 3. Update WrongBook
        if (!isCorrect) {
            wrongBookService.addWrongQuestion((Long) userId, dto.questionId());
        } else {
            // If correct, record it (to update last practice time and correct count)
            wrongBookService.recordCorrectAnswer((Long) userId, dto.questionId());
        }

        Map<String, Object> result = new HashMap<>();
        result.put("isCorrect", isCorrect);
        result.put("correctAnswer", question.getAnswer());
        result.put("analysis", question.getAnalysis());

        return Result.success(result);
    }

    public record SubmitDto(Long questionId, String answer) {
    }

    @GetMapping("/{id}/report")
    public Result getReport(@PathVariable Long id, HttpSession session) {
        Object userId = session.getAttribute("userId");
        if (userId == null) {
            return Result.error("401", "未登录");
        }

        Practice practice = practiceService.getById(id);
        if (practice == null || !practice.getUserId().equals(userId)) {
            return Result.error("403", "无权访问");
        }

        QueryWrapper<AnswerRecord> queryWrapper = new QueryWrapper<>();
        queryWrapper.eq("record_id", id).eq("record_type", "PRACTICE");
        List<AnswerRecord> records = answerRecordService.list(queryWrapper);

        int total = records.size();
        int correct = 0;
        int score = 0;

        Map<Long, Map<String, Object>> kpStats = new HashMap<>();

        for (AnswerRecord r : records) {
            if (r.getIsCorrect() == 1) {
                correct++;
                score += r.getScore();
            }

            Question q = questionService.getById(r.getQuestionId());
            if (q != null && q.getKnowledgePointId() != null) {
                Long kpId = q.getKnowledgePointId();
                if (!kpStats.containsKey(kpId)) {
                    Map<String, Object> stat = new HashMap<>();
                    stat.put("total", 0);
                    stat.put("correct", 0);
                    kpStats.put(kpId, stat);
                }
                Map<String, Object> stat = kpStats.get(kpId);
                stat.put("total", (int) stat.get("total") + 1);
                if (r.getIsCorrect() == 1) {
                    stat.put("correct", (int) stat.get("correct") + 1);
                }
            }
        }

        List<Map<String, Object>> kpAnalysis = new ArrayList<>();
        for (Map.Entry<Long, Map<String, Object>> entry : kpStats.entrySet()) {
            KnowledgePoint kp = knowledgePointService.getById(entry.getKey());
            Map<String, Object> stat = entry.getValue();
            stat.put("name", kp != null ? kp.getName() : "Unknown");
            stat.put("id", entry.getKey());
            int t = (int) stat.get("total");
            int c = (int) stat.get("correct");
            stat.put("accuracy", t == 0 ? 0 : (double) c / t * 100);
            kpAnalysis.add(stat);
        }

        Map<String, Object> report = new HashMap<>();
        report.put("totalQuestions", total);
        report.put("correctCount", correct);
        report.put("totalScore", score);
        report.put("accuracy", total == 0 ? 0 : (double) correct / total * 100);
        report.put("knowledgePointAnalysis", kpAnalysis);

        // Add recommendations
        List<Question> recommended = wrongBookService.getRecommendedQuestions((Long) userId, 5);
        report.put("recommendations", recommended);

        return Result.success(report);
    }

    @GetMapping
    public Result list(@RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer pageSize,
            @RequestParam(required = false) Long userId) {
        Page<Practice> pageInfo = new Page<>(page, pageSize);
        QueryWrapper<Practice> queryWrapper = new QueryWrapper<>();
        if (userId != null) {
            queryWrapper.eq("user_id", userId);
        }
        return Result.success(practiceService.page(pageInfo, queryWrapper));
    }

    @GetMapping("/my")
    public Result myList(@RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer pageSize,
            HttpSession session) {
        Object userId = session.getAttribute("userId");
        if (userId == null) {
            return Result.error("401", "未登录");
        }
        Page<Practice> pageInfo = new Page<>(page, pageSize);
        QueryWrapper<Practice> queryWrapper = new QueryWrapper<>();
        queryWrapper.eq("user_id", (Long) userId).orderByDesc("created_at");
        return Result.success(practiceService.page(pageInfo, queryWrapper));
    }

    @GetMapping("/my/summary")
    public Result mySummary(HttpSession session) {
        Object userId = session.getAttribute("userId");
        if (userId == null) {
            return Result.error("401", "未登录");
        }

        QueryWrapper<Practice> countWrapper = new QueryWrapper<>();
        countWrapper.eq("user_id", (Long) userId);
        long practiceCount = practiceService.count(countWrapper);

        QueryWrapper<Practice> latestWrapper = new QueryWrapper<>();
        latestWrapper.eq("user_id", (Long) userId).orderByDesc("created_at").last("limit 1");
        Practice latestPractice = practiceService.getOne(latestWrapper, false);

        Map<String, Object> wbSummary = wrongBookService.getWrongBookSummary((Long) userId);

        Map<String, Object> data = new HashMap<>();
        data.put("practiceCount", practiceCount);
        data.put("lastPracticeAt", latestPractice == null ? null : latestPractice.getCreatedAt());
        data.putAll(wbSummary); // Include totalWrong, unmasteredCount, masteredCount

        return Result.success(data);
    }

    @PostMapping
    public Result save(@RequestBody Practice practice) {
        practiceService.save(practice);
        return Result.success(practice);
    }

    @GetMapping("/{id}")
    public Result getById(@PathVariable Long id) {
        return Result.success(practiceService.getById(id));
    }

    @PutMapping("/{id}/master/{questionId}")
    public Result markMastered(@PathVariable Long id, @PathVariable Long questionId, @RequestParam boolean mastered,
            HttpSession session) {
        Object userId = session.getAttribute("userId");
        if (userId == null) {
            return Result.error("401", "未登录");
        }
        wrongBookService.markAsMastered((Long) userId, questionId, mastered);
        return Result.success();
    }

    private boolean checkMultiChoiceAnswer(String dbAnswer, String userAnswer) {
        if (dbAnswer == null || userAnswer == null)
            return false;
        try {
            ObjectMapper mapper = new ObjectMapper();
            List<String> dbList;
            if (dbAnswer.trim().startsWith("[")) {
                dbList = mapper.readValue(dbAnswer, new TypeReference<List<String>>() {
                });
            } else {
                dbList = Arrays.asList(dbAnswer.split(","));
            }

            List<String> userList;
            if (userAnswer.trim().startsWith("[")) {
                userList = mapper.readValue(userAnswer, new TypeReference<List<String>>() {
                });
            } else {
                userList = Arrays.asList(userAnswer.split(","));
            }

            Set<String> dbSet = dbList.stream().map(String::trim).collect(Collectors.toSet());
            Set<String> userSet = userList.stream().map(String::trim).collect(Collectors.toSet());

            return dbSet.equals(userSet);
        } catch (Exception e) {
            e.printStackTrace();
            return Objects.equals(dbAnswer, userAnswer);
        }
    }
}
