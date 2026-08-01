<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getReserveList, payReserve, cancelReserve } from '@/api/reserve'
import { addReview } from '@/api/review'
import { editEmail } from '@/api/user'
import { useUserStore } from '@/stores/user'

// 小白讲解：个人中心，登录后才能进（路由守卫已挡）。
// 分两个标签页：
//   1. 我的预约：列出所有订单，按状态给不同操作按钮（付款/取消/评价）
//   2. 账户信息：显示用户名、修改邮箱
//
// 订单状态流转：
//   未付款 → 付款 → 审核中 → 审核通过 → 可评价
//   未付款 → 取消 → 已删除
// 已评价的订单不能再评价（后端会校验，前端也用 userReviews 判断按钮显隐）。

const userStore = useUserStore()

// ===== 我的预约 =====
const loading = ref(false)
const reserveList = ref([])       // 订单列表
const userReviews = ref([])       // 当前用户已提交的评价（用来判断某订单是否已评价）
const activeTab = ref('reserves') // 当前激活的标签页

// 评价弹窗状态
const reviewDialogVisible = ref(false)
const reviewForm = ref({ rid: null, score: 5, content: '' })
const reviewSubmitting = ref(false)

// ===== 账户信息 =====
const emailForm = ref({ email: '' })
const emailSubmitting = ref(false)

// ===== 计算属性：订单状态对应的标签颜色 =====
// 不同状态用不同颜色的小标签，一眼能看出订单进展
function statusType(status) {
  switch (status) {
    case '未付款': return 'danger'    // 红色：需要操作
    case '审核中': return 'warning'   // 橙色：等待中
    case '审核通过': return 'success'  // 绿色：完成
    case '已拒绝': return 'info'      // 灰色：结束
    case '已删除': return 'info'      // 灰色：已取消
    default: return 'info'
  }
}

// 判断某订单是否已评价：在 userReviews 里找 rid 匹配
function isReviewed(rsv) {
  return userReviews.value.some(r => r.rid === rsv.id)
}

// 判断订单是否可以评价：只有"审核通过"且"未评价过"才能评价
function canReview(rsv) {
  return rsv.status === '审核通过' && !isReviewed(rsv)
}

// 格式化时间 "2026-08-02T10:30:00" → "2026-08-02 10:30"
function fmtTime(t) {
  if (!t) return ''
  return String(t).replace('T', ' ').slice(0, 16)
}

// 当前用户邮箱（初始化用）
const currentEmail = computed(() => userStore.user?.email || '')

// ===== 拉取预约记录 =====
async function loadReserves() {
  loading.value = true
  try {
    const res = await getReserveList()
    reserveList.value = res.data.reserveList || []
    userReviews.value = res.data.userReviews || []
  } catch (e) {
    /* 拦截器已弹错误 */
  } finally {
    loading.value = false
  }
}

// ===== 付款 =====
async function handlePay(rsv) {
  try {
    await ElMessageBox.confirm(
      `确认支付订单【${rsv.name}】，金额 ￥${rsv.fare}？`,
      '付款确认',
      { confirmButtonText: '确认付款', cancelButtonText: '取消', type: 'warning' }
    )
  } catch (e) {
    return
  }
  try {
    await payReserve(rsv.id)
    ElMessage.success('付款成功，等待管理员审核')
    loadReserves()  // 刷新列表
  } catch (e) {
    /* 拦截器已弹错误 */
  }
}

// ===== 取消预约 =====
async function handleCancel(rsv) {
  try {
    await ElMessageBox.confirm(
      `确认取消订单【${rsv.name}】？取消后时段将释放，不可恢复。`,
      '取消预约确认',
      { confirmButtonText: '确认取消', cancelButtonText: '再想想', type: 'warning' }
    )
  } catch (e) {
    return
  }
  try {
    await cancelReserve(rsv.id)
    ElMessage.success('取消成功，时段已释放')
    loadReserves()
  } catch (e) {
    /* 拦截器已弹错误 */
  }
}

// ===== 评价弹窗 =====
function openReviewDialog(rsv) {
  reviewForm.value = { rid: rsv.id, score: 5, content: '' }
  reviewDialogVisible.value = true
}

// 提交评价
async function handleSubmitReview() {
  if (!reviewForm.value.score || reviewForm.value.score < 1) {
    ElMessage.warning('请选择评分')
    return
  }
  reviewSubmitting.value = true
  try {
    await addReview({
      rid: reviewForm.value.rid,
      score: reviewForm.value.score,
      content: reviewForm.value.content
    })
    ElMessage.success('评价成功，感谢您的反馈！')
    reviewDialogVisible.value = false
    loadReserves()  // 刷新列表（评价按钮会消失）
  } catch (e) {
    /* 拦截器已弹错误 */
  } finally {
    reviewSubmitting.value = false
  }
}

// ===== 修改邮箱 =====
async function handleEditEmail() {
  if (!emailForm.value.email) {
    ElMessage.warning('请输入邮箱')
    return
  }
  emailSubmitting.value = true
  try {
    const res = await editEmail(emailForm.value.email)
    // 后端返回更新后的 user，同步到 store
    userStore.setUser(res.data)
    ElMessage.success('邮箱修改成功')
  } catch (e) {
    /* 拦截器已弹错误 */
  } finally {
    emailSubmitting.value = false
  }
}

