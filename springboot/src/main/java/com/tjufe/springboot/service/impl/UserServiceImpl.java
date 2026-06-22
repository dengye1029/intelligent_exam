package com.tjufe.springboot.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.dto.LoginDto;
import com.tjufe.springboot.entity.User;
import com.tjufe.springboot.mapper.UserMapper;
import com.tjufe.springboot.service.UserService;
import org.springframework.stereotype.Service;

import jakarta.servlet.http.HttpSession;

import java.time.LocalDateTime;

@Service
public class UserServiceImpl extends ServiceImpl<UserMapper, User> implements UserService {

    @Override
    public Result login(LoginDto loginDto, HttpSession session) {
        QueryWrapper<User> queryWrapper = new QueryWrapper<>();
        queryWrapper.eq("username", loginDto.getUsername());
        User user = baseMapper.selectOne(queryWrapper);

        if (user == null) {
            return Result.error("401", "用户不存在");
        }

        if (!user.getPassword().equals(loginDto.getPassword())) {
            return Result.error("401", "密码错误");
        }

        user.setLastLoginAt(LocalDateTime.now());
        updateById(user);

        session.setAttribute("userId", user.getId());
        session.setAttribute("username", user.getUsername());
        session.setAttribute("role", user.getRole());

        user.setPassword(null);
        return Result.success(user);
    }

    @Override
    public Result register(User user) {
        if (user.getUsername() == null || user.getPassword() == null || user.getName() == null
                || user.getRole() == null) {
            return Result.error("400", "参数不完整");
        }

        if ("admin".equals(user.getRole())) {
            return Result.error("403", "管理员账号无法注册");
        }

        if (!"student".equals(user.getRole()) && !"teacher".equals(user.getRole())) {
            return Result.error("400", "角色无效");
        }

        QueryWrapper<User> queryWrapper = new QueryWrapper<>();
        queryWrapper.eq("username", user.getUsername());
        if (baseMapper.selectCount(queryWrapper) > 0) {
            return Result.error("400", "账号已存在");
        }

        // In a real app, encrypt password here
        save(user);
        user.setPassword(null);
        return Result.success(user);
    }

    @Override
    public Result logout(HttpSession session) {
        session.invalidate();
        return Result.success();
    }

    @Override
    public Result me(HttpSession session) {
        Object userId = session.getAttribute("userId");
        if (userId == null) {
            return Result.error("401", "未登录");
        }
        User user = getById((Long) userId);
        if (user == null) {
            session.invalidate();
            return Result.error("401", "未登录");
        }
        user.setPassword(null);
        return Result.success(user);
    }
}
