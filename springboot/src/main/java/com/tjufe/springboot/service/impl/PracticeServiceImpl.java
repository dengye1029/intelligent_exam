package com.tjufe.springboot.service.impl;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.entity.Practice;
import com.tjufe.springboot.entity.Question;
import com.tjufe.springboot.mapper.PracticeMapper;
import com.tjufe.springboot.service.PracticeService;
import com.tjufe.springboot.service.QuestionService;
import com.tjufe.springboot.service.WrongBookService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
public class PracticeServiceImpl extends ServiceImpl<PracticeMapper, Practice> implements PracticeService {

    @Autowired
    private QuestionService questionService;

    @Autowired
    private WrongBookService wrongBookService;

    @Override
    public Result<Map<String, Object>> createPractice(Long userId, String mode, List<Long> knowledgePointIds,
            Boolean onlyUnmastered) {
        Practice practice = new Practice();
        practice.setUserId(userId);
        practice.setMode(mode);
        practice.setCreatedAt(LocalDateTime.now());
        save(practice);

        List<Question> questions = new ArrayList<>();
        if ("special".equals(mode) && knowledgePointIds != null && !knowledgePointIds.isEmpty()) {
            questions = questionService.getRandomQuestionsByKnowledgePoints(10, knowledgePointIds);
        } else if ("wrong".equals(mode)) {
            // If knowledgePointIds is provided, filter by them; otherwise filter by all.
            // Usually wrong book practice doesn't strictly need knowledgePointIds unless
            // specified.
            // We can support filtering by one or multiple KPs if passed.
            Long kpId = (knowledgePointIds != null && !knowledgePointIds.isEmpty()) ? knowledgePointIds.get(0) : null;
            questions = wrongBookService.getWrongQuestions(userId, onlyUnmastered, kpId, 10);
        } else {
            questions = questionService.getRandomQuestions(10);
        }

        if (questions.isEmpty()) {
            if ("wrong".equals(mode)) {
                return Result.error("404", "没有符合条件的错题");
            }
            return Result.error("404", "未找到符合条件的题目");
        }

        Map<String, Object> map = new HashMap<>();
        map.put("practiceId", practice.getId());
        map.put("questions", questions);

        return Result.success(map);
    }
}
