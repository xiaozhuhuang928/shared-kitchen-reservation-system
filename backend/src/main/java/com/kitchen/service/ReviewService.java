package com.kitchen.service;

import com.kitchen.common.Result;
import com.kitchen.entity.*;
import com.kitchen.mapper.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;

/**
 * 评价服务层：提交评价、查看评价。
 */
@Service
public class ReviewService {

    @Autowired
    private ReviewMapper reviewMapper;
    @Autowired
    private ReserveMapper reserveMapper;
    @Autowired
    private ReserveItemMapper reserveItemMapper;
    @Autowired
    private StadiumPlanItemMapper stadiumPlanItemMapper;
    @Autowired
    private StadiumPlanMapper stadiumPlanMapper;
    @Autowired
    private PlaceStadiumMapper placeStadiumMapper;

    /**
     * 提交评价。
     * 校验：①必须登录 ②订单必须属于自己 ③订单状态必须"审核通过" ④不能重复评价。
     */
    @Transactional
    public Result<?> addReview(Integer rid, Integer score, String content, User user) {
        if (user == null) {
            return Result.fail("请先登录");
        }
        if (rid == null || score == null) {
            return Result.fail("缺少订单号或评分");
        }
        if (score < 1 || score > 5) {
            return Result.fail("评分必须在 1-5 之间");
        }
        if (content != null && content.length() > 1000) {
            return Result.fail("评价内容不能超过 1000 字");
        }

        // ①必须是自己的订单
        Reserve reserve = reserveMapper.selectById(rid);
        if (reserve == null || !reserve.getUid().equals(user.getId())) {
            return Result.fail("订单不存在或不属于你");
        }
        // ②必须是"审核通过"状态（即使用过）
        if (!"审核通过".equals(reserve.getStatus())) {
            return Result.fail("只能评价已审核通过（使用过）的订单");
        }
        // ③不能重复评价
        Review exist = reviewMapper.getByRid(rid);
        if (exist != null) {
            return Result.fail("该订单已评价过，不能重复评价");
        }

        // 从订单项反查 place id（pid）
        int pid = -1;
        List<ReserveItem> items = reserveItemMapper.listByRid(rid);
        if (!items.isEmpty()) {
            ReserveItem ri = items.get(0);
            StadiumPlanItem spi = stadiumPlanItemMapper.selectById(ri.getPiid());
            if (spi != null) {
                StadiumPlan sp = stadiumPlanMapper.selectById(spi.getSpid());
                if (sp != null) {
                    PlaceStadium ps = placeStadiumMapper.selectById(sp.getPsid());
                    if (ps != null) {
                        pid = ps.getPid();
                    }
                }
            }
        }
        if (pid < 0) {
            return Result.fail("找不到对应的厨房信息");
        }

        // 创建评价
        Review review = new Review();
        review.setPid(pid);
        review.setUid(user.getId());
        review.setRid(rid);
        review.setScore(score);
        review.setContent(content != null ? content : "");
        reviewMapper.insert(review);
        return Result.success("评价成功，感谢您的反馈！");
    }

    /**
     * 查询某厨房的所有评价 + 平均评分。
     */
    public Result<?> listReviews(Integer pid) {
        if (pid == null) {
            return Result.fail("厨房 id 不能为空");
        }
        List<Review> reviews = reviewMapper.listByPid(pid);
        double avgScore = reviewMapper.getAvgScore(pid);
        Map<String, Object> data = new HashMap<>();
        data.put("reviews", reviews);
        data.put("avgScore", Math.round(avgScore * 10) / 10.0); // 保留 1 位小数
        data.put("count", reviews.size());
        return Result.success(data);
    }
}
