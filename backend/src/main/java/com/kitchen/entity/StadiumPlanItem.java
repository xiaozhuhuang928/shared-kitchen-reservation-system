package com.kitchen.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalTime;

/**
 * 时段项实体类，对应数据库 stadiumplanitem 表。
 * 表示某一天某个厨位的一个具体时间段（如 08:00-09:00）。
 * spid 是外键，指向 stadiumplan.id。
 * status：空闲 / 未付款 / 审核中 / 审核通过 / 占用 / 维护
 *
 * 小白讲解：end 这个字段在数据库里叫 end，但 end 是 MySQL 的保留字
 * （比如 CASE...END），直接用会报语法错误。所以加 @TableField("`end`")
 * 告诉 MyBatis-Plus 生成 SQL 时给它加反引号，就安全了。
 */
@Data
@TableName("stadiumplanitem")
public class StadiumPlanItem {

    @TableId(type = IdType.AUTO)
    private Integer id;

    private LocalTime beg;

    /** 加反引号避免 end 保留字冲突 */
    @TableField("`end`")
    private LocalTime end;

    private Integer inode;

    private String status;

    private Integer spid;
}
