<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getBook, submitBook } from '@/api/book'
import { useUserStore } from '@/stores/user'

// 小白讲解：预约页是整个系统最核心的页面。
// 页面分三块：
//   1. 顶部选择：选厨房（Place）→ 选厨位（PlaceStadium）
//   2. 中间时段表：3 天 × 13 个时段的网格，空闲的可点选，已占的灰掉
//   3. 底部填信息：预约人数、联系方式，实时算总价，提交订单
//
// 数据流：进页面 → 调 /api/book 拿数据 → 渲染 → 用户点时段选中 → 点提交调 /api/book/submit
// 切换厨房/厨位时重新拉数据，并把 pid/psid 同步到网址 query 上（方便分享/刷新保留）。

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

// ===== 响应式数据 =====
const loading = ref(false)            // 拉数据时的 loading
const submitting = ref(false)         // 提交时的 loading
const placeList = ref([])             // 所有厨房
const placeStadiumList = ref([])      // 当前厨房的厨位列表
const dates = ref([])                 // 3 个日期 ["2026-08-02", ...]
const lists = ref([])                 // 3 个数组，每个是该日期的时段项列表
const currentPlace = ref(null)        // 当前选中厨房
const currentPs = ref(null)           // 当前选中厨位
const selectedIds = ref(new Set())    // 选中的时段 id 集合（用 Set 去重，增删快）
const personCount = ref(1)            // 预约人数
const contact = ref('')               // 联系方式

// ===== 计算属性 =====
// 选中时段数
const selectedCount = computed(() => selectedIds.value.size)

// 总金额 = 选中时段数 × 厨位单价
const totalFare = computed(() => {
  const unit = currentPs.value?.fare || 0
  return selectedCount.value * unit
})

// 厨位单价（展示用）
const unitFare = computed(() => currentPs.value?.fare || 0)

// 当前登录用户名（展示用）
const userName = computed(() => userStore.displayName)

// ===== 工具函数 =====
// 把 "08:00:00" 截成 "08:00" 好看一点
function fmtTime(t) {
  if (!t) return ''
  return String(t).slice(0, 5)
}

// 把日期 "2026-08-02" 变成 "08-02 周六" 这种友好格式
function fmtDate(d) {
  if (!d) return ''
  const date = new Date(d + 'T00:00:00')
  const week = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'][date.getDay()]
  return d.slice(5) + ' ' + week
}

// 判断时段是否可选（只有"空闲"能选）
function isFree(item) {
  return item && item.status === '空闲'
}

// 判断时段是否被当前用户选中
function isSelected(item) {
  return item && selectedIds.value.has(item.id)
}

// ===== 时段选择交互 =====
// 点一个时段方块：空闲就切选中/取消，非空闲就提示一下
function toggleItem(item) {
  if (!isFree(item)) {
    ElMessage.warning(`该时段【${item.status}】，不可预约`)
    return
  }
  const s = new Set(selectedIds.value)
  if (s.has(item.id)) {
    s.delete(item.id)
  } else {
    s.add(item.id)
  }
  selectedIds.value = s
}

// ===== 拉取预约页数据 =====
async function loadData(pid, psid) {
  loading.value = true
  try {
    const res = await getBook(pid, psid)
    const d = res.data
    placeList.value = d.placeList || []
    dates.value = d.dates || []
    currentPlace.value = d.place || null
    placeStadiumList.value = d.placeStadiumList || []
    currentPs.value = d.placeStadium || null
    lists.value = d.lists || []
    // 切换厨房/厨位后清空已选（旧选择可能已失效）
    selectedIds.value = new Set()
  } catch (e) {
    /* 拦截器已弹错误 */
  } finally {
    loading.value = false
  }
}

// ===== 切换厨房 =====
async function changePlace(pid) {
  // 切厨房后厨位要重置（新厨房的厨位列表不一样），psid 不传，后端会取第一个
  await loadData(pid, undefined)
  // 同步到网址 query，刷新页面也能保持选择
  router.replace({ path: '/book', query: { pid } })
}

// ===== 切换厨位 =====
async function changePs(psid) {
  await loadData(currentPlace.value?.id, psid)
  router.replace({
    path: '/book',
    query: { pid: currentPlace.value?.id, psid }
  })
}

// ===== 提交预约 =====
async function handleSubmit() {
  // 1. 前端先做基本校验，少给后端添麻烦
  if (selectedCount.value === 0) {
    ElMessage.warning('请至少选择一个时段')
    return
  }
  if (!personCount.value || personCount.value < 1 || personCount.value > 20) {
    ElMessage.warning('预约人数必须在 1-20 之间')
    return
  }
  if (!contact.value || contact.value.trim().length < 6 || contact.value.trim().length > 20) {
    ElMessage.warning('联系方式长度必须在 6-20 之间')
    return
  }

  // 2. 弹确认框，把订单信息列清楚再让用户确认
  try {
    await ElMessageBox.confirm(
      `厨房：${currentPlace.value?.name} ${currentPs.value?.name}\n` +
      `已选时段：${selectedCount.value} 个\n` +
      `预约人数：${personCount.value}\n` +
      `联系方式：${contact.value.trim()}\n` +
      `应付金额：￥${totalFare.value}`,
      '确认预约信息',
      { confirmButtonText: '确认提交', cancelButtonText: '再想想', type: 'info' }
    )
  } catch (e) {
    // 用户点取消，啥也不做
    return
  }

  // 3. 调后端提交
  submitting.value = true
  try {
    await submitBook({
      pid: currentPlace.value?.id,
      psid: currentPs.value?.id,
      fare: totalFare.value,
      itemIds: Array.from(selectedIds.value),
      personCount: personCount.value,
      contact: contact.value.trim()
    })
    ElMessage.success('预约成功，请前往个人中心支付')
    // 提交成功后跳个人中心
    router.push('/user')
  } catch (e) {
    /* 拦截器已弹错误（如"时段已被预约"） */
  } finally {
    submitting.value = false
  }
}

