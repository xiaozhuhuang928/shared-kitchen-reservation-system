<script setup>
import { reactive, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { login } from '@/api/user'
import { useUserStore } from '@/stores/user'

// 小白讲解：登录页。
// 做的事很简单：让用户输入账号密码，点"登录"后调后端 /api/user/login。
// 登录成功后把用户信息存进 Pinia（user store），再跳到原来想去的页面（或首页）。
//
// 为什么要存进 store？因为其他页面（比如顶部导航栏）要根据登录状态显示不同按钮，
// store 是全局共享的，存一次到处都能读到。

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

// form 存表单数据。reactive 让对象变成"响应式"，输入框打字时数据自动同步。
const form = reactive({
  name: '',
  password: ''
})

// loading 控制按钮转圈状态，防止用户连点多次
const loading = ref(false)

// 表单引用，用来调用 Element Plus 的校验方法
const formRef = ref()

// 校验规则：用户名和密码都不能为空
const rules = {
  name: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

// 点登录按钮时执行
async function handleLogin() {
  // 1. 先做表单校验（不通过会标红并提示，不会往下走）
  await formRef.value.validate()
  // 2. 开启按钮转圈
  loading.value = true
  try {
    // 3. 调后端登录接口
    const res = await login({ name: form.name, password: form.password })
    // 4. 登录成功：把用户信息存进 store（res.data 就是后端返回的 user 对象）
    userStore.setUser(res.data)
    ElMessage.success('登录成功')
    // 5. 跳转到原来想去的页面（redirect 参数），没有就回首页
    //    比如：没登录直接点 /book，会被守卫拦到 /login?redirect=/book，登录后正好跳回 /book
    const redirect = route.query.redirect || '/'
    router.push(redirect)
  } catch (e) {
    // 拦截器已经弹了错误提示，这里不用重复弹
    // 只需要把 loading 关掉，让按钮能再点
  } finally {
    loading.value = false
  }
}

// 跳到注册页
function goRegister() {
  router.push('/register')
}
</script>

<template>
  <!-- 居中的登录卡片 -->
  <div class="auth-page">
    <el-card class="auth-card">
      <h2 class="auth-title">用户登录</h2>

      <!-- ref 拿到表单实例用来调 validate；model 绑定数据；rules 绑定校验规则 -->
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="0"
        @keyup.enter="handleLogin"
      >
        <!-- 用户名输入框 -->
        <el-form-item prop="name">
          <el-input
            v-model="form.name"
            placeholder="请输入用户名"
            :prefix-icon="'User'"
            size="large"
            autocomplete="username"
          />
        </el-form-item>

        <!-- 密码输入框 show-password 可切换显隐 -->
        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码"
            :prefix-icon="'Lock'"
            size="large"
            show-password
            autocomplete="current-password"
          />
        </el-form-item>

        <!-- 登录按钮 -->
        <el-form-item>
          <el-button
            type="primary"
            size="large"
            class="auth-btn"
            :loading="loading"
            @click="handleLogin"
          >
            登录
          </el-button>
        </el-form-item>
      </el-form>

      <!-- 底部"去注册"链接 -->
      <div class="auth-footer">
        还没有账号？<el-link type="primary" @click="goRegister">立即注册</el-link>
      </div>
    </el-card>
  </div>
</template>

<style scoped>
/* 整个页面铺满，卡片居中 */
.auth-page {
  min-height: 60vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
}
.auth-card {
  width: 100%;
  max-width: 420px;
  padding: 20px 10px;
}
.auth-title {
  text-align: center;
  margin: 0 0 24px 0;
  color: #303133;
}
.auth-btn {
  width: 100%;
}
.auth-footer {
  text-align: center;
  margin-top: 12px;
  color: #606266;
  font-size: 14px;
}
</style>
