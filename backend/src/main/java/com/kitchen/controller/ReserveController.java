package com.kitchen.controller;

import com.kitchen.common.Result;
import com.kitchen.entity.User;
import com.kitchen.service.ReserveService;
import com.kitchen.service.UserService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import jakarta.servlet.http.HttpSession;
import java.util.Map;

/**
 * 预约订单 Controller：查看预约记录、付款、取消预约。
 */
@RestController
@RequestMapping("/api/reserve")
public class ReserveController {

    @Autowired
    private ReserveService reserveService;
    @Autowired
    private UserService userService;

    /** 查看当前用户的预约记录：GET /api/user/reserves */
    @GetMapping("/list")
    public Result<?> list(HttpSession session) {
        User user = userService.getCurrentUser(session);
        if (user == null) {
            return Result.fail("请先登录");
        }
        return reserveService.getUserReserves(user);
    }

    /** 付款：POST /api/reserve/pay  请求体：{"rid": 123} */
    @PostMapping("/pay")
    public Result<?> pay(@RequestBody Map<String, Object> body, HttpSession session) {
        User user = userService.getCurrentUser(session);
        Integer rid = toInt(body.get("rid"));
        return reserveService.payReserve(rid, user);
    }

    /** 取消预约：POST /api/reserve/cancel  请求体：{"rid": 123} */
    @PostMapping("/cancel")
    public Result<?> cancel(@RequestBody Map<String, Object> body, HttpSession session) {
        User user = userService.getCurrentUser(session);
        Integer rid = toInt(body.get("rid"));
        return reserveService.cancelReserve(rid, user);
    }

    private Integer toInt(Object obj) {
        if (obj == null) return null;
        if (obj instanceof Integer) return (Integer) obj;
        try {
            return Integer.parseInt(obj.toString());
        } catch (NumberFormatException e) {
            return null;
        }
    }
}
