package com.tjufe.springboot.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.tjufe.springboot.entity.AnswerRecord;
import com.tjufe.springboot.entity.PaperQuestion;
import com.tjufe.springboot.entity.Question;
import com.tjufe.springboot.entity.WrongBook;
import com.tjufe.springboot.mapper.AnswerRecordMapper;
import com.tjufe.springboot.mapper.PaperQuestionMapper;
import com.tjufe.springboot.mapper.QuestionMapper;
import com.tjufe.springboot.mapper.WrongBookMapper;
import com.tjufe.springboot.service.QuestionService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
public class QuestionServiceImpl extends ServiceImpl<QuestionMapper, Question> implements QuestionService {

    @Autowired
    private PaperQuestionMapper paperQuestionMapper;

    @Autowired
    private AnswerRecordMapper answerRecordMapper;

    @Autowired
    private WrongBookMapper wrongBookMapper;

    @Override
    public List<Question> getRandomQuestions(Integer count) {
        return baseMapper.selectList(new QueryWrapper<Question>().last("ORDER BY RAND() LIMIT " + count));
    }

    @Override
    public List<Question> getRandomQuestionsByKnowledgePoints(Integer count, List<Long> knowledgePointIds) {
        QueryWrapper<Question> queryWrapper = new QueryWrapper<>();
        queryWrapper.in("knowledge_point_id", knowledgePointIds);
        queryWrapper.last("ORDER BY RAND() LIMIT " + count);
        return baseMapper.selectList(queryWrapper);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public boolean deleteQuestion(Long id) {
        // 1. Delete from paper_question
        paperQuestionMapper.delete(new QueryWrapper<PaperQuestion>().eq("question_id", id));

        // 2. Delete from answer_record
        answerRecordMapper.delete(new QueryWrapper<AnswerRecord>().eq("question_id", id));

        // 3. Delete from wrong_book
        wrongBookMapper.delete(new QueryWrapper<WrongBook>().eq("question_id", id));

        // 4. Delete the question itself
        return removeById(id);
    }
}
