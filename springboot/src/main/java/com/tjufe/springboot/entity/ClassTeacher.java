package com.tjufe.springboot.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("class_teacher")
public class ClassTeacher {
    @TableId(type = IdType.AUTO)
    private Long id;
    private Long classId;
    private Long teacherId;
    private Integer role; // 1: Owner, 2: Co-manager
    private LocalDateTime createdAt;
}
