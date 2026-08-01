import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

// 小白讲解：路由表，把网址路径对应到页面组件。
// meta.requiresAuth 标记需要登录才能访问的页面（预约页、个人中心）。
// component 用 () => import(...) 是懒加载，用到时才下载，首屏更快。
const routes = [
  { path: '/', name: 'home', component: () => import('@/views/HomeView.vue') },
  { path: '/introduce', name: 'introduce', component: () => import('@/views/IntroduceView.vue') },
  { path: '/login', name: 'login', component: () => import('@/views/LoginView.vue') },
  { path: '/register', name: 'register', component: () => import('@/views/RegisterView.vue') },
  {
    path: '/book',
    name: 'book',
    component: () => import('@/views/BookView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/user',
    name: 'user',
    component: () => import('@/views/UserView.vue'),
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 全局前置守卫：每次跳转前先执行。
// 作用：进需要登录的页面前，先查登录态；没登录就跳到登录页，并记下原来想去的地址（redirect），
// 登录成功后再跳回去。
router.beforeEach(async (to) => {
  const userStore = useUserStore()
  // 先恢复登录态（页面刷新也能查出来）
  await userStore.fetchLoginStatus()
  // 要去需要登录的页面，但没登录 → 跳登录页
  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
})

export default router
