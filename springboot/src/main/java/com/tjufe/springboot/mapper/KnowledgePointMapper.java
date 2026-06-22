package com.tjufe.springboot.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.tjufe.springboot.entity.KnowledgePoint;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface KnowledgePointMapper extends BaseMapper<KnowledgePoint> {
}
