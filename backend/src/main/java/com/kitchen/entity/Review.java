package com.kitchen.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 评价实体类，对应数据库 review 表。
 * 用户对已使用过的厨房进行评价。
 * pid 指向 place.id，uid 指向 user.id，rid 指向 reserve.id。
 */
@Data
@TableName("review")
public class Review {

    @TableId(type = IdType.AUTO)
    private Integer id;

    private Integer pid;

    private Integer uid;

    private Integer rid;

    private Integer score;

    private String content;

    private LocalDateTime createTime;
}
