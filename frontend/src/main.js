import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import App from './App.vue'
import router from './router'
import './styles/global.css'

// 小白讲解：这里是整个前端应用的入口。
// createApp(App) 创建一个 Vue 应用，然后依次挂载（use）三个插件：
// 1. Pinia：状态管理，用来存当前登录用户
// 2. Router：路由，根据网址显示不同页面
// 3. ElementPlus：UI 组件库，提供按钮/表单/弹窗等现成组件
// 最后 mount('#app') 把应用挂到 index.html 的 <div id="app"> 上。
const app = createApp(App)

// 注册所有 Element Plus 图标为全局组件（这样模板里可以直接用 <Edit/> 等）
for (const [key, comp] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, comp)
}

app.use(createPinia())
app.use(router)
app.use(ElementPlus)
app.mount('#app')
