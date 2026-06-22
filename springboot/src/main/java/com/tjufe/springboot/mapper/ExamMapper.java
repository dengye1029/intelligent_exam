package com.tjufe.springboot.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.tjufe.springboot.entity.Exam;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface ExamMapper extends BaseMapper<Exam> {
}
