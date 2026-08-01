package com.kitchen;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * Spring Boot 启动类（程序入口）。
 *
 * 小白讲解：
 * - @SpringBootApplication：告诉 Spring Boot "这是一个自动配置的应用"
 * - @MapperScan("com.kitchen.mapper")：告诉 MyBatis-Plus "去这个包下面找 Mapper 接口"
 * - main 方法：点击运行就能启动整个项目，不用再手动启动 Tomcat
 */
@SpringBootApplication
@MapperScan("com.kitchen.mapper")
public class KitchenApplication {

    public static void main(String[] args) {
        SpringApplication.run(KitchenApplication.class, args);
        System.out.println("===== 共享厨房预约系统启动成功！=====");
        System.out.println("===== 访问地址：http://localhost:8081/api/home =====");
    }
}
