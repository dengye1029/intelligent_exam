package com.tjufe.springboot.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.entity.ClassInfo;
import com.tjufe.springboot.entity.ClassTeacher;
import com.tjufe.springboot.entity.Exam;
import com.tjufe.springboot.entity.ExamRecord;
import com.tjufe.springboot.entity.Practice;
import com.tjufe.springboot.entity.User;
import com.tjufe.springboot.mapper.ClassInfoMapper;
import com.tjufe.springboot.mapper.ClassTeacherMapper;
import com.tjufe.springboot.mapper.UserMapper;
import com.tjufe.springboot.service.ClassService;
import com.tjufe.springboot.service.ExamRecordService;
import com.tjufe.springboot.service.ExamService;
import com.tjufe.springboot.service.PracticeService;
import com.tjufe.springboot.service.UserService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.LocalDateTime;
import java.util.*;

@Service
public class ClassServiceImpl extends ServiceImpl<ClassInfoMapper, ClassInfo> implements ClassService {

    @Autowired
    private ClassTeacherMapper classTeacherMapper;

    @Autowired
    private UserService userService;

    @Autowired
    private UserMapper userMapper;

    @Autowired
    private ExamRecordService examRecordService;

    @Autowired
    private PracticeService practiceService;

    @Autowired
    private ExamService examService;

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Result createClass(String name, Long userId) {
        if (!StringUtils.hasText(name)) {
            return Result.error("400", "班级名称不能为空");
        }

        // Generate unique code
        String code = generateUniqueCode();

        ClassInfo classInfo = new ClassInfo();
        classInfo.setName(name);
        classInfo.setCode(code);
        classInfo.setCreatorId(userId);
        classInfo.setStudentCount(0);
        classInfo.setCreatedAt(LocalDateTime.now());
        classInfo.setUpdatedAt(LocalDateTime.now());

        save(classInfo);

        return Result.success(classInfo);
    }

