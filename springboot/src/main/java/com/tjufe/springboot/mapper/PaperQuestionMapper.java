package com.tjufe.springboot.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.tjufe.springboot.entity.PaperQuestion;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface PaperQuestionMapper extends BaseMapper<PaperQuestion> {
}
