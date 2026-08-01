package com.kitchen.service;

import com.kitchen.entity.User;
import com.kitchen.mapper.UserMapper;
import com.kitchen.common.Result;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

/**
 * 用户服务层：处理注册、登录、登出、修改邮箱等业务逻辑。
 *
 * 小白讲解：Service 层是"干活的"，Controller 层是"接电话的"。
 * Controller 接到请求后，调用 Service 来处理具体业务。
 */
@Service
public class UserService {

    @Autowired
    private UserMapper userMapper;

    /**
     * 注册：检查用户名是否已存在，不存在则创建。
     * 注册后不自动登录，需要用户手动登录（安全规范）。
     */
    public Result<?> register(String name, String password, String email) {
        // 1. 参数校验
        if (name == null || name.trim().isEmpty() || password == null || password.isEmpty()) {
            return Result.fail("用户名和密码不能为空");
        }
        // 2. 检查用户名是否已存在
        if (userMapper.countByName(name) > 0) {
            return Result.fail("用户名已经被使用");
        }
        // 3. 创建用户
        User user = new User();
        user.setName(name);
        user.setPassword(password);
        user.setEmail(email);
        userMapper.insert(user);
        return Result.success("注册成功，请登录");
    }

    /**
     * 登录：验证用户名和密码，成功后把 user 存入 session。
     */
    public Result<?> login(String name, String password, jakarta.servlet.http.HttpSession session) {
        if (name == null || name.trim().isEmpty() || password == null || password.isEmpty()) {
            return Result.fail("用户名和密码不能为空");
        }
        User user = userMapper.findByNameAndPassword(name, password);
        if (user == null) {
            return Result.fail("账号密码错误");
        }
        // 登录成功，把用户信息存入 session（密码清空，不返回给前端）
        user.setPassword(null);
        session.setAttribute("user", user);
        return Result.success("登录成功", user);
    }

    /** 登出：清除 session 里的用户信息 */
    public Result<?> logout(jakarta.servlet.http.HttpSession session) {
        session.removeAttribute("user");
        return Result.success("已退出登录");
    }

    /** 检查登录态：返回当前是否已登录 + 用户信息 */
    public Result<?> checkLogin(jakarta.servlet.http.HttpSession session) {
        User user = (User) session.getAttribute("user");
        if (user != null) {
            return Result.success("已登录", user);
        }
        return Result.fail("未登录");
    }

    /** 修改邮箱：校验邮箱格式后更新 */
    public Result<?> updateEmail(String email, jakarta.servlet.http.HttpSession session) {
        User user = (User) session.getAttribute("user");
        if (user == null) {
            return Result.fail("请先登录");
        }
        if (email == null || email.isEmpty() || !email.contains("@") || !email.contains(".")) {
            return Result.fail("邮箱格式不正确");
        }
        user.setEmail(email);
        userMapper.updateById(user);
        // session 里的 user 同步更新
        session.setAttribute("user", user);
        return Result.success("邮箱修改成功", user);
    }

    /** 从 session 获取当前登录用户（没登录返回 null） */
    public User getCurrentUser(jakarta.servlet.http.HttpSession session) {
        return (User) session.getAttribute("user");
    }
}
