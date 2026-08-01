package com.kitchen.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDate;

/**
 * 时段计划实体类，对应数据库 stadiumplan 表。
 * 表示某个厨位某一天的预约计划表。
 * psid 是外键，指向 placestadium.id。
 */
@Data
@TableName("stadiumplan")
public class StadiumPlan {

    @TableId(type = IdType.AUTO)
    private Integer id;

    private Integer inode;

    private LocalDate date;

    private Integer psid;
}
