package com.kitchen.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

/**
 * 厨位实体类，对应数据库 placestadium 表。
 * 表示厨房里的一个厨位（如"1号灶台"），一个厨房有多个厨位。
 * pid 是外键，指向 place.id。
 */
@Data
@TableName("placestadium")
public class PlaceStadium {

    @TableId(type = IdType.AUTO)
    private Integer id;

    private String name;

    private Integer num;

    private Integer fare;

    private Integer pid;
}
