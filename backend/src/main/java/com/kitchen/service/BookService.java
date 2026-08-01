package com.kitchen.service;

import com.kitchen.common.Result;
import com.kitchen.entity.*;
import com.kitchen.mapper.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDate;
import java.time.LocalTime;
import java.util.*;

/**
 * 预约服务层：处理厨房预约相关的业务逻辑。
 * 包括：获取预约页面数据、提交预约（含多层校验）。
 */
@Service
public class BookService {

    @Autowired
    private PlaceMapper placeMapper;
    @Autowired
    private PlaceStadiumMapper placeStadiumMapper;
    @Autowired
    private StadiumPlanMapper stadiumPlanMapper;
    @Autowired
    private StadiumPlanItemMapper stadiumPlanItemMapper;
    @Autowired
    private ReserveMapper reserveMapper;
    @Autowired
    private ReserveItemMapper reserveItemMapper;

    /**
     * 获取预约页面数据：厨房列表、当前选中厨房、厨位、日期、时段表。
     */
    public Result<?> getBookPageData(Integer pid, Integer psid) {
        Map<String, Object> data = new HashMap<>();

        // 1. 所有厨房列表
        List<Place> placeList = placeMapper.selectList(null);
        data.put("placeList", placeList);

        // 2. 可选日期（今天 + 明天 + 后天）
        List<String> dates = new ArrayList<>();
        LocalDate today = LocalDate.now();
        dates.add(today.toString());
        dates.add(today.plusDays(1).toString());
        dates.add(today.plusDays(2).toString());
        data.put("dates", dates);

        // 3. 获取选中的厨房
        Place place;
        if (pid == null) {
            place = placeList.isEmpty() ? null : placeList.get(0);
        } else {
            place = placeMapper.selectById(pid);
        }
        data.put("place", place);

        // 4. 获取选中厨房的厨位列表
        if (place != null) {
            List<PlaceStadium> placeStadiumList = placeStadiumMapper.listByPid(place.getId());
            data.put("placeStadiumList", placeStadiumList);

            // 5. 获取选中的厨位
            PlaceStadium placeStadium;
            if (psid == null) {
                placeStadium = placeStadiumList.isEmpty() ? null : placeStadiumList.get(0);
            } else {
                placeStadium = placeStadiumMapper.selectById(psid);
            }
            data.put("placeStadium", placeStadium);

            // 6. 获取每个日期的时段表
            if (placeStadium != null) {
                // 先确保所选厨位在 3 天窗口内的时段计划都已建好
                // （老系统 StadiumPlanDAO.search 的"不存在就新建"逻辑，必须保留）
                ensurePlansAndItems(placeStadium.getId(), dates);

                List<List<StadiumPlanItem>> lists = new ArrayList<>();
                for (String date : dates) {
                    // 每个日期可能有多条计划（num>1 的厨位），把它们的时段项合并展示
                    List<StadiumPlan> plans = stadiumPlanMapper.findAllByPsidAndDate(placeStadium.getId(), date);
                    List<StadiumPlanItem> allItems = new ArrayList<>();
                    for (StadiumPlan plan : plans) {
                        allItems.addAll(stadiumPlanItemMapper.listBySpid(plan.getId()));
                    }
                    lists.add(allItems);
                }
                data.put("lists", lists);
            }
        }

        return Result.success(data);
    }

