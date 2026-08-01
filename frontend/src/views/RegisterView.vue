<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { register } from '@/api/user'

// 小白讲解：注册页。
// 让用户填：用户名、密码、确认密码、邮箱，点"注册"调后端 /api/user/register。
// 后端注册成功后不会自动登录（安全规范），所以注册成功后跳到登录页让用户手动登录。
//
// 校验逻辑比登录页多：两次密码要一致、邮箱格式要对。
// Element Plus 的校验用 validator 自定义函数，校验不通过调 callback(new Error('原因'))。

const router = useRouter()

const form = reactive({
  name: '',
  password: '',
  confirm: '',
  email: ''
})

const loading = ref(false)
const formRef = ref()

// 自定义校验：确认密码必须和密码一致
// rule 参数用不到但 Element 会传进来，忽略即可
const validateConfirm = (rule, value, callback) => {
  if (value !== form.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const rules = {
  name: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 2, max: 20, message: '用户名长度 2-20 个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度 6-20 位', trigger: 'blur' }
  ],
  confirm: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    { validator: validateConfirm, trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '邮箱格式不正确', trigger: 'blur' }
  ]
}

// 点注册按钮
async function handleRegister() {
  // 1. 表单校验
  await formRef.value.validate()
  // 2. 开转圈
  loading.value = true
  try {
    // 3. 调后端注册接口，只传 name/password/email（不传 confirm）
    await register({
      name: form.name,
      password: form.password,
      email: form.email
    })
    // 4. 注册成功：提示并跳登录页
    ElMessage.success('注册成功，请登录')
    router.push('/login')
  } catch (e) {
    // 拦截器已弹错误（比如"用户名已被使用"），这里只关 loading
  } finally {
    loading.value = false
  }
}

// 跳登录页
function goLogin() {
  router.push('/login')
}
</script>

<template>
  <div class="auth-page">
    <el-card class="auth-card">
      <h2 class="auth-title">用户注册</h2>

      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="0"
      >
        <el-form-item prop="name">
          <el-input
            v-model="form.name"
            placeholder="请输入用户名"
            :prefix-icon="'User'"
            size="large"
            autocomplete="username"
          />
        </el-form-item>

        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码（6-20位）"
            :prefix-icon="'Lock'"
            size="large"
            show-password
            autocomplete="new-password"
          />
        </el-form-item>

        <el-form-item prop="confirm">
          <el-input
            v-model="form.confirm"
            type="password"
            placeholder="请再次输入密码"
            :prefix-icon="'Lock'"
            size="large"
            show-password
            autocomplete="new-password"
          />
        </el-form-item>

        <el-form-item prop="email">
          <el-input
            v-model="form.email"
            placeholder="请输入邮箱"
            :prefix-icon="'Message'"
            size="large"
            autocomplete="email"
          />
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            size="large"
            class="auth-btn"
            :loading="loading"
            @click="handleRegister"
          >
            注册
          </el-button>
        </el-form-item>
      </el-form>

      <div class="auth-footer">
        已有账号？<el-link type="primary" @click="goLogin">去登录</el-link>
      </div>
    </el-card>
  </div>
</template>

<style scoped>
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
