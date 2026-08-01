package com.kitchen.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 预约订单实体类，对应数据库 reserve 表。
 *
 * status 状态流转：
 *   未付款 →（用户付款）→ 审核中 →（管理员审核）→ 审核通过 / 已拒绝
 *   未付款 →（用户取消）→ 已删除
 *
 * person_count：预约人数（需求书要求填写）
 * contact：联系方式（需求书要求填写）
 */
@Data
@TableName("reserve")
public class Reserve {

    @TableId(type = IdType.AUTO)
    private Integer id;

    private LocalDateTime time;

    private String name;

    private Integer fare;

    private String status;

    private Integer uid;

    /** 预约人数 */
    private Integer personCount;

    /** 联系方式 */
    private String contact;
}
