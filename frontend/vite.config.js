import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

// 小白讲解：Vite 配置文件，做两件关键的事：
// 1. server.proxy：把所有 /api 开头的请求转发到后端 8081 端口。
//    这样前端用 /api/home 这种相对路径发请求，浏览器以为没跨域，
//    后端的 JSESSIONID cookie 也能自动带上，登录态才不会丢。
// 2. resolve.alias：把 @ 这个符号指向 src 目录，import 时写 @/api/request
//    就等于 src/api/request，路径短又不容易写错。
export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8081',  // Spring Boot 后端地址
        changeOrigin: true                // 改 Host 头，后端才认得
        // 不用 rewrite，因为后端路径本来就是 /api/...
      }
    }
  }
})
