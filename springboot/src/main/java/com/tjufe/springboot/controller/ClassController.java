package com.tjufe.springboot.controller;

import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.service.ClassService;
import jakarta.servlet.http.HttpSession;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/classes")
public class ClassController {

    @Autowired
    private ClassService classService;

    @PostMapping
    public Result create(@RequestBody Map<String, String> payload, HttpSession session) {
        Object userId = session.getAttribute("userId");
        if (userId == null)
            return Result.error("401", "未登录");

        return classService.createClass(payload.get("name"), ((Number) userId).longValue());
    }

    @GetMapping("/all")
    public Result all() {
        return Result.success(classService.list());
    }

    @PostMapping("/join")
    public Result join(@RequestBody Map<String, String> payload, HttpSession session) {
        Object userId = session.getAttribute("userId");
        Object role = session.getAttribute("role");
        if (userId == null)
            return Result.error("401", "未登录");

        return classService.joinClass(payload.get("code"), ((Number) userId).longValue(), (String) role);
    }

    @PostMapping("/quit")
    public Result quit(@RequestBody Map<String, Object> payload, HttpSession session) {
        Object userId = session.getAttribute("userId");
        Object role = session.getAttribute("role");
        if (userId == null)
            return Result.error("401", "未登录");

        Long classId = null;
        if (payload.get("classId") != null) {
            classId = Long.valueOf(payload.get("classId").toString());
        }

        return classService.quitClass(((Number) userId).longValue(), (String) role, classId);
    }

    @GetMapping("/my")
    public Result myClasses(HttpSession session,
            @RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer pageSize,
            @RequestParam(required = false) String name) {
        Object userId = session.getAttribute("userId");
        Object role = session.getAttribute("role");
        if (userId == null)
            return Result.error("401", "未登录");

        return classService.getMyClasses(((Number) userId).longValue(), (String) role, page, pageSize, name);
    }

    @GetMapping("/{id}")
    public Result detail(@PathVariable Long id, HttpSession session,
            @RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer pageSize,
            @RequestParam(required = false) String name,
            @RequestParam(required = false) String sortBy,
            @RequestParam(required = false) String sortOrder) {
        Object userId = session.getAttribute("userId");
        if (userId == null)
            return Result.error("401", "未登录");

        return classService.getClassDetail(id, ((Number) userId).longValue(), page, pageSize, name, sortBy, sortOrder);
    }

    @GetMapping("/{id}/students/{studentId}/exam-records")
    public Result studentExamRecords(@PathVariable Long id,
            @PathVariable Long studentId,
            HttpSession session,
            @RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer pageSize) {
        Object userId = session.getAttribute("userId");
        if (userId == null) {
            return Result.error("401", "未登录");
        }
        return classService.getStudentExamRecords(id, studentId, ((Number) userId).longValue(), page, pageSize);
    }
}
