package com.tjufe.springboot.service;

import java.util.Map;

public interface DashboardService {
    Map<String, Object> getStats(Long userId);
}
