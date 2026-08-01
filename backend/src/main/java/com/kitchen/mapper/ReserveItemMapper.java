package com.kitchen.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.kitchen.entity.ReserveItem;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Delete;
import org.apache.ibatis.annotations.Select;
import java.util.List;

/**
 * 订单项 Mapper 接口。
 */
public interface ReserveItemMapper extends BaseMapper<ReserveItem> {

    /** 查询某订单的所有订单项 */
    @Select("SELECT * FROM reserveitem WHERE rid = #{rid}")
    List<ReserveItem> listByRid(@Param("rid") Integer rid);

    /** 删除某订单的所有订单项 */
    @Delete("DELETE FROM reserveitem WHERE rid = #{rid}")
    int deleteByRid(@Param("rid") Integer rid);
}
