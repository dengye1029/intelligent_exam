package com.tjufe.springboot.service;

import com.baomidou.mybatisplus.extension.service.IService;
import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.dto.LoginDto;
import com.tjufe.springboot.entity.User;
import jakarta.servlet.http.HttpSession;

public interface UserService extends IService<User> {
    Result login(LoginDto loginDto, HttpSession session);

    Result register(User user);

    Result logout(HttpSession session);

    Result me(HttpSession session);
}
