package com.kitchen.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

/**
 * 厨房实体类，对应数据库 place 表。
 * 表示一个厨房场所（如"一号厨房"）。
 */
@Data
@TableName("place")
public class Place {

    @TableId(type = IdType.AUTO)
    private Integer id;

    private String name;

    private String ename;

    private String location;

    private String introduction;
}
