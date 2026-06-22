package com.tjufe.springboot.controller;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.entity.Question;
import com.tjufe.springboot.service.QuestionService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.util.StringUtils;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/questions")
public class QuestionController {

    @Autowired
    private QuestionService questionService;

    @GetMapping
    public Result list(@RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer pageSize,
            @RequestParam(required = false) Long knowledgePointId,
            @RequestParam(required = false) Integer difficulty,
            @RequestParam(required = false) String type,
            @RequestParam(required = false) String content) {
        Page<Question> pageInfo = new Page<>(page, pageSize);
        QueryWrapper<Question> queryWrapper = new QueryWrapper<>();

        if (knowledgePointId != null) {
            queryWrapper.eq("knowledge_point_id", knowledgePointId);
        }
        if (difficulty != null) {
            queryWrapper.eq("difficulty", difficulty);
        }
        if (StringUtils.hasText(type)) {
            queryWrapper.eq("type", type);
        }
        if (StringUtils.hasText(content)) {
            queryWrapper.like("content", content);
        }

        return Result.success(questionService.page(pageInfo, queryWrapper));
    }

    @GetMapping("/{id}")
    public Result getById(@PathVariable Long id) {
        return Result.success(questionService.getById(id));
    }

    @PostMapping
    public Result save(@RequestBody Question question) {
        questionService.save(question);
        return Result.success();
    }

    @PutMapping
    public Result update(@RequestBody Question question) {
        questionService.updateById(question);
        return Result.success();
    }

    @DeleteMapping("/{id}")
    public Result delete(@PathVariable Long id) {
        try {
            boolean success = questionService.deleteQuestion(id);
            if (success) {
                return Result.success();
            } else {
                return Result.error("500", "删除失败，题目可能不存在");
            }
        } catch (Exception e) {
            e.printStackTrace();
            return Result.error("500", "删除失败：" + e.getMessage());
        }
    }
}
