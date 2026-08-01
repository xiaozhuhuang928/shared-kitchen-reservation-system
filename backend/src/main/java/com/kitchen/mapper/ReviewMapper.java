package com.kitchen.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.kitchen.entity.Review;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;
import java.util.List;

/**
 * 评价 Mapper 接口。
 */
public interface ReviewMapper extends BaseMapper<Review> {

    /** 根据订单 id 查评价（判断是否已评价过） */
    @Select("SELECT * FROM review WHERE rid = #{rid}")
    Review getByRid(@Param("rid") Integer rid);

    /** 查询某厨房的所有评价 */
    @Select("SELECT * FROM review WHERE pid = #{pid} ORDER BY create_time DESC")
    List<Review> listByPid(@Param("pid") Integer pid);

    /** 查询某用户的评价列表 */
    @Select("SELECT * FROM review WHERE uid = #{uid}")
    List<Review> listByUid(@Param("uid") Integer uid);

    /** 计算某厨房的平均评分 */
    @Select("SELECT IFNULL(AVG(score), 0) FROM review WHERE pid = #{pid}")
    double getAvgScore(@Param("pid") Integer pid);
}
