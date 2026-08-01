package com.kitchen.controller;

import com.kitchen.common.Result;
import com.kitchen.entity.User;
import com.kitchen.service.ReviewService;
import com.kitchen.service.UserService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import jakarta.servlet.http.HttpSession;
import java.util.Map;

/**
 * 评价 Controller：提交评价、查看评价。
 */
@RestController
@RequestMapping("/api/review")
public class ReviewController {

    @Autowired
    private ReviewService reviewService;
    @Autowired
    private UserService userService;

    /**
     * 提交评价：POST /api/review/add
     * 请求体：{"rid": 123, "score": 5, "content": "厨房很干净"}
     */
    @PostMapping("/add")
    public Result<?> add(@RequestBody Map<String, Object> body, HttpSession session) {
        User user = userService.getCurrentUser(session);
        Integer rid = toInt(body.get("rid"));
        Integer score = toInt(body.get("score"));
        String content = (String) body.get("content");
        return reviewService.addReview(rid, score, content, user);
    }

    /** 查看某厨房的评价：GET /api/review/list?pid=1 */
    @GetMapping("/list")
    public Result<?> list(@RequestParam Integer pid) {
        return reviewService.listReviews(pid);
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
