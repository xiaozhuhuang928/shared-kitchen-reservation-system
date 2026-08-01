package com.kitchen.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.kitchen.entity.Reserve;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;
import java.util.List;

/**
 * 预约订单 Mapper 接口。
 */
public interface ReserveMapper extends BaseMapper<Reserve> {

    /** 查询某用户的所有订单（按 id 倒序，最新的在最前面） */
    @Select("SELECT * FROM reserve WHERE uid = #{uid} ORDER BY id DESC")
    List<Reserve> listByUid(@Param("uid") Integer uid);
}
