package com.tjufe.springboot.controller;

import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.entity.User;
import com.tjufe.springboot.service.UserService;
import jakarta.servlet.http.HttpSession;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/auth")
public class AuthController {

    @Autowired
    private UserService userService;

    @PostMapping("/login")
    public Result login(@RequestBody com.tjufe.springboot.dto.LoginDto loginDto, HttpSession session) {
        return userService.login(loginDto, session);
    }

    @PostMapping("/register")
    public Result register(@RequestBody User user) {
        return userService.register(user);
    }

    @PostMapping("/logout")
    public Result logout(HttpSession session) {
        return userService.logout(session);
    }

    @GetMapping("/me")
    public Result me(HttpSession session) {
        return userService.me(session);
    }

    @PutMapping("/me")
    public Result updateMe(@RequestBody User payload, HttpSession session) {
        Object userId = session.getAttribute("userId");
        if (userId == null) {
            return Result.error("401", "未登录");
        }

        User user = userService.getById((Long) userId);
        if (user == null) {
            session.invalidate();
            return Result.error("401", "未登录");
        }

        user.setNickname(payload.getNickname());
        user.setAvatar(payload.getAvatar());
        user.setPhone(payload.getPhone());
        user.setEmail(payload.getEmail());
        user.setClassName(payload.getClassName());

        userService.updateById(user);
        user.setPassword(null);
        return Result.success(user);
    }

    @PostMapping("/password")
    public Result changePassword(@RequestBody ChangePasswordDto payload, HttpSession session) {
        Object userId = session.getAttribute("userId");
        if (userId == null) {
            return Result.error("401", "未登录");
        }
        if (payload.oldPassword() == null || payload.newPassword() == null) {
            return Result.error("400", "参数不完整");
        }

        User user = userService.getById((Long) userId);
        if (user == null) {
            session.invalidate();
            return Result.error("401", "未登录");
        }

        String oldPassword = payload.oldPassword();
        String newPassword = payload.newPassword();

        if (!user.getPassword().equals(oldPassword)) {
            return Result.error("400", "原密码不正确");
        }
        if (newPassword.isBlank()) {
            return Result.error("400", "新密码不能为空");
        }

        user.setPassword(newPassword);
        userService.updateById(user);
        return Result.success();
    }

    public record ChangePasswordDto(String oldPassword, String newPassword) {
    }
}