    /**
     * 自动补建时段计划：保证某个厨位在指定日期列表内，每个 inode 都有一条 plan，
     * 每条 plan 下都有 13 个时段 item（8:00-21:00 每小时一个），缺的补上，默认"空闲"。
     *
     * 这是老系统 StadiumPlanDAO.search + StadiumPlanItemDAO.list 里"不存在就新建"的逻辑，
     * Spring Boot 版必须保留，否则用户/测试访问预约页时，如果当天计划还没建过，
     * 就看不到任何可约时段，导致预约功能彻底失效。
     *
     * 小白讲解：每次打开预约页，后端会挨个检查"今天/明天/后天的时段表建了没"，
     * 没建的就自动建好。一个厨位每天建 num 个计划，每个计划 13 个时段，默认都是"空闲"。
     * 已经建过的不重复建，已经被人预约的（状态非"空闲"）也不会被覆盖。
     */
    private void ensurePlansAndItems(Integer psid, List<String> dates) {
        PlaceStadium placeStadium = placeStadiumMapper.selectById(psid);
        if (placeStadium == null || placeStadium.getNum() == null || placeStadium.getNum() < 1) {
            return;
        }
        int num = placeStadium.getNum();
        // 14 个时间点 8~21 点，相邻两点拼成 13 个时段：8-9, 9-10, ..., 20-21
        int[] hours = {8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22};

        for (String date : dates) {
            for (int inode = 0; inode < num; inode++) {
                // 1. 找这个厨位+日期+inode 的计划，没有就新建一条
                StadiumPlan plan = stadiumPlanMapper.findByPsidAndDateAndInode(psid, date, inode);
                if (plan == null) {
                    plan = new StadiumPlan();
                    plan.setPsid(psid);
                    plan.setInode(inode);
                    plan.setDate(LocalDate.parse(date));
                    stadiumPlanMapper.insert(plan);
                }
                // 2. 确保这条计划下有 13 个时段 item，缺哪个补哪个
                //    按 inode 排好序，用游标往下走，遇到已有的就跳过
                List<StadiumPlanItem> existing = stadiumPlanItemMapper.listBySpidOrderByInode(plan.getId());
                int existingIdx = 0;
                for (int i = 0; i < 13; i++) {
                    if (existingIdx < existing.size()
                            && existing.get(existingIdx).getInode() != null
                            && existing.get(existingIdx).getInode() == i) {
                        existingIdx++;  // 这个时段已经建过了，跳过
                        continue;
                    }
                    StadiumPlanItem item = new StadiumPlanItem();
                    item.setBeg(LocalTime.of(hours[i], 0));
                    item.setEnd(LocalTime.of(hours[i + 1], 0));
                    item.setInode(i);
                    item.setStatus("空闲");
                    item.setSpid(plan.getId());
                    stadiumPlanItemMapper.insert(item);
                }
            }
        }
    }

    /**
     * 提交预约：多层校验后创建订单。
     * 校验顺序：登录态 → 参数 → 预约人数 → 联系方式 → 时段 → 重复预约 → 金额。
     *
     * @Transactional：保证创建订单 + 改时段状态 + 创建订单项 在同一事务里，
     *                任何一步出错都会回滚，不会出现"订单建了但时段没改"的脏数据。
     */
    @Transactional
    public Result<?> submitBook(Integer pid, Integer psid, Integer fare,
                                List<Integer> itemIds, Integer personCount,
                                String contact, User user) {
        // 1. 参数校验
        if (pid == null || psid == null || fare == null) {
            return Result.fail("参数缺失");
        }
        if (fare < 0) {
            return Result.fail("金额不能为负");
        }
        // 2. 预约人数校验（需求书要求）
        if (personCount == null || personCount < 1 || personCount > 20) {
            return Result.fail("预约人数必须在 1-20 之间");
        }
        // 3. 联系方式校验（需求书要求）
        if (contact == null || contact.trim().isEmpty()) {
            return Result.fail("联系方式不能为空");
        }
        contact = contact.trim();
        if (contact.length() < 6 || contact.length() > 20) {
            return Result.fail("联系方式长度必须在 6-20 之间");
        }
        // 4. 时段校验
        if (itemIds == null || itemIds.isEmpty()) {
            return Result.fail("请选择至少一个预约时段");
        }

        // 5. 逐个检查时段状态必须为"空闲"，计算真实金额
        PlaceStadium placeStadium = placeStadiumMapper.selectById(psid);
        int unitFare = (placeStadium != null) ? placeStadium.getFare() : 0;
        int realFare = 0;
        for (Integer itemId : itemIds) {
            StadiumPlanItem item = stadiumPlanItemMapper.selectById(itemId);
            if (item == null) continue;
            if (!"空闲".equals(item.getStatus())) {
                return Result.fail("时段已被预约，请重新选择");
            }
            realFare += unitFare;
        }
        if (realFare == 0) {
            return Result.fail("没有有效的预约时段");
        }

        // 6. 创建订单
        Reserve reserve = new Reserve();
        reserve.setTime(java.time.LocalDateTime.now());
        Place place = placeMapper.selectById(pid);
        String placeName = (place != null) ? place.getName() : "";
        String psName = (placeStadium != null) ? placeStadium.getName() : "";
        reserve.setName(placeName + psName);
        reserve.setFare(realFare);
        reserve.setStatus("未付款");
        reserve.setUid(user.getId());
        reserve.setPersonCount(personCount);
        reserve.setContact(contact);
        reserveMapper.insert(reserve);

        // 7. 逐个时段改状态为"未付款" + 创建订单项
        for (Integer itemId : itemIds) {
            stadiumPlanItemMapper.updateStatus(itemId, "未付款");
            ReserveItem ri = new ReserveItem();
            ri.setPiid(itemId);
            ri.setRid(reserve.getId());
            reserveItemMapper.insert(ri);
        }

        return Result.success("预约成功，请尽快前往个人中心支付费用", reserve);
    }
}
