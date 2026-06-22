package com.tjufe.springboot.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("paper_log")
public class PaperLog {
    @TableId(type = IdType.AUTO)
    private Long id;
    private Long paperId;
    private Long operatorId;
    private String operation;
    private String details;
    private LocalDateTime createdAt;
}
