package com.tjufe.springboot.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.entity.Paper;
import com.tjufe.springboot.entity.PaperQuestion;
import com.tjufe.springboot.entity.Question;
import com.tjufe.springboot.mapper.PaperMapper;
import com.tjufe.springboot.mapper.PaperQuestionMapper;
import com.tjufe.springboot.mapper.QuestionMapper;
import com.tjufe.springboot.service.PaperService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.io.Serializable;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Service
public class PaperServiceImpl extends ServiceImpl<PaperMapper, Paper> implements PaperService {

    @Autowired
    private PaperQuestionMapper paperQuestionMapper;

    @Autowired
    private QuestionMapper questionMapper;

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Result createPaper(Paper paper, List<PaperQuestion> questions) {
        paper.setStatus(0); // Draft
        paper.setVersion(1);
        paper.setCreatedAt(LocalDateTime.now());
        paper.setUpdatedAt(LocalDateTime.now());
        save(paper);

        savePaperQuestions(paper.getId(), questions);
        return Result.success(paper);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public boolean removeById(Serializable id) {
        // Delete related paper_questions first
        QueryWrapper<PaperQuestion> queryWrapper = new QueryWrapper<>();
        queryWrapper.eq("paper_id", id);
        paperQuestionMapper.delete(queryWrapper);

        return super.removeById(id);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Result updatePaper(Paper paper, List<PaperQuestion> questions) {
        Paper oldPaper = getById(paper.getId());
        if (oldPaper == null) {
            return Result.error("404", "试卷不存在");
        }

        // Update basic info
        oldPaper.setName(paper.getName());
        oldPaper.setCourse(paper.getCourse());
        oldPaper.setTotalScore(paper.getTotalScore());
        oldPaper.setDurationMinutes(paper.getDurationMinutes());
        oldPaper.setDescription(paper.getDescription());
        oldPaper.setUpdatedAt(LocalDateTime.now());
        oldPaper.setVersion(oldPaper.getVersion() + 1);
        updateById(oldPaper);

        // Update questions (Delete all and re-add for simplicity, or diff update)
        QueryWrapper<PaperQuestion> queryWrapper = new QueryWrapper<>();
        queryWrapper.eq("paper_id", paper.getId());
        paperQuestionMapper.delete(queryWrapper);

        savePaperQuestions(paper.getId(), questions);
        return Result.success(oldPaper);
    }

    private void savePaperQuestions(Long paperId, List<PaperQuestion> questions) {
        if (questions != null && !questions.isEmpty()) {
            for (int i = 0; i < questions.size(); i++) {
                PaperQuestion pq = questions.get(i);
                pq.setPaperId(paperId);
                pq.setDisplayOrder(i + 1); // Auto order based on list index
                // score should be set in frontend or validated here
                paperQuestionMapper.insert(pq);
            }
        }
    }

    @Override
    public Result publishPaper(Long id) {
        Paper paper = getById(id);
        if (paper == null)
            return Result.error("404", "试卷不存在");
        paper.setStatus(1); // Published
        paper.setUpdatedAt(LocalDateTime.now());
        updateById(paper);
        return Result.success();
    }

    @Override
    public Result archivePaper(Long id) {
        Paper paper = getById(id);
        if (paper == null)
            return Result.error("404", "试卷不存在");
        paper.setStatus(2); // Archived
        paper.setUpdatedAt(LocalDateTime.now());
        updateById(paper);
        return Result.success();
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Result copyPaper(Long id) {
        Paper oldPaper = getById(id);
        if (oldPaper == null)
            return Result.error("404", "试卷不存在");

        Paper newPaper = new Paper();
        newPaper.setName(oldPaper.getName() + " - 副本");
        newPaper.setCourse(oldPaper.getCourse());
        newPaper.setTotalScore(oldPaper.getTotalScore());
        newPaper.setDurationMinutes(oldPaper.getDurationMinutes());
        newPaper.setDescription(oldPaper.getDescription());
        newPaper.setCreatorId(oldPaper.getCreatorId()); // Or current user
        newPaper.setStatus(0); // Draft
        newPaper.setVersion(1);
        newPaper.setCreatedAt(LocalDateTime.now());
        newPaper.setUpdatedAt(LocalDateTime.now());
        save(newPaper);

        QueryWrapper<PaperQuestion> queryWrapper = new QueryWrapper<>();
        queryWrapper.eq("paper_id", id);
        List<PaperQuestion> questions = paperQuestionMapper.selectList(queryWrapper);

        if (questions != null) {
            for (PaperQuestion q : questions) {
                PaperQuestion newQ = new PaperQuestion();
                newQ.setPaperId(newPaper.getId());
                newQ.setQuestionId(q.getQuestionId());
                newQ.setScore(q.getScore());
                newQ.setDisplayOrder(q.getDisplayOrder());
                paperQuestionMapper.insert(newQ);
            }
        }
        return Result.success(newPaper);
    }

    @Override
    public Map<String, Object> getPaperDetail(Long id) {
        Paper paper = getById(id);
        if (paper == null)
            return null;

        QueryWrapper<PaperQuestion> pqWrapper = new QueryWrapper<>();
        pqWrapper.eq("paper_id", id).orderByAsc("display_order");
        List<PaperQuestion> paperQuestions = paperQuestionMapper.selectList(pqWrapper);

        List<Map<String, Object>> questionsWithDetail = new ArrayList<>();
        if (!paperQuestions.isEmpty()) {
            List<Long> qIds = paperQuestions.stream().map(PaperQuestion::getQuestionId).collect(Collectors.toList());
            Map<Long, Question> questionMap = questionMapper.selectBatchIds(qIds).stream()
                    .collect(Collectors.toMap(Question::getId, q -> q));

            for (PaperQuestion pq : paperQuestions) {
                Map<String, Object> item = new HashMap<>();
                item.put("paperQuestionId", pq.getId());
                item.put("questionId", pq.getQuestionId());
                item.put("score", pq.getScore());
                item.put("displayOrder", pq.getDisplayOrder());

                Question q = questionMap.get(pq.getQuestionId());
                if (q != null) {
                    item.put("content", q.getContent());
                    item.put("type", q.getType());
                    item.put("optionsJson", q.getOptionsJson());
                    item.put("answer", q.getAnswer()); // Depending on permission, maybe hide this
                    item.put("analysis", q.getAnalysis());
                    item.put("difficulty", q.getDifficulty());
                }
                questionsWithDetail.add(item);
            }
        }

        Map<String, Object> result = new HashMap<>();
        result.put("paper", paper);
        result.put("questions", questionsWithDetail);
        return result;
    }
}
