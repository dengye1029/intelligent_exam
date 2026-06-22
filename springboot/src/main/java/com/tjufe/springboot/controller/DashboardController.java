package com.tjufe.springboot.controller;

import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.service.DashboardService;
import jakarta.servlet.http.HttpSession;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Collections;
import java.util.Map;

@RestController
@RequestMapping("/api/dashboard")
public class DashboardController {

    @Autowired
    private DashboardService dashboardService;

    @GetMapping("/stats")
    public Result<?> getStats(HttpSession session) {
        Object userIdObj = session.getAttribute("userId");
        if (userIdObj == null) {
            return Result.error("401", "未登录");
        }
        Long userId = ((Number) userIdObj).longValue();

        Map<String, Object> stats = dashboardService.getStats(userId);
        return Result.success(stats);
    }
}
