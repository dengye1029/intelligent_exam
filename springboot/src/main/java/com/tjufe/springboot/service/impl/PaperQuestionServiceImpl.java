package com.tjufe.springboot.service.impl;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.tjufe.springboot.entity.PaperQuestion;
import com.tjufe.springboot.mapper.PaperQuestionMapper;
import com.tjufe.springboot.service.PaperQuestionService;
import org.springframework.stereotype.Service;

@Service
public class PaperQuestionServiceImpl extends ServiceImpl<PaperQuestionMapper, PaperQuestion>
                implements PaperQuestionService {
}
