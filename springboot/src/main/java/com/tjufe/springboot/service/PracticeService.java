package com.tjufe.springboot.service;

import com.baomidou.mybatisplus.extension.service.IService;
import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.entity.Practice;

import java.util.List;
import java.util.Map;

public interface PracticeService extends IService<Practice> {
    Result<Map<String, Object>> createPractice(Long userId, String mode, List<Long> knowledgePointIds,
            Boolean onlyUnmastered);
}
