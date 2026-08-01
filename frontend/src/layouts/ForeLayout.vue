<script setup>
// 小白讲解：布局组件，把页面分成三块：顶部导航 + 中间内容区 + 底部页脚。
// 中间内容区放 <router-view />，它会根据当前网址显示对应的页面。
import AppNavbar from '@/components/AppNavbar.vue'
import AppFooter from '@/components/AppFooter.vue'
</script>

<template>
  <AppNavbar />
  <main class="app-main">
    <router-view />
  </main>
  <AppFooter />
</template>
