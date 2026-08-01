package com.kitchen.service;

import com.kitchen.common.Result;
import com.kitchen.entity.*;
import com.kitchen.mapper.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;

/**
 * 预约订单服务层：查看预约记录、付款、取消预约。
 */
@Service
public class ReserveService {

    @Autowired
    private ReserveMapper reserveMapper;
    @Autowired
    private ReserveItemMapper reserveItemMapper;
    @Autowired
    private StadiumPlanItemMapper stadiumPlanItemMapper;
    @Autowired
    private ReviewMapper reviewMapper;

    /**
     * 查看当前用户的所有预约记录（包括已预约、已取消、即将开始的）。
     * 需求书要求：查看预约记录要包含已取消的订单。
     */
    public Result<?> getUserReserves(User user) {
        if (user == null) {
            return Result.fail("请先登录");
        }
        List<Reserve> reserveList = reserveMapper.listByUid(user.getId());
        // 为每个订单填充订单项（时段信息）
        for (Reserve reserve : reserveList) {
            List<ReserveItem> items = reserveItemMapper.listByRid(reserve.getId());
            List<Map<String, Object>> itemDetails = new ArrayList<>();
            for (ReserveItem ri : items) {
                StadiumPlanItem spi = stadiumPlanItemMapper.selectById(ri.getPiid());
                Map<String, Object> detail = new HashMap<>();
                detail.put("itemId", spi.getId());
                detail.put("beg", spi.getBeg());
                detail.put("end", spi.getEnd());
                detail.put("status", spi.getStatus());
                itemDetails.add(detail);
            }
            // 把订单项详情附加到订单上（用 Map 返回，避免修改实体类）
            // 这里简单返回订单列表，前端可以从 /api/reserve/items?rid=xxx 获取详情
        }
        // 返回订单列表 + 用户的评价列表（方便前端判断哪些订单已评价）
        List<Review> userReviews = reviewMapper.listByUid(user.getId());
        Map<String, Object> data = new HashMap<>();
        data.put("reserveList", reserveList);
        data.put("userReviews", userReviews);
        return Result.success(data);
    }

    /**
     * 付款：把订单状态从"未付款"改为"审核中"，时段也改为"审核中"。
     * 校验：①必须是自己名下的订单 ②状态必须是"未付款"。
     */
    @Transactional
    public Result<?> payReserve(Integer rid, User user) {
        if (user == null) {
            return Result.fail("请先登录");
        }
        if (rid == null) {
            return Result.fail("订单号不能为空");
        }
        Reserve reserve = reserveMapper.selectById(rid);
        if (reserve == null || !reserve.getUid().equals(user.getId())) {
            return Result.fail("订单不存在或不属于你");
        }
        if (!"未付款".equals(reserve.getStatus())) {
            return Result.fail("只有未付款订单才能支付");
        }
        // 改订单状态
        reserve.setStatus("审核中");
        reserveMapper.updateById(reserve);
        // 改时段状态
        List<ReserveItem> items = reserveItemMapper.listByRid(rid);
        for (ReserveItem ri : items) {
            stadiumPlanItemMapper.updateStatus(ri.getPiid(), "审核中");
        }
        return Result.success("付款成功，等待审核");
    }

    /**
     * 取消预约：软删除（status=已删除），释放时段资源（改回"空闲"）。
     * 校验：①必须是自己名下的订单 ②状态必须是"未付款"。
     * 需求书要求：取消后时段资源释放，已取消订单仍出现在历史记录里。
     */
    @Transactional
    public Result<?> cancelReserve(Integer rid, User user) {
        if (user == null) {
            return Result.fail("请先登录");
        }
        if (rid == null) {
            return Result.fail("订单号不能为空");
        }
        Reserve reserve = reserveMapper.selectById(rid);
        if (reserve == null || !reserve.getUid().equals(user.getId())) {
            return Result.fail("订单不存在或不属于你");
        }
        if (!"未付款".equals(reserve.getStatus())) {
            return Result.fail("只有未付款订单才能取消");
        }
        // 释放时段资源（改回"空闲"）
        List<ReserveItem> items = reserveItemMapper.listByRid(rid);
        for (ReserveItem ri : items) {
            stadiumPlanItemMapper.updateStatus(ri.getPiid(), "空闲");
        }
        // 删除订单项
        reserveItemMapper.deleteByRid(rid);
        // 软删除订单（改状态为"已删除"，不真删，保留历史记录）
        reserve.setStatus("已删除");
        reserveMapper.updateById(reserve);
        return Result.success("取消成功，时段已释放");
    }
}
