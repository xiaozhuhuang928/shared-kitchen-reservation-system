<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'

// 小白讲解：顶部导航栏。
// 左边是 logo 和功能链接（首页/厨房介绍/预约）。
// 右上角根据登录状态显示不同：
//   - 没登录：显示"登录/注册"两个按钮
//   - 已登录：显示圆形头像（取用户名第一个字）+ 用户名，点一下弹出下拉菜单（个人中心/退出登录）
//
// 用 Element Plus 的 el-dropdown 做下拉菜单，el-avatar 做圆形头像。
// el-avatar 的 :size 控制直径，里面放文字就是带背景色的圆形头像。

const router = useRouter()
const userStore = useUserStore()

// 头像里显示的文字：取用户名第一个字符（中英文都适用，比如"张三"显示"张"，"tom"显示"t"）
// 没登录时返回空串（其实没登录也不会渲染头像，这里防御一下）
const avatarText = computed(() => {
  const name = userStore.displayName
  return name ? name.charAt(0).toUpperCase() : ''
})

// 下拉菜单点击事件：根据 command 跳转或退出
// el-dropdown-item 的 command 属性会传到这里
function handleCommand(command) {
  if (command === 'user') {
    router.push('/user')
  } else if (command === 'logout') {
    handleLogout()
  }
}

// 退出登录
async function handleLogout() {
  await userStore.logout()
  ElMessage.success('已退出登录')
  router.push('/')
}
</script>

<template>
  <el-menu mode="horizontal" :router="true" class="navbar">
    <!-- 左侧：logo + 主功能 -->
    <el-menu-item index="/">共享厨房预约系统</el-menu-item>
    <el-menu-item index="/introduce">厨房介绍</el-menu-item>
    <el-menu-item index="/book">预约厨房</el-menu-item>

    <!-- 右上角：登录态相关，用 flex 推到最右边 -->
    <div class="navbar-right">
      <!-- 未登录：显示登录/注册按钮 -->
      <template v-if="!userStore.isLoggedIn">
        <el-button type="primary" @click="router.push('/login')">登录</el-button>
        <el-button @click="router.push('/register')">注册</el-button>
      </template>

      <!-- 已登录：圆形头像 + 下拉菜单 -->
      <!-- trigger="click" 表示点击触发（默认 hover 也行，但 click 更不容易误触） -->
      <el-dropdown v-else trigger="click" @command="handleCommand">
        <!-- 头像区域：头像圆圈 + 用户名，整块可点击 -->
        <div class="avatar-wrap">
          <!-- el-avatar 圆形头像，size=36 像素直径，里面显示用户名首字母 -->
          <el-avatar :size="36" class="user-avatar">{{ avatarText }}</el-avatar>
          <span class="user-name">{{ userStore.displayName }}</span>
        </div>

        <!-- 下拉菜单内容 -->
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="user">个人中心</el-dropdown-item>
            <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </el-menu>
</template>

<style scoped>
.navbar {
  display: flex;
  align-items: center;
  padding: 0 20px;
}
.navbar-right {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 10px;
}
/* 头像区域：横向排列头像和用户名，鼠标变手型 */
.avatar-wrap {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 20px;
  transition: background 0.2s;
}
.avatar-wrap:hover {
  background: #f5f7fa;
}
/* 圆形头像：蓝色背景白字，加个轻阴影更立体 */
.user-avatar {
  background: #409eff;
  color: #fff;
  font-weight: bold;
  box-shadow: 0 2px 6px rgba(64, 158, 255, 0.3);
}
.user-name {
  color: #303133;
  font-size: 14px;
}
</style>
