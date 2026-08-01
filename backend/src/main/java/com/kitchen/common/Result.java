package com.kitchen.common;

import lombok.Data;

/**
 * 统一 API 返回格式。
 *
 * 小白讲解：所有接口都返回这个格式，前端拿到后统一用 result.success 判断成功/失败。
 *
 * 示例：
 *   成功：{"success": true,  "code": 200, "msg": "操作成功", "data": {...}}
 *   失败：{"success": false, "code": 400, "msg": "用户名已存在", "data": null}
 */
@Data
public class Result<T> {

    /** 是否成功 */
    private boolean success;

    /** 状态码（200 成功，400 客户端错误，500 服务器错误） */
    private int code;

    /** 提示信息 */
    private String msg;

    /** 返回的数据 */
    private T data;

    // === 快捷静态方法，方便 Controller 调用 ===

    /** 成功（带数据） */
    public static <T> Result<T> success(T data) {
        Result<T> r = new Result<>();
        r.success = true;
        r.code = 200;
        r.msg = "操作成功";
        r.data = data;
        return r;
    }

    /** 成功（带消息和数据） */
    public static <T> Result<T> success(String msg, T data) {
        Result<T> r = new Result<>();
        r.success = true;
        r.code = 200;
        r.msg = msg;
        r.data = data;
        return r;
    }

    /** 成功（只带消息） */
    public static <T> Result<T> success(String msg) {
        return success(msg, null);
    }

    /** 失败（带消息） */
    public static <T> Result<T> fail(String msg) {
        Result<T> r = new Result<>();
        r.success = false;
        r.code = 400;
        r.msg = msg;
        r.data = null;
        return r;
    }

    /** 失败（带消息和状态码） */
    public static <T> Result<T> fail(int code, String msg) {
        Result<T> r = new Result<>();
        r.success = false;
        r.code = code;
        r.msg = msg;
        r.data = null;
        return r;
    }
}
