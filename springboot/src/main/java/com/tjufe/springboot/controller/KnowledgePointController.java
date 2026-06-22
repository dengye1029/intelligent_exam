package com.tjufe.springboot.controller;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.entity.KnowledgePoint;
import com.tjufe.springboot.service.KnowledgePointService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/knowledge-points")
public class KnowledgePointController {

    @Autowired
    private KnowledgePointService knowledgePointService;

    @GetMapping
    public Result list(@RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer pageSize) {
        Page<KnowledgePoint> pageInfo = new Page<>(page, pageSize);
        return Result.success(knowledgePointService.page(pageInfo));
    }

    @GetMapping("/all")
    public Result listAll() {
        return Result.success(knowledgePointService.list());
    }

    @PostMapping
    public Result save(@RequestBody KnowledgePoint knowledgePoint) {
        knowledgePointService.save(knowledgePoint);
        return Result.success();
    }

    @PutMapping
    public Result update(@RequestBody KnowledgePoint knowledgePoint) {
        knowledgePointService.updateById(knowledgePoint);
        return Result.success();
    }

    @DeleteMapping("/{id}")
    public Result delete(@PathVariable Long id) {
        knowledgePointService.removeById(id);
        return Result.success();
    }
}
