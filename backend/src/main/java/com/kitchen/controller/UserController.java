package com.kitchen.controller;

import com.kitchen.common.Result;
import com.kitchen.entity.User;
import com.kitchen.service.UserService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import jakarta.servlet.http.HttpSession;
import java.util.Map;

/**
 * 用户 Controller：注册、登录、登出、检查登录态、修改邮箱、查看预约记录。
 */
@RestController
@RequestMapping("/api/user")
public class UserController {

    @Autowired
    private UserService userService;

    /** 注册：POST /api/user/register */
    @PostMapping("/register")
    public Result<?> register(@RequestBody Map<String, String> body) {
        String name = body.get("name");
        String password = body.get("password");
        String email = body.get("email");
        return userService.register(name, password, email);
    }

    /** 登录：POST /api/user/login */
    @PostMapping("/login")
    public Result<?> login(@RequestBody Map<String, String> body, HttpSession session) {
        String name = body.get("name");
        String password = body.get("password");
        return userService.login(name, password, session);
    }

    /** 登出：POST /api/user/logout */
    @PostMapping("/logout")
    public Result<?> logout(HttpSession session) {
        return userService.logout(session);
    }

    /** 检查登录态：GET /api/user/check-login */
    @GetMapping("/check-login")
    public Result<?> checkLogin(HttpSession session) {
        return userService.checkLogin(session);
    }

    /** 修改邮箱：POST /api/user/edit */
    @PostMapping("/edit")
    public Result<?> edit(@RequestBody Map<String, String> body, HttpSession session) {
        String email = body.get("email");
        return userService.updateEmail(email, session);
    }
}
