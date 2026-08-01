package com.kitchen.config;

import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.CorsRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

/**
 * 跨域配置（CORS）。
 *
 * 小白讲解：
 * 前端 Vue 跑在 5173 端口，后端 Spring Boot 跑在 8081 端口。
 * 浏览器默认不允许"跨端口"请求，这个配置就是告诉浏览器"允许 Vue 访问我"。
 * 现在虽然还没迁移前端到 Vue，但提前配好，后面 Vue 接入就不用再改后端了。
 */
@Configuration
public class CorsConfig implements WebMvcConfigurer {

    @Override
    public void addCorsMappings(CorsRegistry registry) {
        registry.addMapping("/api/**")
                .allowedOriginPatterns("*")
                .allowedMethods("GET", "POST", "PUT", "DELETE", "OPTIONS")
                .allowedHeaders("*")
                .allowCredentials(true)  // 允许携带 Cookie（session 需要）
                .maxAge(3600);
    }
}
