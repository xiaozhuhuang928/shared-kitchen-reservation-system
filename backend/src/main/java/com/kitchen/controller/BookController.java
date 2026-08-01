package com.kitchen.controller;

import com.kitchen.common.Result;
import com.kitchen.entity.User;
import com.kitchen.service.BookService;
import com.kitchen.service.UserService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import jakarta.servlet.http.HttpSession;
import java.util.List;
import java.util.Map;

/**
 * 预约 Controller：获取预约页面数据、提交预约。
 */
@RestController
@RequestMapping("/api/book")
public class BookController {

    @Autowired
    private BookService bookService;
    @Autowired
    private UserService userService;

    /** 预约页面数据：GET /api/book?pid=1&psid=2 */
    @GetMapping
    public Result<?> book(@RequestParam(required = false) Integer pid,
                          @RequestParam(required = false) Integer psid) {
        return bookService.getBookPageData(pid, psid);
    }

    /**
     * 提交预约：POST /api/book/submit
     * 请求体 JSON 格式：
     * {"pid":1, "psid":2, "fare":20, "itemIds":[101,102], "personCount":3, "contact":"13800138000"}
     */
    @PostMapping("/submit")
    public Result<?> submit(@RequestBody Map<String, Object> body, HttpSession session) {
        User user = userService.getCurrentUser(session);
        if (user == null) {
            return Result.fail("请先登录");
        }
        Integer pid = toInt(body.get("pid"));
        Integer psid = toInt(body.get("psid"));
        Integer fare = toInt(body.get("fare"));
        Integer personCount = toInt(body.get("personCount"));
        String contact = (String) body.get("contact");

        @SuppressWarnings("unchecked")
        List<Integer> itemIds = (List<Integer>) body.get("itemIds");

        return bookService.submitBook(pid, psid, fare, itemIds, personCount, contact, user);
    }

    /** 小工具：Object → Integer，避免类型转换异常 */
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
