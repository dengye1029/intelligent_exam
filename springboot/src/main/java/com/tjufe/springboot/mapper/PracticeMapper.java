package com.tjufe.springboot.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.tjufe.springboot.entity.Practice;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface PracticeMapper extends BaseMapper<Practice> {
}
