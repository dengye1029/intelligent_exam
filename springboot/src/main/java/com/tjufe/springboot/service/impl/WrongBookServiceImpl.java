package com.tjufe.springboot.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.tjufe.springboot.entity.Question;
import com.tjufe.springboot.entity.WrongBook;
import com.tjufe.springboot.mapper.QuestionMapper;
import com.tjufe.springboot.mapper.WrongBookMapper;
import com.tjufe.springboot.service.WrongBookService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Service
public class WrongBookServiceImpl extends ServiceImpl<WrongBookMapper, WrongBook> implements WrongBookService {

    @Autowired
    private QuestionMapper questionMapper;

    @Override
    public void addWrongQuestion(Long userId, Long questionId) {
        QueryWrapper<WrongBook> queryWrapper = new QueryWrapper<>();
        queryWrapper.eq("user_id", userId).eq("question_id", questionId);
        WrongBook record = getOne(queryWrapper);

        if (record == null) {
            record = new WrongBook();
            record.setUserId(userId);
            record.setQuestionId(questionId);
            record.setWrongCount(1);
            record.setLastWrongTime(LocalDateTime.now());
            record.setStatus(0); // Not mastered
            record.setCorrectCount(0);
            save(record);
        } else {
            record.setWrongCount(record.getWrongCount() + 1);
            record.setLastWrongTime(LocalDateTime.now());
            record.setStatus(0); // Reset to not mastered if wrong again
            updateById(record);
        }
    }

    @Override
    public void recordCorrectAnswer(Long userId, Long questionId) {
        QueryWrapper<WrongBook> queryWrapper = new QueryWrapper<>();
        queryWrapper.eq("user_id", userId).eq("question_id", questionId);
        WrongBook record = getOne(queryWrapper);

        if (record != null) {
            record.setCorrectCount(record.getCorrectCount() + 1);
            record.setLastPracticeTime(LocalDateTime.now());
            // Optional: Auto master logic (e.g., if correct > 3 times consecutively)
            // For now, keep manual master
            updateById(record);
        }
    }

    @Override
    public List<Question> getWrongQuestions(Long userId, Boolean onlyUnmastered, Long knowledgePointId, Integer count) {
        QueryWrapper<WrongBook> wbWrapper = new QueryWrapper<>();
        wbWrapper.eq("user_id", userId);
        if (Boolean.TRUE.equals(onlyUnmastered)) {
            wbWrapper.eq("status", 0);
        }

        List<WrongBook> wrongBooks = list(wbWrapper);
        if (wrongBooks.isEmpty()) {
            return Collections.emptyList();
        }

        List<Long> questionIds = wrongBooks.stream().map(WrongBook::getQuestionId).collect(Collectors.toList());

        QueryWrapper<Question> qWrapper = new QueryWrapper<>();
        qWrapper.in("id", questionIds);
        if (knowledgePointId != null) {
            qWrapper.eq("knowledge_point_id", knowledgePointId);
        }

        if (count != null && count > 0) {
            qWrapper.last("ORDER BY RAND() LIMIT " + count);
        }

        return questionMapper.selectList(qWrapper);
    }

    @Override
    public void markAsMastered(Long userId, Long questionId, boolean mastered) {
        QueryWrapper<WrongBook> queryWrapper = new QueryWrapper<>();
        queryWrapper.eq("user_id", userId).eq("question_id", questionId);
        WrongBook record = getOne(queryWrapper);

        if (record != null) {
            record.setStatus(mastered ? 1 : 0);
            updateById(record);
        }
    }

    @Override
    public List<Question> getRecommendedQuestions(Long userId, int count) {
        // Simple recommendation: Find knowledge points of user's wrong questions,
        // and recommend other questions from these knowledge points.

        QueryWrapper<WrongBook> wbWrapper = new QueryWrapper<>();
        wbWrapper.eq("user_id", userId).orderByDesc("last_wrong_time").last("LIMIT 20");
        List<WrongBook> recentWrongs = list(wbWrapper);

        if (recentWrongs.isEmpty()) {
            return Collections.emptyList(); // Or random recommendation
        }

        List<Long> qIds = recentWrongs.stream().map(WrongBook::getQuestionId).collect(Collectors.toList());
        List<Question> wrongQuestions = questionMapper.selectBatchIds(qIds);

        List<Long> kpIds = wrongQuestions.stream()
                .map(Question::getKnowledgePointId)
                .filter(id -> id != null)
                .distinct()
                .collect(Collectors.toList());

        if (kpIds.isEmpty()) {
            return Collections.emptyList();
        }

        QueryWrapper<Question> recommendWrapper = new QueryWrapper<>();
        recommendWrapper.in("knowledge_point_id", kpIds)
                .notIn("id", qIds) // Exclude recently wrong ones
                .last("ORDER BY RAND() LIMIT " + count);

        return questionMapper.selectList(recommendWrapper);
    }

    @Override
    public Map<String, Object> getWrongBookSummary(Long userId) {
        QueryWrapper<WrongBook> totalWrapper = new QueryWrapper<>();
        totalWrapper.eq("user_id", userId);
        long total = count(totalWrapper);

        QueryWrapper<WrongBook> unmasteredWrapper = new QueryWrapper<>();
        unmasteredWrapper.eq("user_id", userId).eq("status", 0);
        long unmastered = count(unmasteredWrapper);

        Map<String, Object> summary = new HashMap<>();
        summary.put("wrongCount", total);
        summary.put("unmasteredCount", unmastered);
        summary.put("masteredCount", total - unmastered);
        return summary;
    }
}
