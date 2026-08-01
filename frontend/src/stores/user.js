import { defineStore } from 'pinia'
import { checkLogin as apiCheckLogin, logout as apiLogout } from '@/api/user'

// 小白讲解：user store 存当前登录用户信息。
// 为什么需要它？因为 Vue 刷新页面后内存数据会丢失，但浏览器的 JSESSIONID cookie 还在。
// fetchLoginStatus 会调后端 check-login 接口，用 cookie 恢复出当前用户，这样刷新后仍知道谁登录着。
// loaded 标志防止重复调 check-login（一次刷新只查一次就够）。
export const useUserStore = defineStore('user', {
  state: () => ({
    user: null,   // {id, name, email}，没登录就是 null
    loaded: false // 是否已经调过 check-login
  }),
  getters: {
    // 是否已登录
    isLoggedIn: (state) => !!state.user,
    // 显示名（没登录返回空串）
    displayName: (state) => state.user?.name || ''
  },
  actions: {
    // 登录成功后调用，把用户存进去
    setUser(u) {
      this.user = u
    },
    // 退出登录：调后端清 session，再清本地状态
    async logout() {
      try {
        await apiLogout()
      } catch (e) {
        /* 即使后端报错也清本地 */
      }
      this.user = null
      this.loaded = true
    },
    // 查询登录态：页面刷新或首次进入时调一次，从 session 恢复用户
    async fetchLoginStatus() {
      if (this.loaded) return
      try {
        const res = await apiCheckLogin()
        if (res.success) this.user = res.data
      } catch (e) {
        /* 拦截器已弹错误提示，这里静默 */
      }
      this.loaded = true
    }
  }
})
