package com.kitchen.common;

import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

/**
 * 全局异常处理器。
 *
 * 小白讲解：
 * 以前 Servlet 时代，代码出错会直接抛 500 错误页面给用户。
 * 有了这个类，所有 Controller 里抛出的异常都会被拦截，
 * 统一转成 {"success": false, "msg": "错误原因"} 的 JSON 返回，用户体验更好。
 */
@RestControllerAdvice
public class GlobalExceptionHandler {

    /** 处理所有未捕获的异常 */
    @ExceptionHandler(Exception.class)
    public Result<?> handleException(Exception e) {
        e.printStackTrace(); // 打印到控制台方便调试
        return Result.fail("服务器内部错误：" + e.getMessage());
    }

    /** 处理参数格式错误（比如传了非数字给 int 参数） */
    @ExceptionHandler(IllegalArgumentException.class)
    public Result<?> handleIllegalArgument(IllegalArgumentException e) {
        return Result.fail("参数错误：" + e.getMessage());
    }
}
