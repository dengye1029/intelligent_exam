package com.tjufe.springboot.service;

import com.baomidou.mybatisplus.extension.service.IService;
import com.tjufe.springboot.entity.Question;

import java.util.List;

public interface QuestionService extends IService<Question> {
    List<Question> getRandomQuestions(Integer count);

    List<Question> getRandomQuestionsByKnowledgePoints(Integer count, List<Long> knowledgePointIds);

    boolean deleteQuestion(Long id);
}
