package com.tjufe.springboot.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.tjufe.springboot.entity.Question;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface QuestionMapper extends BaseMapper<Question> {
}
