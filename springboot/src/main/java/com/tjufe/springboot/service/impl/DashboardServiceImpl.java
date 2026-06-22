package com.tjufe.springboot.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.tjufe.springboot.entity.AnswerRecord;
import com.tjufe.springboot.entity.ExamRecord;
import com.tjufe.springboot.entity.Practice;
import com.tjufe.springboot.mapper.AnswerRecordMapper;
import com.tjufe.springboot.mapper.ExamRecordMapper;
import com.tjufe.springboot.mapper.PracticeMapper;
import com.tjufe.springboot.service.DashboardService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.DayOfWeek;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.temporal.ChronoUnit;
import java.util.*;
import java.util.stream.Collectors;

@Service
public class DashboardServiceImpl implements DashboardService {

    @Autowired
    private PracticeMapper practiceMapper;
    @Autowired
    private ExamRecordMapper examRecordMapper;
    @Autowired
    private AnswerRecordMapper answerRecordMapper;

    @Override
    public Map<String, Object> getStats(Long userId) {
        LocalDateTime now = LocalDateTime.now();

        // Calculate this week's start (Monday 00:00:00) and end (Sunday 23:59:59)
        // Adjust for Monday start of week
        LocalDateTime weekStart = now.with(DayOfWeek.MONDAY).with(LocalTime.MIN);
        // If today is Sunday, now.with(MONDAY) returns LAST Monday. Correct.
        // If today is Monday, returns TODAY 00:00. Correct.
        // Be careful with DayOfWeek behavior in different locales, but Java Time uses
        // ISO-8601 (Monday is 1).

        LocalDateTime weekEnd = now.with(DayOfWeek.SUNDAY).with(LocalTime.MAX);

        // 1. Weekly Practice Accuracy (Only Practice, Mon-Sun)
        List<Practice> weeklyPractices = practiceMapper.selectList(new QueryWrapper<Practice>()
                .eq("user_id", userId)
                .ge("created_at", weekStart)
                .le("created_at", weekEnd)
                .isNotNull("finished_at")); // Only finished practices

        double accuracy = 0.0;
        if (!weeklyPractices.isEmpty()) {
            List<Long> practiceIds = weeklyPractices.stream().map(Practice::getId).collect(Collectors.toList());
            if (!practiceIds.isEmpty()) {
                List<AnswerRecord> answers = answerRecordMapper.selectList(new QueryWrapper<AnswerRecord>()
                        .in("record_id", practiceIds)
                        .eq("record_type", "PRACTICE"));

                if (!answers.isEmpty()) {
                    long correctCount = answers.stream().filter(a -> a.getIsCorrect() != null && a.getIsCorrect() == 1)
                            .count();
                    accuracy = (double) correctCount / answers.size() * 100;
                }
            }
        }
        // Round to 1 decimal place
        BigDecimal bdAccuracy = new BigDecimal(accuracy).setScale(1, RoundingMode.HALF_UP);

        // 2. Weekly Study Minutes (Practice + Exam, Mon-Sun)
        // Practice Duration
        long practiceMinutes = weeklyPractices.stream()
                .mapToLong(p -> {
                    LocalDateTime start = p.getCreatedAt();
                    LocalDateTime end = p.getFinishedAt();
                    return (start != null && end != null) ? ChronoUnit.MINUTES.between(start, end) : 0;
                })
                .sum();

        // Exam Duration (need to query exams this week)
        List<ExamRecord> weeklyExams = examRecordMapper.selectList(new QueryWrapper<ExamRecord>()
                .eq("user_id", userId)
                .ge("submit_time", weekStart) // Use submit_time for exams
                .le("submit_time", weekEnd)
                .ge("status", 1)); // Submitted or Graded

        long examMinutes = weeklyExams.stream()
                .mapToLong(e -> {
                    LocalDateTime start = e.getCreatedAt(); // assuming createdAt is start
                    LocalDateTime end = e.getSubmitTime();
                    return (start != null && end != null) ? ChronoUnit.MINUTES.between(start, end) : 0;
                })
                .sum();

        long totalMinutes = practiceMinutes + examMinutes;

        // 3. Consecutive Study Days
        // Get all dates with valid activity (finished practice or submitted exam)

        List<Practice> allPractices = practiceMapper.selectList(new QueryWrapper<Practice>()
                .eq("user_id", userId)
                .isNotNull("finished_at")
                .orderByDesc("finished_at"));

        List<ExamRecord> allExams = examRecordMapper.selectList(new QueryWrapper<ExamRecord>()
                .eq("user_id", userId)
                .ge("status", 1) // Submitted or Graded
                .orderByDesc("submit_time"));

        Set<LocalDate> studyDates = new HashSet<>();
        if (allPractices != null) {
            allPractices.forEach(p -> {
                if (p.getFinishedAt() != null)
                    studyDates.add(p.getFinishedAt().toLocalDate());
            });
        }
        if (allExams != null) {
            allExams.forEach(e -> {
                if (e.getSubmitTime() != null)
                    studyDates.add(e.getSubmitTime().toLocalDate());
            });
        }

        int consecutiveDays = 0;
        LocalDate checkDate = LocalDate.now();

        // Check today first
        if (studyDates.contains(checkDate)) {
            consecutiveDays++;
            checkDate = checkDate.minusDays(1);
        } else {
            // Check yesterday
            checkDate = checkDate.minusDays(1);
        }

        while (studyDates.contains(checkDate)) {
            consecutiveDays++;
            checkDate = checkDate.minusDays(1);
        }

        Map<String, Object> result = new HashMap<>();
        result.put("weeklyPracticeAccuracy", bdAccuracy);
        result.put("weeklyStudyMinutes", totalMinutes);
        result.put("consecutiveStudyDays", consecutiveDays);

        return result;
    }
}
