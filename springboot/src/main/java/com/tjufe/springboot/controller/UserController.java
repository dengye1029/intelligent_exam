package com.tjufe.springboot.controller;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.entity.User;
import com.tjufe.springboot.entity.ClassInfo;
import com.tjufe.springboot.service.ClassService;
import com.tjufe.springboot.service.UserService;
import jakarta.servlet.http.HttpSession;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDateTime;

@RestController
@RequestMapping("/api/admin/users")
public class UserController {

    @Autowired
    private UserService userService;

    @Autowired
    private ClassService classService;

    @GetMapping
    public Result list(@RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "10") Integer pageSize,
            @RequestParam(required = false) String username,
            @RequestParam(required = false) String name,
            @RequestParam(required = false) String role) {
        Page<User> pageInfo = new Page<>(page, pageSize);
        QueryWrapper<User> wrapper = new QueryWrapper<>();
        if (username != null && !username.isBlank()) {
            wrapper.like("username", username);
        }
        if (name != null && !name.isBlank()) {
            wrapper.like("name", name);
        }
        if (role != null && !role.isBlank()) {
            wrapper.eq("role", role);
        }
        wrapper.orderByDesc("created_at");
        return Result.success(userService.page(pageInfo, wrapper));
    }

    @PutMapping("/{id}")
    public Result update(@PathVariable Long id, @RequestBody User user) {
        User existingUser = userService.getById(id);
        if (existingUser == null) {
            return Result.error("404", "用户不存在");
        }

        // Check username uniqueness if changed
        if (user.getUsername() != null) {
            user.setUsername(user.getUsername().trim());
            if (!user.getUsername().equals(existingUser.getUsername())) {
                QueryWrapper<User> wrapper = new QueryWrapper<>();
                wrapper.eq("username", user.getUsername());
                if (userService.getOne(wrapper) != null) {
                    return Result.error("400", "用户名已存在");
                }
            }
        }

        if ("student".equals(user.getRole()) && user.getClassName() != null && !user.getClassName().isBlank()) {
            QueryWrapper<ClassInfo> classWrapper = new QueryWrapper<>();
            classWrapper.eq("name", user.getClassName());
            ClassInfo classInfo = classService.getOne(classWrapper);
            if (classInfo != null) {
                user.setClassId(classInfo.getId());
            }
        } else if ("student".equals(user.getRole())) {
            user.setClassId(null);
        }

        user.setId(id);
        user.setUpdatedAt(LocalDateTime.now());
        userService.updateById(user);
        return Result.success();
    }

    @DeleteMapping("/{id}")
    public Result delete(@PathVariable Long id) {
        userService.removeById(id);
        return Result.success();
    }
}