    private String generateUniqueCode() {
        String chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
        Random random = new Random();
        String code;
        while (true) {
            StringBuilder sb = new StringBuilder();
            for (int i = 0; i < 5; i++) {
                sb.append(chars.charAt(random.nextInt(chars.length())));
            }
            code = sb.toString();
            QueryWrapper<ClassInfo> queryWrapper = new QueryWrapper<>();
            queryWrapper.eq("code", code);
            if (count(queryWrapper) == 0) {
                break;
            }
        }
        return code;
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Result joinClass(String code, Long userId, String role) {
        QueryWrapper<ClassInfo> queryWrapper = new QueryWrapper<>();
        queryWrapper.eq("code", code);
        ClassInfo classInfo = getOne(queryWrapper);
        if (classInfo == null) {
            return Result.error("404", "班级码无效");
        }

        if ("student".equals(role)) {
            User user = userService.getById(userId);
            if (user.getClassId() != null) {
                return Result.error("400", "您已加入其他班级，请先退出");
            }
            user.setClassId(classInfo.getId());
            user.setClassName(classInfo.getName());
            userService.updateById(user);

            // Update student count
            classInfo.setStudentCount(classInfo.getStudentCount() + 1);
            updateById(classInfo);

        } else if ("teacher".equals(role) || "admin".equals(role)) {
            if (classInfo.getCreatorId().equals(userId)) {
                return Result.error("400", "您是该班级的创建者");
            }

            QueryWrapper<ClassTeacher> ctWrapper = new QueryWrapper<>();
            ctWrapper.eq("class_id", classInfo.getId()).eq("teacher_id", userId);
            if (classTeacherMapper.selectCount(ctWrapper) > 0) {
                return Result.error("400", "您已是该班级的协管教师");
            }

            ClassTeacher ct = new ClassTeacher();
            ct.setClassId(classInfo.getId());
            ct.setTeacherId(userId);
            ct.setRole(2); // Co-manager
            ct.setCreatedAt(LocalDateTime.now());
            classTeacherMapper.insert(ct);
        }

        return Result.success();
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public Result quitClass(Long userId, String role, Long classId) {
        if ("student".equals(role)) {
            User user = userService.getById(userId);
            if (user.getClassId() == null) {
                return Result.error("400", "您尚未加入任何班级");
            }
            Long currentClassId = user.getClassId();

            user.setClassId(null);
            user.setClassName(null);
            userService.updateById(user);

            // Decrement student count
            ClassInfo classInfo = getById(currentClassId);
            if (classInfo != null) {
                classInfo.setStudentCount(Math.max(0, classInfo.getStudentCount() - 1));
                updateById(classInfo);
            }
        } else {
            // Teacher quit co-management
            if (classId == null) {
                return Result.error("400", "缺少班级ID");
            }
            QueryWrapper<ClassTeacher> ctWrapper = new QueryWrapper<>();
            ctWrapper.eq("class_id", classId).eq("teacher_id", userId);
            classTeacherMapper.delete(ctWrapper);
        }
        return Result.success();
    }

    @Override
    public Result getMyClasses(Long userId, String role, Integer page, Integer pageSize, String name) {
        if ("student".equals(role)) {
            return getStudentClass(userId);
        }

        // For Teacher
        // 1. Get Created Classes
        QueryWrapper<ClassInfo> createdWrapper = new QueryWrapper<>();
        createdWrapper.eq("creator_id", userId);
        if (StringUtils.hasText(name)) {
            createdWrapper.like("name", name);
        }
        List<ClassInfo> createdClasses = list(createdWrapper);

        // 2. Get Co-managed Classes
        QueryWrapper<ClassTeacher> ctWrapper = new QueryWrapper<>();
        ctWrapper.eq("teacher_id", userId);
        List<ClassTeacher> relations = classTeacherMapper.selectList(ctWrapper);
        List<Long> coManagedIds = new ArrayList<>();
        for (ClassTeacher ct : relations) {
            coManagedIds.add(ct.getClassId());
        }

        List<ClassInfo> coManagedClasses = new ArrayList<>();
        if (!coManagedIds.isEmpty()) {
            QueryWrapper<ClassInfo> coWrapper = new QueryWrapper<>();
            coWrapper.in("id", coManagedIds);
            if (StringUtils.hasText(name)) {
                coWrapper.like("name", name);
            }
            coManagedClasses = list(coWrapper);
        }

        // Combine
        List<Map<String, Object>> resultList = new ArrayList<>();
        for (ClassInfo c : createdClasses) {
            Map<String, Object> map = new HashMap<>();
            map.put("id", c.getId());
            map.put("name", c.getName());
            map.put("code", c.getCode());
            map.put("studentCount", c.getStudentCount());
            map.put("createdAt", c.getCreatedAt());
            map.put("role", "owner"); // Owner
            resultList.add(map);
        }
        for (ClassInfo c : coManagedClasses) {
            Map<String, Object> map = new HashMap<>();
            map.put("id", c.getId());
            map.put("name", c.getName());
            map.put("code", c.getCode());
            map.put("studentCount", c.getStudentCount());
            map.put("createdAt", c.getCreatedAt());
            map.put("role", "co-manager"); // Co-manager
            resultList.add(map);
        }

        // Pagination manually
        int total = resultList.size();
        int fromIndex = (page - 1) * pageSize;
        if (fromIndex >= total) {
            Map<String, Object> emptyPage = new HashMap<>();
            emptyPage.put("records", Collections.emptyList());
            emptyPage.put("total", total);
            emptyPage.put("current", page);
            emptyPage.put("size", pageSize);
            return Result.success(emptyPage);
        }
        int toIndex = Math.min(fromIndex + pageSize, total);
        List<Map<String, Object>> pageContent = resultList.subList(fromIndex, toIndex);

        Map<String, Object> pageResult = new HashMap<>();
        pageResult.put("records", pageContent);
        pageResult.put("total", total);
        pageResult.put("current", page);
        pageResult.put("size", pageSize);
        return Result.success(pageResult);
    }

    @Override
    public Result getStudentClass(Long userId) {
        User user = userService.getById(userId);
        if (user.getClassId() == null) {
            return Result.success(null);
        }
        ClassInfo classInfo = getById(user.getClassId());
        if (classInfo == null) {
            user.setClassId(null);
            userService.updateById(user);
            return Result.success(null);
        }

        Map<String, Object> map = new HashMap<>();
        map.put("id", classInfo.getId());
        map.put("name", classInfo.getName());
        map.put("code", classInfo.getCode());
        map.put("studentCount", classInfo.getStudentCount());

        User creator = userService.getById(classInfo.getCreatorId());
        map.put("teacherName", creator != null ? creator.getName() : "Unknown");

        return Result.success(map);
    }

    @Override
    public Result getClassDetail(Long classId, Long userId, Integer page, Integer pageSize, String name, String sortBy,
            String sortOrder) {
        ClassInfo classInfo = getById(classId);
        if (classInfo == null) {
            return Result.error("404", "班级不存在");
        }

        boolean hasAccess = false;
        if (classInfo.getCreatorId().equals(userId)) {
            hasAccess = true;
        } else {
            QueryWrapper<ClassTeacher> ctWrapper = new QueryWrapper<>();
            ctWrapper.eq("class_id", classId).eq("teacher_id", userId);
            if (classTeacherMapper.selectCount(ctWrapper) > 0) {
                hasAccess = true;
            }
        }

        if (!hasAccess) {
            User u = userService.getById(userId);
            if (!"admin".equals(u.getRole())) {
                return Result.error("403", "无权查看该班级");
            }
        }

        QueryWrapper<User> userWrapper = new QueryWrapper<>();
        userWrapper.eq("class_id", classId);
        if (StringUtils.hasText(name)) {
            userWrapper.like("name", name);
        }

        Page<User> pageParam = new Page<>(page, pageSize);
        Page<User> userPage = userMapper.selectPage(pageParam, userWrapper);

        Set<Long> studentIds = new HashSet<>();
        for (User u : userPage.getRecords()) {
            studentIds.add(u.getId());
        }

        Map<Long, Double> avgScoreMap = new HashMap<>();
        if (!studentIds.isEmpty()) {
            QueryWrapper<ExamRecord> examRecordWrapper = new QueryWrapper<>();
            examRecordWrapper.in("user_id", studentIds).eq("status", 2);
            List<ExamRecord> examRecords = examRecordService.list(examRecordWrapper);
            Map<Long, List<ExamRecord>> examByUser = examRecords.stream().collect(java.util.stream.Collectors.groupingBy(ExamRecord::getUserId));
            for (Long sid : studentIds) {
                List<ExamRecord> list = examByUser.getOrDefault(sid, Collections.emptyList());
                double avg = list.stream().mapToInt(r -> r.getTotalScore() == null ? 0 : r.getTotalScore()).average().orElse(0);
                avgScoreMap.put(sid, avg);
            }
        }

        Map<Long, String> practiceRateMap = new HashMap<>();
        if (!studentIds.isEmpty()) {
            QueryWrapper<Practice> practiceWrapper = new QueryWrapper<>();
            practiceWrapper.in("user_id", studentIds);
            List<Practice> practices = practiceService.list(practiceWrapper);

            Map<Long, Long> totalPracticeCount = new HashMap<>();
            Map<Long, Long> completedPracticeCount = new HashMap<>();
            for (Practice p : practices) {
                totalPracticeCount.merge(p.getUserId(), 1L, Long::sum);
                if (p.getFinishedAt() != null) {
                    completedPracticeCount.merge(p.getUserId(), 1L, Long::sum);
                }
            }

            for (Long sid : studentIds) {
                long totalP = totalPracticeCount.getOrDefault(sid, 0L);
                long completedP = completedPracticeCount.getOrDefault(sid, 0L);
                double rate = totalP == 0 ? 0 : (double) completedP / totalP * 100;
                practiceRateMap.put(sid, String.format("%.1f%%", rate));
            }
        }

        List<Map<String, Object>> studentList = new ArrayList<>();
        for (User u : userPage.getRecords()) {
            Map<String, Object> map = new HashMap<>();
            map.put("id", u.getId());
            map.put("name", u.getName());
            map.put("username", u.getUsername());
            map.put("phone", u.getPhone());
            map.put("avgScore", String.format("%.2f", avgScoreMap.getOrDefault(u.getId(), 0D)));
            map.put("practiceRate", practiceRateMap.getOrDefault(u.getId(), "0.0%"));
            studentList.add(map);
        }

        Map<String, Object> result = new HashMap<>();
        result.put("classInfo", classInfo);

        Map<String, Object> pageResult = new HashMap<>();
        pageResult.put("records", studentList);
        pageResult.put("total", userPage.getTotal());
        pageResult.put("current", userPage.getCurrent());
        pageResult.put("size", userPage.getSize());

        result.put("students", pageResult);

        return Result.success(result);
    }

    @Override
    public Result getStudentExamRecords(Long classId, Long studentId, Long operatorId, Integer page, Integer pageSize) {
        ClassInfo classInfo = getById(classId);
        if (classInfo == null) {
            return Result.error("404", "班级不存在");
        }

        boolean hasAccess = false;
        if (classInfo.getCreatorId().equals(operatorId)) {
            hasAccess = true;
        } else {
            QueryWrapper<ClassTeacher> ctWrapper = new QueryWrapper<>();
            ctWrapper.eq("class_id", classId).eq("teacher_id", operatorId);
            if (classTeacherMapper.selectCount(ctWrapper) > 0) {
                hasAccess = true;
            }
        }
        if (!hasAccess) {
            User u = userService.getById(operatorId);
            if (u == null || !"admin".equals(u.getRole())) {
                return Result.error("403", "无权查看该班级学生考试详情");
            }
        }

        User student = userService.getById(studentId);
        if (student == null || student.getClassId() == null || !student.getClassId().equals(classId)) {
            return Result.error("404", "学生不在该班级");
        }

        Page<ExamRecord> pageParam = new Page<>(page, pageSize);
        QueryWrapper<ExamRecord> wrapper = new QueryWrapper<>();
        wrapper.eq("user_id", studentId).orderByDesc("submit_time");
        Page<ExamRecord> recordPage = examRecordService.page(pageParam, wrapper);

        Set<Long> examIds = new HashSet<>();
        for (ExamRecord record : recordPage.getRecords()) {
            if (record.getExamId() != null) {
                examIds.add(record.getExamId());
            }
        }
        Map<Long, Exam> examMap = new HashMap<>();
        if (!examIds.isEmpty()) {
            List<Exam> exams = examService.listByIds(examIds);
            for (Exam exam : exams) {
                examMap.put(exam.getId(), exam);
            }
        }

        List<Map<String, Object>> records = new ArrayList<>();
        for (ExamRecord record : recordPage.getRecords()) {
            Map<String, Object> item = new HashMap<>();
            Exam exam = examMap.get(record.getExamId());
            item.put("recordId", record.getId());
            item.put("examId", record.getExamId());
            item.put("examName", exam == null ? "-" : exam.getName());
            item.put("examTime", record.getSubmitTime());
            item.put("score", record.getTotalScore());
            item.put("rank", calculateExamRank(record.getExamId(), classId, studentId));
            records.add(item);
        }

        Map<String, Object> pageResult = new HashMap<>();
        pageResult.put("records", records);
        pageResult.put("total", recordPage.getTotal());
        pageResult.put("current", recordPage.getCurrent());
        pageResult.put("size", recordPage.getSize());
        return Result.success(pageResult);
    }

    private Integer calculateExamRank(Long examId, Long classId, Long studentId) {
        if (examId == null) {
            return null;
        }

        QueryWrapper<User> studentWrapper = new QueryWrapper<>();
        studentWrapper.eq("class_id", classId).eq("role", "student");
        List<User> classStudents = userService.list(studentWrapper);
        if (classStudents.isEmpty()) {
            return null;
        }

        Set<Long> ids = new HashSet<>();
        for (User student : classStudents) {
            ids.add(student.getId());
        }

        QueryWrapper<ExamRecord> recordWrapper = new QueryWrapper<>();
        recordWrapper.eq("exam_id", examId).in("user_id", ids).eq("status", 2);
        List<ExamRecord> records = examRecordService.list(recordWrapper);
        if (records.isEmpty()) {
            return null;
        }

        records.sort((a, b) -> Integer.compare(
                b.getTotalScore() == null ? 0 : b.getTotalScore(),
                a.getTotalScore() == null ? 0 : a.getTotalScore()));

        int rank = 0;
        int lastScore = Integer.MIN_VALUE;
        int lastRank = 0;
        for (ExamRecord record : records) {
            rank++;
            int score = record.getTotalScore() == null ? 0 : record.getTotalScore();
            if (score != lastScore) {
                lastRank = rank;
                lastScore = score;
            }
            if (Objects.equals(record.getUserId(), studentId)) {
                return lastRank;
            }
        }
        return null;
    }
}
