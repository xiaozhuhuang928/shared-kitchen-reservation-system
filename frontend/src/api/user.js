import request from './request'

// 小白讲解：用户相关接口的封装。每个函数对应后端一个接口。
// 调用方式：import { login } from '@/api/user';  login({name,password})

/** 注册：POST /api/user/register，传 name/password/email */
export function register(data) {
  return request.post('/user/register', data)
}

/** 登录：POST /api/user/login，传 name/password */
export function login(data) {
  return request.post('/user/login', data)
}

/** 登出：POST /api/user/logout */
export function logout() {
  return request.post('/user/logout')
}

/** 检查登录态：GET /api/user/check-login，返回当前登录用户或失败 */
export function checkLogin() {
  return request.get('/user/check-login')
}

/** 修改邮箱：POST /api/user/edit，传 email */
export function editEmail(email) {
  return request.post('/user/edit', { email })
}
