package com.tjufe.springboot.service.impl;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.tjufe.springboot.entity.AnswerRecord;
import com.tjufe.springboot.mapper.AnswerRecordMapper;
import com.tjufe.springboot.service.AnswerRecordService;
import org.springframework.stereotype.Service;

@Service
public class AnswerRecordServiceImpl extends ServiceImpl<AnswerRecordMapper, AnswerRecord>
                implements AnswerRecordService {
}
