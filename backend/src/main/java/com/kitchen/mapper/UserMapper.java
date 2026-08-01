package com.kitchen.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.kitchen.entity.User;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

/**
 * 用户 Mapper 接口。
 * 继承 BaseMapper 自动获得 insert/delete/update/selectById 等方法。
 * 额外的自定义查询用 @Select 注解写 SQL。
 */
public interface UserMapper extends BaseMapper<User> {

    /** 根据用户名和密码查询用户（登录用） */
    @Select("SELECT * FROM user WHERE name = #{name} AND password = #{password}")
    User findByNameAndPassword(@Param("name") String name, @Param("password") String password);

    /** 检查用户名是否已存在（注册用） */
    @Select("SELECT COUNT(*) FROM user WHERE name = #{name}")
    int countByName(@Param("name") String name);
}
