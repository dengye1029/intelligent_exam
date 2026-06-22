package com.tjufe.springboot.controller;

import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.entity.ClassInfo;
import com.tjufe.springboot.entity.User;
import com.tjufe.springboot.service.ClassService;
import com.tjufe.springboot.service.UserService;
import jakarta.servlet.http.HttpSession;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDate;
import java.util.HashMap;
import java.util.Map;

@RestController
@RequestMapping("/api/class")
public class ClassOverviewController {

    @Autowired
    private UserService userService;

    @Autowired
    private ClassService classService;

    @GetMapping("/overview")
    public Result overview(HttpSession session) {
        Object userId = session.getAttribute("userId");
        Object roleObj = session.getAttribute("role");
        if (userId == null) {
            return Result.error("401", "未登录");
        }
        String role = (String) roleObj;
        if (!"student".equals(role)) {
            return Result.error("403", "仅学生可访问");
        }

        User user = userService.getById(((Number) userId).longValue());
        if (user == null || user.getClassId() == null) {
            return Result.success(null);
        }

        ClassInfo classInfo = classService.getById(user.getClassId());
        if (classInfo == null) {
            return Result.success(null);
        }

        User teacher = classInfo.getCreatorId() == null ? null : userService.getById(classInfo.getCreatorId());

        Map<String, Object> data = new HashMap<>();
        data.put("classId", classInfo.getId());
        data.put("className", classInfo.getName());
        data.put("term", currentTerm());
        data.put("headTeacherName",
                teacher == null ? "-" : (teacher.getName() == null ? teacher.getUsername() : teacher.getName()));
        return Result.success(data);
    }

    private String currentTerm() {
        LocalDate now = LocalDate.now();
        int year = now.getYear();
        int month = now.getMonthValue();
        if (month >= 2 && month <= 7) {
            return year + "春季学期";
        }
        return year + "秋季学期";
    }
}