// ===== 进页面时初始化 =====
// 优先用网址里的 pid/psid，没有就交给后端取默认（第一个厨房+第一个厨位）
onMounted(() => {
  const pid = route.query.pid ? Number(route.query.pid) : undefined
  const psid = route.query.psid ? Number(route.query.psid) : undefined
  loadData(pid, psid)
})
</script>

<template>
  <div class="book-page" v-loading="loading">
    <!-- 1. 顶部：厨房 / 厨位选择 -->
    <el-card class="select-card" shadow="never">
      <el-row :gutter="20" align="middle">
        <el-col :span="8">
          <span class="label">选择厨房：</span>
          <el-select
            :model-value="currentPlace?.id"
            placeholder="请选择厨房"
            @change="changePlace"
            style="width: 200px"
          >
            <el-option
              v-for="p in placeList"
              :key="p.id"
              :label="p.name"
              :value="p.id"
            />
          </el-select>
        </el-col>
        <el-col :span="10">
          <span class="label">选择厨位：</span>
          <el-select
            :model-value="currentPs?.id"
            placeholder="请选择厨位"
            @change="changePs"
            style="width: 260px"
          >
            <el-option
              v-for="ps in placeStadiumList"
              :key="ps.id"
              :label="`${ps.name}（￥${ps.fare}/时段）`"
              :value="ps.id"
            />
          </el-select>
        </el-col>
        <el-col :span="6" class="user-info">
          <span>当前用户：{{ userName || '未登录' }}</span>
        </el-col>
      </el-row>
    </el-card>

    <!-- 2. 中间：3 天时段网格 -->
    <el-row :gutter="16" class="date-row">
      <el-col :span="8" v-for="(items, idx) in lists" :key="idx">
        <el-card class="date-card" shadow="never">
          <template #header>
            <span class="date-title">{{ fmtDate(dates[idx]) }}</span>
          </template>

          <!-- 时段方块列表 -->
          <div class="slot-list">
            <div
              v-for="item in items"
              :key="item.id"
              class="slot-item"
              :class="{
                free: isFree(item),
                selected: isSelected(item),
                busy: !isFree(item)
              }"
              @click="toggleItem(item)"
            >
              <div class="slot-time">{{ fmtTime(item.beg) }}-{{ fmtTime(item.end) }}</div>
              <div class="slot-status">{{ item.status }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图例 -->
    <div class="legend">
      <span class="lg free">空闲（可点击选中）</span>
      <span class="lg selected">已选中</span>
      <span class="lg busy">已占用</span>
    </div>

    <!-- 3. 底部：填写信息 + 提交 -->
    <el-card class="submit-card" shadow="never">
      <el-form label-width="100px">
        <el-form-item label="已选时段">
          <span class="selected-info">{{ selectedCount }} 个</span>
          <span class="unit-price">（单价 ￥{{ unitFare }}/时段）</span>
        </el-form-item>
        <el-form-item label="预约人数">
          <el-input-number v-model="personCount" :min="1" :max="20" />
        </el-form-item>
        <el-form-item label="联系方式">
          <el-input
            v-model="contact"
            placeholder="请输入手机号或其他联系方式（6-20位）"
            style="width: 320px"
          />
        </el-form-item>
        <el-form-item label="应付金额">
          <span class="total-fare">￥{{ totalFare }}</span>
        </el-form-item>
        <el-form-item>
          <el-button
            type="primary"
            size="large"
            :loading="submitting"
            @click="handleSubmit"
          >
            提交预约
          </el-button>
          <el-button size="large" @click="selectedIds = new Set()">清空选择</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<style scoped>
.book-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}
.select-card {
  margin-bottom: 16px;
}
.label {
  font-weight: bold;
  color: #303133;
}
.user-info {
  text-align: right;
  color: #606266;
  font-size: 14px;
}
.date-row {
  margin-bottom: 16px;
}
.date-card {
  min-height: 400px;
}
.date-title {
  font-weight: bold;
  font-size: 16px;
  color: #303133;
}
.slot-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
/* 时段方块样式 */
.slot-item {
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  padding: 6px 10px;
  cursor: pointer;
  display: flex;
  justify-content: space-between;
  align-items: center;
  transition: all 0.2s;
  user-select: none;
}
.slot-item.free:hover {
  border-color: #67c23a;
  background: #f0f9eb;
}
.slot-item.selected {
  border-color: #409eff;
  background: #ecf5ff;
  color: #409eff;
  font-weight: bold;
}
.slot-item.busy {
  background: #f4f4f5;
  color: #909399;
  cursor: not-allowed;
}
.slot-time {
  font-size: 14px;
}
.slot-status {
  font-size: 12px;
}
/* 图例 */
.legend {
  display: flex;
  gap: 20px;
  margin-bottom: 16px;
  padding: 0 4px;
}
.lg {
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 13px;
  border: 1px solid #dcdfe6;
}
.lg.free {
  background: #f0f9eb;
  border-color: #67c23a;
}
.lg.selected {
  background: #ecf5ff;
  border-color: #409eff;
  color: #409eff;
}
.lg.busy {
  background: #f4f4f5;
  color: #909399;
}
/* 提交卡片 */
.submit-card {
  margin-top: 8px;
}
.selected-info {
  color: #409eff;
  font-weight: bold;
  font-size: 16px;
}
.unit-price {
  color: #909399;
  font-size: 13px;
  margin-left: 8px;
}
.total-fare {
  color: #f56c6c;
  font-size: 22px;
  font-weight: bold;
}
</style>
