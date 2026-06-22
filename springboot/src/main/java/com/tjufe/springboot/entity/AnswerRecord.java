package com.tjufe.springboot.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

@Data
@TableName("answer_record")
public class AnswerRecord {
    @TableId(type = IdType.AUTO)
    private Long id;
    private Long recordId;
    private String recordType; // EXAM or PRACTICE
    private Long questionId;
    private String userAnswer;
    private Integer isCorrect;
    private Integer score;
}
