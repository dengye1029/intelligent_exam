package com.tjufe.springboot.service.impl;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.tjufe.springboot.entity.KnowledgePoint;
import com.tjufe.springboot.mapper.KnowledgePointMapper;
import com.tjufe.springboot.service.KnowledgePointService;
import org.springframework.stereotype.Service;

@Service
public class KnowledgePointServiceImpl extends ServiceImpl<KnowledgePointMapper, KnowledgePoint>
        implements KnowledgePointService {
}
