package com.kitchen.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.kitchen.entity.StadiumPlan;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

import java.util.List;

/**
 * 时段计划 Mapper 接口。
 */
public interface StadiumPlanMapper extends BaseMapper<StadiumPlan> {

    /** 根据厨位 id 和日期查询计划（返回第一条，num=1 的厨位用） */
    @Select("SELECT * FROM stadiumplan WHERE psid = #{psid} AND date = #{date} ORDER BY inode LIMIT 1")
    StadiumPlan findByPsidAndDate(@Param("psid") Integer psid, @Param("date") String date);

    /** 根据厨位 id 和日期查询所有计划（num>1 的厨位会有多条） */
    @Select("SELECT * FROM stadiumplan WHERE psid = #{psid} AND date = #{date} ORDER BY inode")
    List<StadiumPlan> findAllByPsidAndDate(@Param("psid") Integer psid, @Param("date") String date);

    /** 精确查询某个厨位+日期+inode 的计划，自动建表时用来判断"这条计划建过没" */
    @Select("SELECT * FROM stadiumplan WHERE psid = #{psid} AND date = #{date} AND inode = #{inode}")
    StadiumPlan findByPsidAndDateAndInode(@Param("psid") Integer psid,
                                          @Param("date") String date,
                                          @Param("inode") Integer inode);
}
