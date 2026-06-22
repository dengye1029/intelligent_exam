package com.tjufe.springboot.controller;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.entity.AnswerRecord;
import com.tjufe.springboot.entity.Practice;
import com.tjufe.springboot.entity.User;
import com.tjufe.springboot.service.AnswerRecordService;
import com.tjufe.springboot.service.PracticeService;
import com.tjufe.springboot.service.UserService;
import jakarta.servlet.http.HttpSession;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.time.Duration;
import java.util.*;

@RestController
@RequestMapping("/api/practice")
public class PracticeAnalyticsController {

    @Autowired
    private PracticeService practiceService;

    @Autowired
    private AnswerRecordService answerRecordService;

    @Autowired
    private UserService userService;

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

        Page<Practice> pageInfo = new Page<>(page, pageSize);
        QueryWrapper<Practice> wrapper = new QueryWrapper<>();
        wrapper.eq("user_id", ((Number) userId).longValue()).orderByDesc("created_at");
        Page<Practice> practicePage = practiceService.page(pageInfo, wrapper);

        List<Map<String, Object>> items = new ArrayList<>();
        for (Practice p : practicePage.getRecords()) {
            QueryWrapper<AnswerRecord> ansWrapper = new QueryWrapper<>();
            ansWrapper.eq("record_id", p.getId()).eq("record_type", "PRACTICE");
            List<AnswerRecord> answers = answerRecordService.list(ansWrapper);
            int total = answers.size();
            int correct = 0;
            for (AnswerRecord ar : answers) {
                if (ar.getIsCorrect() != null && ar.getIsCorrect() == 1) {
                    correct++;
                }
            }
            double accuracy = total == 0 ? 0 : (double) correct / total * 100;

            Long durationSeconds = null;
            if (p.getFinishedAt() != null && p.getCreatedAt() != null) {
                durationSeconds = Duration.between(p.getCreatedAt(), p.getFinishedAt()).getSeconds();
            }

            Map<String, Object> item = new HashMap<>();
            item.put("practiceId", p.getId());
            item.put("practiceName", practiceName(p.getMode()));
            item.put("practiceTime", p.getCreatedAt());
            item.put("questionCount", total);
            item.put("correctCount", correct);
            item.put("accuracy", accuracy);
            item.put("durationSeconds", durationSeconds);
            items.add(item);
        }

        Map<String, Object> result = new HashMap<>();
        result.put("records", items);
        result.put("total", practicePage.getTotal());
        result.put("current", practicePage.getCurrent());
        result.put("size", practicePage.getSize());
        return Result.success(result);
    }

    @GetMapping("/rank")
    public Result rank(@RequestParam(defaultValue = "questionCount") String type, HttpSession session) {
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
        QueryWrapper<Practice> practiceWrapper = new QueryWrapper<>();
        practiceWrapper.in("user_id", studentIds);
        List<Practice> practices = practiceService.list(practiceWrapper);
        if (practices.isEmpty()) {
            return Result.success(Collections.emptyList());
        }

        Map<Long, Long> practiceToUser = new HashMap<>();
        for (Practice p : practices) {
            practiceToUser.put(p.getId(), p.getUserId());
        }

        QueryWrapper<AnswerRecord> ansWrapper = new QueryWrapper<>();
        ansWrapper.in("record_id", practiceToUser.keySet()).eq("record_type", "PRACTICE");
        List<AnswerRecord> answers = answerRecordService.list(ansWrapper);

        Map<Long, Integer> totalByUser = new HashMap<>();
        Map<Long, Integer> correctByUser = new HashMap<>();
        for (AnswerRecord ar : answers) {
            Long uid = practiceToUser.get(ar.getRecordId());
            if (uid == null)
                continue;
            totalByUser.merge(uid, 1, Integer::sum);
            if (ar.getIsCorrect() != null && ar.getIsCorrect() == 1) {
                correctByUser.merge(uid, 1, Integer::sum);
            }
        }

        List<Map<String, Object>> list = new ArrayList<>();
        for (User s : students) {
            int total = totalByUser.getOrDefault(s.getId(), 0);
            int correct = correctByUser.getOrDefault(s.getId(), 0);
            double accuracy = total == 0 ? 0 : (double) correct / total * 100;
            Map<String, Object> item = new HashMap<>();
            item.put("userId", s.getId());
            item.put("name", s.getName() == null ? s.getUsername() : s.getName());
            item.put("questionCount", total);
            item.put("accuracy", accuracy);
            list.add(item);
        }

        if ("accuracy".equals(type)) {
            list.sort((a, b) -> Double.compare((Double) b.get("accuracy"), (Double) a.get("accuracy")));
        } else {
            list.sort((a, b) -> Integer.compare((Integer) b.get("questionCount"), (Integer) a.get("questionCount")));
        }

        int rank = 1;
        int lastRank = 1;
        double lastKey = Double.NaN;
        for (int i = 0; i < list.size(); i++) {
            Map<String, Object> item = list.get(i);
            double key = "accuracy".equals(type) ? (Double) item.get("accuracy")
                    : ((Integer) item.get("questionCount")).doubleValue();
            if (i == 0) {
                lastKey = key;
                lastRank = rank;
            } else if (Double.compare(key, lastKey) != 0) {
                lastRank = rank;
                lastKey = key;
            }
            item.put("rank", lastRank);
            rank++;
        }

        return Result.success(list);
    }

    private String practiceName(String mode) {
        if ("special".equals(mode))
            return "专项练习";
        if ("wrong".equals(mode))
            return "错题练习";
        return "随机练习";
    }
}
