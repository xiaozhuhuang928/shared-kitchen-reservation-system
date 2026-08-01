package com.kitchen.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

/**
 * 订单项实体类，对应数据库 reserveitem 表。
 * 一个订单可以预约多个时段，每个时段对应一条订单项。
 * piid 指向 stadiumplanitem.id，rid 指向 reserve.id。
 */
@Data
@TableName("reserveitem")
public class ReserveItem {

    @TableId(type = IdType.AUTO)
    private Integer id;

    private Integer piid;

    private Integer rid;
}
