package com.kitchen.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 公告实体类，对应数据库 news 表。
 * 管理员发布的厨房相关通知。
 */
@Data
@TableName("news")
public class News {

    @TableId(type = IdType.AUTO)
    private Integer id;

    private LocalDateTime time;

    private String title;

    private String content;
}
