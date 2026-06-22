package com.tjufe.springboot.controller;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.entity.Paper;
import com.tjufe.springboot.service.PaperService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.util.StringUtils;
import org.springframework.web.bind.annotation.*;

import com.tjufe.springboot.entity.PaperQuestion;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/papers")
public class PaperController {

    @Autowired
    private PaperService paperService;

    @GetMapping
    public Result list(@RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer pageSize,
            @RequestParam(required = false) String name,
            @RequestParam(required = false) Integer status) {
        Page<Paper> pageInfo = new Page<>(page, pageSize);
        QueryWrapper<Paper> queryWrapper = new QueryWrapper<>();
        if (StringUtils.hasText(name)) {
            queryWrapper.like("name", name);
        }
        if (status != null) {
            queryWrapper.eq("status", status);
        }
        queryWrapper.orderByDesc("created_at");
        return Result.success(paperService.page(pageInfo, queryWrapper));
    }

    @GetMapping("/{id}")
    public Result getById(@PathVariable Long id) {
        // Return detailed info
        Map<String, Object> detail = paperService.getPaperDetail(id);
        if (detail == null) {
            return Result.error("404", "试卷不存在");
        }
        return Result.success(detail);
    }

    @PostMapping
    public Result save(@RequestBody PaperDTO paperDto) {
        Paper paper = paperDto.getPaper();
        List<PaperQuestion> questions = paperDto.getQuestions();
        return paperService.createPaper(paper, questions);
    }

    @PutMapping
    public Result update(@RequestBody PaperDTO paperDto) {
        Paper paper = paperDto.getPaper();
        List<PaperQuestion> questions = paperDto.getQuestions();
        return paperService.updatePaper(paper, questions);
    }

    @DeleteMapping("/{id}")
    public Result delete(@PathVariable Long id) {
        paperService.removeById(id);
        return Result.success();
    }

    @PostMapping("/{id}/publish")
    public Result publish(@PathVariable Long id) {
        return paperService.publishPaper(id);
    }

    @PostMapping("/{id}/archive")
    public Result archive(@PathVariable Long id) {
        return paperService.archivePaper(id);
    }

    @PostMapping("/{id}/copy")
    public Result copy(@PathVariable Long id) {
        return paperService.copyPaper(id);
    }

    // DTO class for receiving paper and questions
    public static class PaperDTO {
        private Paper paper;
        private List<PaperQuestion> questions;

        public Paper getPaper() {
            return paper;
        }

        public void setPaper(Paper paper) {
            this.paper = paper;
        }

        public List<PaperQuestion> getQuestions() {
            return questions;
        }

        public void setQuestions(List<PaperQuestion> questions) {
            this.questions = questions;
        }
    }
}
