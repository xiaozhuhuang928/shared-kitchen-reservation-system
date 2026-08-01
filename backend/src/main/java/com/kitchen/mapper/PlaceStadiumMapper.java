package com.kitchen.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.kitchen.entity.PlaceStadium;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;
import java.util.List;

/**
 * 厨位 Mapper 接口。
 */
public interface PlaceStadiumMapper extends BaseMapper<PlaceStadium> {

    /** 查询某个厨房下的所有厨位 */
    @Select("SELECT * FROM placestadium WHERE pid = #{pid}")
    List<PlaceStadium> listByPid(@Param("pid") Integer pid);
}