// ===== 进页面初始化 =====
onMounted(() => {
  loadReserves()
  // 邮箱初始化为当前用户邮箱
  emailForm.value.email = currentEmail.value
})
</script>

<template>
  <div class="user-page">
    <el-tabs v-model="activeTab" class="user-tabs">
      <!-- ===== 标签页1：我的预约 ===== -->
      <el-tab-pane label="我的预约" name="reserves">
        <div v-loading="loading">
          <el-empty v-if="reserveList.length === 0" description="暂无预约记录" />

          <div v-else class="reserve-list">
            <el-card
              v-for="rsv in reserveList"
              :key="rsv.id"
              class="reserve-card"
              shadow="hover"
            >
              <div class="reserve-header">
                <span class="reserve-name">{{ rsv.name }}</span>
                <el-tag :type="statusType(rsv.status)">{{ rsv.status }}</el-tag>
              </div>

              <div class="reserve-body">
                <div class="info-row">
                  <span class="info-label">订单号：</span>{{ rsv.id }}
                </div>
                <div class="info-row">
                  <span class="info-label">下单时间：</span>{{ fmtTime(rsv.time) }}
                </div>
                <div class="info-row">
                  <span class="info-label">预约人数：</span>{{ rsv.personCount }} 人
                </div>
                <div class="info-row">
                  <span class="info-label">联系方式：</span>{{ rsv.contact }}
                </div>
                <div class="info-row">
                  <span class="info-label">金额：</span>
                  <span class="fare">￥{{ rsv.fare }}</span>
                </div>
              </div>

              <!-- 操作按钮区：根据状态显示不同按钮 -->
              <div class="reserve-actions">
                <!-- 未付款：可付款 / 取消 -->
                <template v-if="rsv.status === '未付款'">
                  <el-button type="primary" @click="handlePay(rsv)">立即付款</el-button>
                  <el-button type="danger" plain @click="handleCancel(rsv)">取消预约</el-button>
                </template>

                <!-- 审核中：只能等 -->
                <template v-else-if="rsv.status === '审核中'">
                  <el-tag type="warning">等待管理员审核中…</el-tag>
                </template>

                <!-- 审核通过：可评价 -->
                <template v-else-if="rsv.status === '审核通过'">
                  <el-button
                    v-if="canReview(rsv)"
                    type="success"
                    @click="openReviewDialog(rsv)"
                  >
                    发表评价
                  </el-button>
                  <el-tag v-else type="success">已评价，感谢反馈</el-tag>
                </template>

                <!-- 已删除/已拒绝：无操作 -->
                <template v-else>
                  <el-tag type="info">该订单已结束</el-tag>
                </template>
              </div>
            </el-card>
          </div>
        </div>
      </el-tab-pane>

      <!-- ===== 标签页2：账户信息 ===== -->
      <el-tab-pane label="账户信息" name="account">
        <el-card class="account-card" shadow="never">
          <el-form label-width="100px">
            <el-form-item label="用户名">
              <el-input :model-value="userStore.displayName" disabled />
            </el-form-item>
            <el-form-item label="邮箱">
              <el-input v-model="emailForm.email" placeholder="请输入邮箱" style="width: 320px" />
            </el-form-item>
            <el-form-item>
              <el-button
                type="primary"
                :loading="emailSubmitting"
                @click="handleEditEmail"
              >
                保存修改
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-tab-pane>
    </el-tabs>

    <!-- ===== 评价弹窗 ===== -->
    <el-dialog v-model="reviewDialogVisible" title="发表评价" width="500px">
      <el-form label-width="80px">
        <el-form-item label="评分">
          <!-- el-rate 星级评分组件，max=5 -->
          <el-rate v-model="reviewForm.score" :max="5" show-text :texts="['很差','差','一般','好','很好']" />
        </el-form-item>
        <el-form-item label="评价内容">
          <el-input
            v-model="reviewForm.content"
            type="textarea"
            :rows="4"
            placeholder="说说你对这次使用厨房的体验吧～"
            maxlength="1000"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reviewDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="reviewSubmitting" @click="handleSubmitReview">
          提交评价
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.user-page {
  max-width: 1000px;
  margin: 0 auto;
  padding: 20px;
}
.user-tabs {
  background: #fff;
  padding: 12px 20px;
  border-radius: 4px;
}
.reserve-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.reserve-card {
  border-left: 4px solid #409eff;
}
.reserve-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.reserve-name {
  font-size: 16px;
  font-weight: bold;
  color: #303133;
}
.reserve-body {
  color: #606266;
  font-size: 14px;
  line-height: 1.8;
}
.info-label {
  color: #909399;
  display: inline-block;
  width: 80px;
}
.fare {
  color: #f56c6c;
  font-weight: bold;
  font-size: 16px;
}
.reserve-actions {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px dashed #ebeef5;
  display: flex;
  gap: 10px;
  align-items: center;
}
.account-card {
  max-width: 600px;
}
</style>
