package com.tjufe.springboot.service;

import com.baomidou.mybatisplus.extension.service.IService;
import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.entity.ClassInfo;

public interface ClassService extends IService<ClassInfo> {
    Result createClass(String name, Long userId);

    Result joinClass(String code, Long userId, String role);

    Result quitClass(Long userId, String role, Long classId); // classId needed for teacher quitting co-management

    Result getClassDetail(Long classId, Long userId, Integer page, Integer pageSize, String name, String sortBy,
            String sortOrder);

    Result getStudentExamRecords(Long classId, Long studentId, Long operatorId, Integer page, Integer pageSize);

    Result getMyClasses(Long userId, String role, Integer page, Integer pageSize, String name);

    Result getStudentClass(Long userId);
}
