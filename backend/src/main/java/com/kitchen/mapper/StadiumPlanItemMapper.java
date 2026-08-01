package com.kitchen.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.kitchen.entity.StadiumPlanItem;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;
import org.apache.ibatis.annotations.Update;
import java.util.List;

/**
 * 时段项 Mapper 接口。
 */
public interface StadiumPlanItemMapper extends BaseMapper<StadiumPlanItem> {

    /** 修改时段状态（空闲/未付款/审核中/审核通过等） */
    @Update("UPDATE stadiumplanitem SET status = #{status} WHERE id = #{id}")
    int updateStatus(@Param("id") Integer id, @Param("status") String status);

    /** 查询某个计划下的所有时段项（按开始时间排序） */
    @Select("SELECT * FROM stadiumplanitem WHERE spid = #{spid} ORDER BY beg")
    List<StadiumPlanItem> listBySpid(@Param("spid") Integer spid);

    /** 查询某个计划下的所有时段项（按 inode 排序，自动建表补项时用） */
    @Select("SELECT * FROM stadiumplanitem WHERE spid = #{spid} ORDER BY inode")
    List<StadiumPlanItem> listBySpidOrderByInode(@Param("spid") Integer spid);
}
