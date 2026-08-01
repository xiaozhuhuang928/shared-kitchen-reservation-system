import axios from 'axios'
import { ElMessage } from 'element-plus'

// 小白讲解：创建一个配好的 axios 实例，以后所有接口请求都从这个实例发。
// 三件关键配置：
// 1. baseURL:'/api' —— 所有请求自动加上 /api 前缀，配合 Vite 代理转发到后端 8081
// 2. withCredentials:true —— ★必须有！让浏览器每次请求都带上后端的 JSESSIONID
//    cookie，否则后端 session 认不出你，登录态会丢失。
// 3. timeout:10000 —— 10 秒没响应就超时报错。
const service = axios.create({
  baseURL: '/api',
  timeout: 10000,
  withCredentials: true
})

// 响应拦截器：统一处理后端返回的 Result 结构。
// 后端所有接口都返回 {success, code, msg, data}：
//   - success 为 true：业务成功，把整个 Result 返回给调用方（调用方取 .data/.msg）
//   - success 为 false：业务失败，弹错误提示并抛错，调用方的 try/catch 能接到
service.interceptors.response.use(
  (response) => {
    const res = response.data
    if (res.success) {
      return res
    }
    // 业务失败：弹提示 + 抛错
    ElMessage.error(res.msg || '请求失败')
    return Promise.reject(new Error(res.msg || '请求失败'))
  },
  (error) => {
    // 网络错误 / 服务器 500 等
    ElMessage.error(error.message || '网络错误')
    return Promise.reject(error)
  }
)

export default service
