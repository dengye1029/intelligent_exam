package com.tjufe.springboot.service;

import com.baomidou.mybatisplus.extension.service.IService;
import com.tjufe.springboot.entity.Question;
import com.tjufe.springboot.entity.WrongBook;

import java.util.List;
import java.util.Map;

public interface WrongBookService extends IService<WrongBook> {
    void addWrongQuestion(Long userId, Long questionId);

    void recordCorrectAnswer(Long userId, Long questionId);

    List<Question> getWrongQuestions(Long userId, Boolean onlyUnmastered, Long knowledgePointId, Integer count);

    void markAsMastered(Long userId, Long questionId, boolean mastered);

    List<Question> getRecommendedQuestions(Long userId, int count);

    Map<String, Object> getWrongBookSummary(Long userId);
}
